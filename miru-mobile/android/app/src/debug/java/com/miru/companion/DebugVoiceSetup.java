package com.miru.companion;

import android.content.Context;
import android.content.SharedPreferences;
import android.net.Uri;

import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/** Installs only the reviewed data files used by the optional debug voice bundle. */
final class DebugVoiceSetup {
    private static final String BACKEND = "http://127.0.0.1:5001";
    private static final String CHAT_HOST = "http://127.0.0.1:18476/v1";
    private static final String CHAT_MODEL = "sora-qwen";

    private DebugVoiceSetup() {}

    static boolean installed(Context context) {
        return new File(context.getFilesDir(), "debug-voice/.verified-model-pack").isFile();
    }

    static synchronized void install(Context context, Uri document) throws Exception {
        if (installed(context)) return;
        File target = new File(context.getFilesDir(), "debug-voice");
        if (target.exists()) throw new IOException("Existing voice data was preserved");
        JSONObject expected;
        try (InputStream source = context.getAssets().open("debug-voice-models.json")) {
            expected = new JSONObject(readSmall(source));
        }
        File staging = Files.createTempDirectory(context.getFilesDir().toPath(), ".voice-import-").toFile();
        try {
            Set<String> names = new HashSet<>();
            InputStream source = context.getContentResolver().openInputStream(document);
            if (source == null) throw new IOException("Cannot open selected model pack");
            try (ZipInputStream pack = new ZipInputStream(source)) {
                for (ZipEntry entry; (entry = pack.getNextEntry()) != null;) {
                    String name = entry.getName();
                    if (entry.isDirectory() || !expected.has(name) || !names.add(name)) {
                        throw new IOException("Unexpected file in selected model pack");
                    }
                    File output = new File(staging, name);
                    File parent = output.getParentFile();
                    if (!parent.isDirectory() && !parent.mkdirs()) throw new IOException("Cannot create model directory");
                    copyVerified(pack, output, expected.getJSONObject(name));
                }
            }
            if (names.size() != expected.length()) throw new IOException("Selected model pack is incomplete");
            if (!new File(staging, ".verified-model-pack").createNewFile() || !staging.renameTo(target)) {
                throw new IOException("Could not finish model installation");
            }
        } finally {
            removeStaging(staging);
        }
    }

    private static void copyVerified(InputStream input, File output, JSONObject metadata) throws Exception {
        long remaining = metadata.getLong("size");
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        try (FileOutputStream stream = new FileOutputStream(output)) {
            byte[] buffer = new byte[128 * 1024];
            for (int count; (count = input.read(buffer)) != -1;) {
                if (count > remaining) throw new IOException("A model file exceeds its verified size");
                remaining -= count;
                digest.update(buffer, 0, count);
                stream.write(buffer, 0, count);
            }
        }
        StringBuilder hex = new StringBuilder();
        for (byte value : digest.digest()) hex.append(String.format(Locale.ROOT, "%02x", value & 255));
        if (remaining != 0 || !hex.toString().equals(metadata.getString("sha256"))) {
            throw new IOException("A model file failed verification");
        }
    }

    private static void removeStaging(File path) {
        File[] children = path.listFiles();
        if (children != null) for (File child : children) removeStaging(child);
        if (path.exists() && !path.delete()) android.util.Log.w(DebugVoiceRuntime.TAG, "Could not remove import staging");
    }

    static String prepareAccount(Context context) throws Exception {
        SharedPreferences profile = MiruProfileStore.globals(context);
        String mode = profile.getString("active_profile_mode", "");
        String token = profile.getString("miru_auth_token", "");
        if ((!mode.isEmpty() && !"local".equals(mode)) || (mode.isEmpty() && !token.isEmpty())) {
            throw new IOException("Switch to a local account before using debug voice");
        }
        String userId = profile.getString("active_profile_user_id", "");
        if (token.isEmpty()) {
            JSONObject account = call(context, "POST", "/api/client/local/start", "", null);
            token = account.getString("token");
            userId = account.getString("user_id");
            if (!account.optBoolean("local_only") || token.isEmpty() || userId.isEmpty()) {
                throw new IOException("Local account could not be initialized");
            }
        }

        JSONObject tier = call(context, "GET", "/api/owner/ai-config", token, null)
                .getJSONObject("config").getJSONObject("tiers").getJSONObject("chat");
        String savedHost = tier.optString("host");
        // The backend stores plain HTTP loopback endpoints without the scheme.
        boolean configured = (CHAT_HOST.equals(savedHost) || CHAT_HOST.substring("http://".length()).equals(savedHost))
                && CHAT_MODEL.equals(tier.optString("model"));
        if (!configured) {
            if (!tier.optString("explicit_model").isEmpty() || tier.optBoolean("has_api_key")) {
                throw new IOException("Existing chat provider was preserved");
            }
            JSONObject choices = new JSONObject().put("host", CHAT_HOST).put("model", CHAT_MODEL)
                    .put("api_key", "local-probe").put("max_tokens", 64);
            if (!call(context, "PATCH", "/api/owner/ai-config/chat", token, choices).optBoolean("ok")) {
                throw new IOException("Could not configure local chat");
            }
        }
        call(context, "POST", "/api/user-settings", token, new JSONObject().put("local_text_chat_enabled", true));
        if (profile.getString("miru_auth_token", "").isEmpty()) {
            MiruProfileStore.activateProfile(context, "local", BACKEND, userId, token, "");
        }
        return token;
    }

    private static JSONObject call(Context context, String method, String path, String token, JSONObject body)
            throws Exception {
        HttpURLConnection connection = (HttpURLConnection) new URL(BACKEND + path).openConnection(Proxy.NO_PROXY);
        try {
            connection.setInstanceFollowRedirects(false);
            connection.setConnectTimeout(2500);
            connection.setReadTimeout(12000);
            connection.setRequestMethod(method);
            if (!token.isEmpty()) connection.setRequestProperty("Authorization", "Bearer " + token);
            if (path.startsWith("/api/client/")) {
                connection.setRequestProperty("X-Miru-Client-Secret", MiruProfileStore.getOrCreateClientSecret(context));
            }
            if (body != null) {
                byte[] bytes = body.toString().getBytes(StandardCharsets.UTF_8);
                connection.setDoOutput(true);
                connection.setFixedLengthStreamingMode(bytes.length);
                connection.setRequestProperty("Content-Type", "application/json");
                try (java.io.OutputStream stream = connection.getOutputStream()) {
                    stream.write(bytes);
                }
            }
            int code = connection.getResponseCode();
            if (code != 200) throw new IOException("Local model setup returned HTTP " + code);
            try (InputStream input = connection.getInputStream()) {
                return new JSONObject(readSmall(input));
            }
        } finally {
            connection.disconnect();
        }
    }

    private static String readSmall(InputStream source) throws IOException {
        ByteArrayOutputStream result = new ByteArrayOutputStream();
        byte[] buffer = new byte[4096];
        for (int count; (count = source.read(buffer)) != -1;) {
            if (result.size() + count > 65536) throw new IOException("Local model metadata is too large");
            result.write(buffer, 0, count);
        }
        return new String(result.toByteArray(), StandardCharsets.UTF_8);
    }
}
