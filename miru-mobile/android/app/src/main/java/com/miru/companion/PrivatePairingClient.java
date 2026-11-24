package com.miru.companion;

import android.content.Context;
import android.util.Base64;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.URI;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import java.security.MessageDigest;
import java.security.cert.CertificateFactory;
import java.security.cert.X509Certificate;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

import javax.net.ssl.HttpsURLConnection;
import javax.net.ssl.SSLContext;
import javax.net.ssl.TrustManagerFactory;

/** Native client for the scoped pairing routes. The owner supplies the CA through a trusted channel. */
final class PrivatePairingClient {
    private static final int MAX_AUTHORITY_BYTES = 64 * 1024;
    private static final int MAX_RESPONSE_BYTES = 2 * 1024 * 1024;
    private static final String PHONE_DRAFTS_PATH = "/api/phone-drafts";
    private final PrivatePairingStore store;

    PrivatePairingClient(Context context) {
        store = new PrivatePairingStore(context);
    }

    private static String requireOrigin(String input) throws Exception {
        URI uri = new URI(input);
        String path = uri.getRawPath();
        if (!"https".equalsIgnoreCase(uri.getScheme()) || uri.getHost() == null
                || uri.getRawUserInfo() != null || uri.getRawQuery() != null || uri.getRawFragment() != null
                || (!path.isEmpty() && !"/".equals(path)) || uri.getPort() == 0 || uri.getPort() > 65535) {
            throw new IOException("Use a direct HTTPS server origin");
        }
        return new URI("https", null, uri.getHost().toLowerCase(Locale.ROOT), uri.getPort(),
                null, null, null).toASCIIString();
    }

    void pair(String server, InputStream authorityFile, String expectedFingerprint, String code) throws Exception {
        byte[] expected = parseFingerprint(expectedFingerprint);
        byte[] buffer = new byte[4096];
        ByteArrayOutputStream certificate = new ByteArrayOutputStream();
        for (int count; (count = authorityFile.read(buffer)) != -1;) {
            if (certificate.size() + count > MAX_AUTHORITY_BYTES) {
                throw new IOException("Local CA certificate file is too large");
            }
            certificate.write(buffer, 0, count);
        }
        X509Certificate authority = readAuthority(new ByteArrayInputStream(certificate.toByteArray()));
        byte[] actual = MessageDigest.getInstance("SHA-256").digest(authority.getEncoded());
        if (!MessageDigest.isEqual(expected, actual)) {
            throw new IOException("Local CA fingerprint does not match the laptop");
        }
        pair(server, authority, code);
    }

    private static byte[] parseFingerprint(String input) throws IOException {
        String fingerprint = input == null ? "" : input.trim();
        if (!fingerprint.matches("[0-9a-fA-F]{64}|(?:[0-9a-fA-F]{2}:){31}[0-9a-fA-F]{2}")) {
            throw new IOException("Enter the SHA-256 certificate fingerprint shown on the laptop");
        }
        String hex = fingerprint.replace(":", "");
        byte[] parsed = new byte[32];
        for (int i = 0; i < parsed.length; i++) {
            parsed[i] = (byte) ((Character.digit(hex.charAt(i * 2), 16) << 4)
                    | Character.digit(hex.charAt(i * 2 + 1), 16));
        }
        return parsed;
    }

    private void pair(String server, X509Certificate authority, String code) throws Exception {
        synchronized (PrivatePairingStore.class) {
            String origin = requireOrigin(server);
            JSONObject response = request(origin, authority, "", "POST", "/api/pairing/redeem",
                    new JSONObject().put("code", code).put("name", "Android"), 201);
            String token = response.getString("token");
            if (!token.matches("sora-phone-[A-Za-z0-9_-]{43}") || response.getString("user_id").isEmpty()) {
                throw new IOException("Invalid phone credential from server");
            }
            store.save(new JSONObject().put("origin", origin)
                    .put("authority", Base64.encodeToString(authority.getEncoded(), Base64.NO_WRAP))
                    .put("token", token).put("user_id", response.getString("user_id"))
                    .put("device_id", response.getString("device_id")));
        }
    }

    JSONObject account() throws Exception {
        return withProfile("GET", "/api/auth/me", null, 200);
    }

    JSONObject readMemory(String path) throws Exception {
        return withProfile("GET", "/api/memory/read?path=" + URLEncoder.encode(path, "UTF-8"), null, 200);
    }

    void writeMemory(String path, String content) throws Exception {
        withProfile("POST", "/api/memory/write", new JSONObject().put("path", path).put("content", content), 200);
    }

    List<PhoneDraft> listPhoneDrafts() throws Exception {
        JSONArray rows = withProfile("GET", PHONE_DRAFTS_PATH, null, 200).getJSONArray("drafts");
        List<PhoneDraft> drafts = new ArrayList<>();
        for (int i = 0; i < rows.length(); i++) {
            drafts.add(new PhoneDraft(rows.getJSONObject(i)));
        }
        return drafts;
    }

    void dismissPhoneDraft(String draftId) throws Exception {
        if (!isDraftId(draftId)) throw new IOException("Use the ID of a retrieved phone draft");
        withProfile("DELETE", PHONE_DRAFTS_PATH + "/" + draftId, null, 204);
    }

    private static boolean isDraftId(String value) {
        return value != null && value.matches("[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}");
    }

    static final class PhoneDraft {
        final String id;
        final String kind;
        final String number;
        final String message;
        final long expiresAt;

        private PhoneDraft(JSONObject row) throws Exception {
            id = row.getString("id");
            kind = row.getString("kind");
            number = row.getString("number");
            Object expiry = row.get("expires_at");
            if (!isDraftId(id) || !("call".equals(kind) || "sms".equals(kind))
                    || !number.matches("\\+?[0-9]{3,15}") || !(expiry instanceof Integer || expiry instanceof Long)) {
                throw new IOException("Invalid phone draft from server");
            }
            expiresAt = ((Number) expiry).longValue();
            Object text = "sms".equals(kind) ? row.get("message") : null;
            if (expiresAt <= 0 || ("sms".equals(kind) && !(text instanceof String))) {
                throw new IOException("Invalid phone draft from server");
            }
            message = (String) text;
        }
    }

    void clear() {
        store.clear();
    }

    private JSONObject withProfile(String method, String path, JSONObject data, int expected) throws Exception {
        synchronized (PrivatePairingStore.class) {
            JSONObject profile = store.load();
            if (profile == null) throw new IOException("Pair this phone first");
            X509Certificate authority = readAuthority(new ByteArrayInputStream(
                    Base64.decode(profile.getString("authority"), Base64.DEFAULT)));
            try {
                return request(requireOrigin(profile.getString("origin")), authority, profile.getString("token"),
                        method, path, data, expected);
            } catch (HttpFailure error) {
                if (error.status == 401) store.clear();
                throw error;
            }
        }
    }

    static X509Certificate readAuthority(InputStream input) throws Exception {
        X509Certificate certificate = (X509Certificate) CertificateFactory.getInstance("X.509")
                .generateCertificate(input);
        certificate.checkValidity();
        if (certificate.getBasicConstraints() < 0) throw new IOException("Supply the trusted local CA certificate");
        return certificate;
    }

    private static JSONObject request(String origin, X509Certificate authority, String token,
                                      String method, String path, JSONObject data, int expected) throws Exception {
        authority.checkValidity();
        if (authority.getBasicConstraints() < 0) throw new IOException("Supply the trusted local CA certificate");
        KeyStore trusted = KeyStore.getInstance(KeyStore.getDefaultType());
        trusted.load(null);
        trusted.setCertificateEntry("sora-local-ca", authority);
        TrustManagerFactory managers = TrustManagerFactory.getInstance(TrustManagerFactory.getDefaultAlgorithm());
        managers.init(trusted);
        SSLContext tls = SSLContext.getInstance("TLS");
        tls.init(null, managers.getTrustManagers(), null);
        HttpsURLConnection conn = (HttpsURLConnection) new URL(origin + path).openConnection();
        try {
            conn.setSSLSocketFactory(tls.getSocketFactory());
            conn.setInstanceFollowRedirects(false);
            conn.setConnectTimeout(5000);
            conn.setReadTimeout(8000);
            conn.setRequestMethod(method);
            if (!token.isEmpty()) conn.setRequestProperty("Authorization", "Bearer " + token);
            if (data != null) {
                conn.setDoOutput(true);
                conn.setRequestProperty("Content-Type", "application/json");
                byte[] body = data.toString().getBytes(StandardCharsets.UTF_8);
                conn.setFixedLengthStreamingMode(body.length);
                try (OutputStream output = conn.getOutputStream()) {
                    output.write(body);
                }
            }
            int status = conn.getResponseCode();
            if (status != expected) throw new HttpFailure(status);
            if (status == 204) return null;
            try (InputStream in = conn.getInputStream(); ByteArrayOutputStream output = new ByteArrayOutputStream()) {
                byte[] buffer = new byte[4096];
                for (int n; (n = in.read(buffer)) != -1;) {
                    if (output.size() + n > MAX_RESPONSE_BYTES) throw new IOException("Server response is too large");
                    output.write(buffer, 0, n);
                }
                return new JSONObject(output.toString("UTF-8"));
            }
        } finally {
            conn.disconnect();
        }
    }

    static final class HttpFailure extends IOException {
        final int status;

        HttpFailure(int status) {
            super("Paired server returned HTTP " + status);
            this.status = status;
        }
    }
}
