package com.miru.companion;

import android.content.Context;
import android.util.Base64;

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
import java.util.Locale;

import javax.net.ssl.HttpsURLConnection;
import javax.net.ssl.SSLContext;
import javax.net.ssl.TrustManagerFactory;

/** Native client for the scoped pairing routes. The owner supplies the CA through a trusted channel. */
final class PrivatePairingClient {
    private static final int MAX_AUTHORITY_BYTES = 64 * 1024;
    private static final int MAX_RESPONSE_BYTES = 2 * 1024 * 1024;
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
            JSONObject response = request(origin, authority, "", "/api/pairing/redeem",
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
        return withProfile("/api/auth/me", null);
    }

    JSONObject readMemory(String path) throws Exception {
        return withProfile("/api/memory/read?path=" + URLEncoder.encode(path, "UTF-8"), null);
    }

    void writeMemory(String path, String content) throws Exception {
        withProfile("/api/memory/write", new JSONObject().put("path", path).put("content", content));
    }

    void clear() {
        store.clear();
    }

    private JSONObject withProfile(String path, JSONObject data) throws Exception {
        synchronized (PrivatePairingStore.class) {
            JSONObject profile = store.load();
            if (profile == null) throw new IOException("Pair this phone first");
            X509Certificate authority = readAuthority(new ByteArrayInputStream(
                    Base64.decode(profile.getString("authority"), Base64.DEFAULT)));
            try {
                return request(requireOrigin(profile.getString("origin")), authority, profile.getString("token"),
                        path, data, 200);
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
                                      String path, JSONObject data, int expected) throws Exception {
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
            if (!token.isEmpty()) conn.setRequestProperty("Authorization", "Bearer " + token);
            if (data != null) {
                conn.setRequestMethod("POST");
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
