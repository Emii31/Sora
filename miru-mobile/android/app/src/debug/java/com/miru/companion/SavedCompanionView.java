package com.miru.companion;

import android.app.Activity;
import android.app.AlertDialog;
import android.widget.ScrollView;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;

/** Read the current local account's saved conversation and core memory. */
final class SavedCompanionView {
    private SavedCompanionView() {}

    static void show(Activity activity, ExecutorService executor, boolean memory) {
        if (memory) {
            showMemory(activity, executor);
            return;
        }
        TextView content = new TextView(activity);
        int padding = (int) (20 * activity.getResources().getDisplayMetrics().density);
        content.setPadding(padding, padding, padding, padding);
        content.setTextSize(16);
        content.setTextIsSelectable(true);
        content.setText("Loading…");
        ScrollView scroll = new ScrollView(activity);
        scroll.addView(content);
        AlertDialog dialog = new AlertDialog.Builder(activity)
                .setTitle(memory ? "Memory" : "Conversation")
                .setView(scroll).setPositiveButton("Close", null).create();
        dialog.show();
        String token = MiruProfileStore.globals(activity).getString("miru_auth_token", "");
        executor.execute(() -> {
            String result;
            try {
                if (token.isEmpty() || !"local".equals(MiruProfileStore.globals(activity)
                        .getString("active_profile_mode", ""))) {
                    throw new IllegalStateException("A local account is required");
                }
                String json = fetch(memory ? "/api/core-memory" : "/api/chat/history?limit=200", token);
                result = memory ? renderMemory(new JSONObject(json)) : renderConversation(new JSONArray(json));
            } catch (Exception error) {
                result = "Saved data could not be loaded. Close this view and try again.";
            }
            final String text = result;
            activity.runOnUiThread(() -> {
                if (!activity.isDestroyed() && dialog.isShowing()) {
                    if (token.equals(MiruProfileStore.globals(activity).getString("miru_auth_token", ""))) {
                        content.setText(text);
                    } else {
                        dialog.dismiss();
                    }
                }
            });
        });
    }

    static CoreMemoryEditor showMemory(Activity activity, ExecutorService executor) {
        return CoreMemoryEditor.show(activity, executor);
    }

    private static String fetch(String path, String token) throws Exception {
        HttpURLConnection connection = (HttpURLConnection) new URL("http://127.0.0.1:5001" + path)
                .openConnection(Proxy.NO_PROXY);
        try {
            connection.setConnectTimeout(2000);
            connection.setReadTimeout(5000);
            connection.setInstanceFollowRedirects(false);
            connection.setRequestProperty("Authorization", "Bearer " + token);
            if (connection.getResponseCode() != 200) throw new IllegalStateException("Saved data unavailable");
            try (InputStream input = connection.getInputStream()) {
                ByteArrayOutputStream result = new ByteArrayOutputStream();
                byte[] bytes = new byte[4096];
                for (int count; (count = input.read(bytes)) != -1;) {
                    if (result.size() + count > 2 * 1024 * 1024) throw new IllegalStateException("Saved data too large");
                    result.write(bytes, 0, count);
                }
                return new String(result.toByteArray(), StandardCharsets.UTF_8);
            }
        } finally {
            connection.disconnect();
        }
    }

    static String renderConversation(JSONArray history) throws Exception {
        StringBuilder result = new StringBuilder();
        for (int i = 0; i < history.length(); i++) {
            JSONObject message = history.getJSONObject(i);
            String role = message.optString("role");
            if (!"user".equals(role) && !"assistant".equals(role)) continue;
            result.append("user".equals(role) ? "You" : "Sora");
            String time = message.optString("time");
            if (!time.isEmpty()) result.append(" · ").append(time);
            result.append("\n").append(message.optString("text", "")).append("\n\n");
        }
        return result.length() == 0 ? "No conversation yet. Hold to talk to Sora." : result.toString().trim();
    }

    static String renderMemory(JSONObject payload) throws Exception {
        if (!payload.getBoolean("ok")) throw new IllegalStateException("Memory unavailable");
        JSONObject blocks = payload.getJSONObject("blocks");
        String human = blocks.getJSONObject("human").optString("content").trim();
        String relationship = blocks.getJSONObject("persona").optString("content").trim();
        return "About you\n" + (human.isEmpty() ? "No saved notes yet." : human)
                + "\n\nOur relationship\n" + (relationship.isEmpty() ? "No saved notes yet." : relationship);
    }
}
