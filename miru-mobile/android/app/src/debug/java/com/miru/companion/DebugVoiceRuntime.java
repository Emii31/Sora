package com.miru.companion;

import android.content.Context;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

/** Owns the native workers used by the optional, offline debug bundle. */
final class DebugVoiceRuntime {
    static final String TAG = "SoraVoiceRuntime";
    static final String BRIDGE = "http://127.0.0.1:18682";
    private final File workDir;
    private final File binDir;
    private final File nonceFile;
    private final List<Process> workers = new ArrayList<>();
    private volatile boolean stopping;
    private boolean closed;
    private VoiceRuntimeLease lease;
    final String nonce = UUID.randomUUID().toString().replace("-", "");

    DebugVoiceRuntime(Context context) {
        workDir = new File(context.getFilesDir(), "debug-voice");
        binDir = new File(context.getApplicationInfo().nativeLibraryDir);
        nonceFile = new File(context.getCacheDir(), "debug-voice-session");
    }

    void start(String accountToken, boolean warmSpeech) throws IOException, InterruptedException, JSONException {
        synchronized (this) {
            if (stopping || closed || lease != null) throw new IOException("Voice startup cancelled");
            lease = VoiceRuntimeLease.tryAcquire();
            if (lease == null) throw new IOException("Another voice session is still closing");
        }
        try { startOwned(accountToken, warmSpeech); }
        catch (IOException | InterruptedException | JSONException | RuntimeException | LinkageError error) {
            close(); throw error;
        }
    }

    private void startOwned(String accountToken, boolean warmSpeech) throws IOException, InterruptedException, JSONException {
        File config = new File(workDir, "sopro-runtime.json");
        if (!new File(workDir, "qwen.gguf").isFile() || !new File(workDir, "whisper.bin").isFile()
                || !new File(workDir, "reference.wav").isFile() || !new File(workDir, "favorite-color.pcm").isFile()) {
            throw new IOException("Debug voice models are missing");
        }
        File pendingCapture = new File(workDir, "utterance.pcm");
        if (pendingCapture.exists() && !pendingCapture.delete()) {
            throw new IOException("Could not clear the previous voice capture");
        }
        JSONObject model = new JSONObject().put("id", "sopro")
                .put("path", new File(workDir, "model").getAbsolutePath()).put("family", "sopro_tts")
                .put("task", "tts").put("mode", "streaming")
                .put("session_options", new JSONObject().put("sopro_tts.voice_cache_slots", 1)
                        .put("sopro_tts.matmul_weight_type", "q8_0"));
        write(config, new JSONObject().put("models", new JSONArray().put(model)).toString());

        startWorker("chat", "libvoice_chat.so", "--host", "127.0.0.1", "--port", "18476", "--alias",
                "sora-qwen", "-m", "qwen.gguf", "-ngl", "0", "-c", "2048", "-t", "4", "-tb", "4", "-np", "1", "--no-webui");
        startWorker("speech", "libvoice_speech.so", "--config", config.getName(),
                "--no-ui", "--log", "--backend", "cpu", "--threads", "2", "--host", "127.0.0.1", "--port", "18681");
        awaitStatus("http://127.0.0.1:18476/health", 200, false);
        awaitStatus("http://127.0.0.1:18681/health", 200, false);

        Process bridge = startWorker("bridge", "libvoice_probe.so", "18681", warmSpeech ? "warm" : "cold");
        try (java.io.OutputStream input = bridge.getOutputStream()) {
            input.write((accountToken + "\n" + nonce + "\n").getBytes(StandardCharsets.UTF_8));
        }
        awaitStatus(BRIDGE + "/session", 204, true);
        synchronized (this) {
            if (stopping) throw new IOException("Voice startup cancelled");
            // Private debug test rendezvous. No account credentials are written here.
            write(nonceFile, nonce);
        }
        Log.i(TAG, "ready");
    }

    private synchronized Process startWorker(String role, String name, String... arguments) throws IOException {
        if (stopping) throw new IOException("Voice startup cancelled");
        List<String> command = new ArrayList<>();
        command.add(new File(binDir, "libvoice_exec.so").getAbsolutePath());
        command.add(new File(binDir, name).getAbsolutePath());
        java.util.Collections.addAll(command, arguments);
        ProcessBuilder builder = new ProcessBuilder(command).directory(workDir).redirectErrorStream(true);
        builder.environment().put("LD_LIBRARY_PATH", binDir.getAbsolutePath());
        builder.environment().put("SORA_VOICE_BIN_DIR", binDir.getAbsolutePath());
        builder.redirectOutput(new File(workDir, role + ".log"));
        Process process = builder.start();
        workers.add(process);
        return process;
    }

    private void awaitStatus(String address, int expected, boolean authenticate)
            throws IOException, InterruptedException {
        long deadline = android.os.SystemClock.elapsedRealtime() + 35000;
        while (!stopping && android.os.SystemClock.elapsedRealtime() < deadline) {
            synchronized (this) {
                for (Process worker : workers) {
                    if (!worker.isAlive()) throw new IOException("A voice worker stopped during startup");
                }
            }
            HttpURLConnection request = (HttpURLConnection) new URL(address).openConnection(Proxy.NO_PROXY);
            try {
                request.setInstanceFollowRedirects(false);
                request.setConnectTimeout(500);
                request.setReadTimeout(500);
                if (authenticate) request.setRequestProperty("X-Sora-Probe", nonce);
                if (request.getResponseCode() == expected) return;
            } catch (IOException ignored) {
                // Worker is still opening its loopback listener.
            } finally {
                request.disconnect();
            }
            Thread.sleep(150);
        }
        throw new IOException("Voice runtime did not become ready");
    }

    synchronized void requestStop() {
        if (closed) return;
        stopping = true;
        if (lease != null && nonceFile.isFile()) {
            try {
                String value = new String(java.nio.file.Files.readAllBytes(nonceFile.toPath()), StandardCharsets.UTF_8).trim();
                if (value.equals(nonce) && !nonceFile.delete()) Log.w(TAG,"Could not remove debug rendezvous");
            } catch (IOException ignored) {}
        }
        for (int i = workers.size() - 1; i >= 0; i--) workers.get(i).destroy();
    }

    void close() {
        final List<Process> closing;
        final VoiceRuntimeLease owned;
        synchronized (this) {
            if (closed) return;
            requestStop(); closed = true;
            closing = new ArrayList<>(workers); owned = lease;
        }
        try {
        for (Process worker : closing) {
            try {
                if (!worker.waitFor(750, TimeUnit.MILLISECONDS)) {
                    worker.destroyForcibly();
                    worker.waitFor(2, TimeUnit.SECONDS);
                }
            } catch (InterruptedException error) {
                worker.destroyForcibly();
                Thread.currentThread().interrupt();
            }
        }
        File pendingCapture = new File(workDir, "utterance.pcm");
        if (owned != null && pendingCapture.exists() && !pendingCapture.delete()) Log.w(TAG, "Could not clear voice capture");
        } finally {
            // Retain exclusivity if Android has not actually terminated an owned worker.
            boolean stopped = true;
            for (Process worker : closing) stopped &= !worker.isAlive();
            if (owned != null && stopped) owned.close();
        }
        Log.i(TAG, "stopped");
    }

    private static void write(File path, String text) throws IOException {
        try (FileOutputStream output = new FileOutputStream(path, false)) {
            output.write(text.getBytes(StandardCharsets.UTF_8));
        }
    }
}
