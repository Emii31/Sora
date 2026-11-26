package com.miru.companion;

import android.Manifest;
import android.app.Activity;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.media.AudioFormat;
import android.media.AudioRecord;
import android.media.MediaRecorder;
import android.os.Bundle;
import android.util.Log;
import android.view.HapticFeedbackConstants;
import android.view.Gravity;
import android.view.MotionEvent;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Disposable activity for the phone voice benchmark. */
public final class PushToTalkProbeActivity extends Activity {
    private static final int SAMPLE_RATE = 16000;
    private static final int MAX_BYTES = SAMPLE_RATE * 2 * 10;
    private static final String TAG = "SoraVoiceProbe";
    private final ExecutorService captureExecutor = Executors.newSingleThreadExecutor();
    private final ExecutorService warmupExecutor = Executors.newSingleThreadExecutor();
    private TextView status;
    private Button talk;
    private String nonce;
    private Capture capture;
    private boolean foreground;
    private boolean warmupRequested;

    private static final class Capture {
        volatile long releaseNanos;
        volatile boolean cancelled;
    }

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        nonce = getIntent().getStringExtra("session");
        status = new TextView(this);
        status.setGravity(Gravity.CENTER);
        status.setText("Hold the button while speaking. Release to send.");
        talk = new Button(this);
        talk.setText("Hold to talk");
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setGravity(Gravity.CENTER);
        layout.setPadding(42, 0, 42, 0);
        layout.addView(status, new LinearLayout.LayoutParams(-1, -2));
        layout.addView(talk, new LinearLayout.LayoutParams(-1, -2));
        setContentView(layout);
        if (nonce == null || !nonce.matches("[a-f0-9]{32}")) {
            talk.setEnabled(false);
            status.setText("Test session unavailable");
            return;
        }
        talk.setOnTouchListener((view, event) -> {
            switch (event.getActionMasked()) {
                case MotionEvent.ACTION_DOWN:
                    if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
                        requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, 100);
                    } else if (foreground && capture == null) {
                        Capture next = new Capture();
                        capture = next;
                        status.setText("Opening microphone");
                        trace("press");
                        captureExecutor.execute(() -> record(next));
                    }
                    return true;
                case MotionEvent.ACTION_UP:
                    if (capture != null && capture.releaseNanos == 0 && !capture.cancelled) {
                        capture.releaseNanos = System.nanoTime();
                        trace("release");
                        status.setText("Processing on this phone");
                        talk.setEnabled(false);
                        view.performClick();
                    }
                    return true;
                case MotionEvent.ACTION_CANCEL:
                    cancelCapture();
                    return true;
                default:
                    return true;
            }
        });
    }

    private void cancelCapture() {
        if (capture != null) capture.cancelled = true;
    }

    @Override
    protected void onResume() {
        super.onResume();
        foreground = true;
        if (!warmupRequested && nonce != null && nonce.matches("[a-f0-9]{32}")) {
            warmupRequested = true;
            warmupExecutor.execute(this::warmVoicePrompt);
        }
    }

    private void warmVoicePrompt() {
        SharedPreferences profile = MiruProfileStore.globals(this);
        String token = profile.getString("miru_auth_token", "");
        if (token.isEmpty() || !"local".equals(profile.getString("active_profile_mode", ""))) {
            trace("warmup_skipped");
            return;
        }
        HttpURLConnection check = null;
        HttpURLConnection request = null;
        try {
            check = openLoopback("http://127.0.0.1:18682/session", 2000);
            check.setRequestProperty("X-Sora-Probe", nonce);
            if (check.getResponseCode() != 204) {
                trace("warmup_skipped");
                return;
            }
            request = openLoopback("http://127.0.0.1:5001/api/client/voice/warmup", 20000);
            request.setRequestMethod("POST");
            request.setRequestProperty("Authorization", "Bearer " + token);
            request.setRequestProperty("X-Miru-Client-Secret", MiruProfileStore.getOrCreateClientSecret(this));
            trace("warmup_start");
            trace("warmup_http_" + request.getResponseCode());
        } catch (IOException error) {
            trace("warmup_unavailable");
        } finally {
            if (check != null) check.disconnect();
            if (request != null) request.disconnect();
        }
    }

    private static HttpURLConnection openLoopback(String url, int readTimeout) throws IOException {
        HttpURLConnection connection = (HttpURLConnection) new URL(url).openConnection(java.net.Proxy.NO_PROXY);
        connection.setInstanceFollowRedirects(false);
        connection.setConnectTimeout(1500);
        connection.setReadTimeout(readTimeout);
        return connection;
    }

    private static void trace(String event) {
        Log.i(TAG, event + " " + System.nanoTime());
    }

    @Override
    protected void onPause() {
        foreground = false;
        cancelCapture();
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        captureExecutor.shutdown();
        warmupExecutor.shutdown();
        super.onDestroy();
    }

    private void record(Capture session) {
        ByteArrayOutputStream pcm = new ByteArrayOutputStream();
        String result;
        AudioRecord microphone = null;
        try {
            if (session.cancelled || session.releaseNanos != 0) throw new IOException("No capture");
            int minimum = AudioRecord.getMinBufferSize(SAMPLE_RATE, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT);
            if (minimum <= 0) throw new IOException("Microphone unavailable");
            microphone = new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, SAMPLE_RATE,
                    AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, Math.max(1280, minimum));
            if (microphone.getState() != AudioRecord.STATE_INITIALIZED) throw new IOException("Microphone unavailable");
            microphone.startRecording();
            trace("recording");
            runOnUiThread(() -> {
                if (foreground && capture == session && session.releaseNanos == 0 && !session.cancelled) {
                    status.setText("Recording");
                    talk.performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK);
                }
            });
            byte[] chunk = new byte[640];
            while (session.releaseNanos == 0 && !session.cancelled && pcm.size() < MAX_BYTES) {
                int count = microphone.read(chunk, 0, Math.min(chunk.length, MAX_BYTES - pcm.size()));
                if (count <= 0) throw new IOException("Microphone read failed");
                pcm.write(chunk, 0, count);
            }
        } catch (IOException | RuntimeException error) {
            session.cancelled = true;
        } finally {
            if (microphone != null) {
                try {
                    if (microphone.getRecordingState() == AudioRecord.RECORDSTATE_RECORDING) microphone.stop();
                } finally {
                    microphone.release();
                }
            }
        }
        if (session.cancelled) {
            result = "Recording cancelled";
        } else if (session.releaseNanos == 0) {
            result = "Hold for up to 10 seconds";
        } else if (pcm.size() < 4800) {
            result = "Hold a little longer and try again";
        } else {
            result = sendClip(session, pcm.toByteArray());
        }
        final String message = result;
        runOnUiThread(() -> {
            if (capture == session && !isDestroyed()) {
                capture = null;
                talk.setEnabled(true);
                status.setText(message);
            }
        });
    }

    private String sendClip(Capture session, byte[] body) {
        HttpURLConnection connection = null;
        try {
            if (session.cancelled) return "Recording cancelled";
            connection = openLoopback("http://127.0.0.1:18682/utterance", 55000);
            connection.setRequestMethod("POST");
            connection.setRequestProperty("X-Sora-Probe", nonce);
            connection.setRequestProperty("X-Sora-Release-Ns", Long.toString(session.releaseNanos));
            connection.setRequestProperty("Content-Type", "application/octet-stream");
            connection.setFixedLengthStreamingMode(body.length);
            connection.setDoOutput(true);
            try (java.io.OutputStream stream = connection.getOutputStream()) {
                stream.write(body);
            }
            int code = connection.getResponseCode();
            if (code == 200) return "Sora replied. Hold to talk again.";
            if (code == 422) return "No clear speech. Hold to try again.";
            return "Voice test could not complete";
        } catch (IOException error) {
            return "Local voice test unavailable";
        } finally {
            if (connection != null) connection.disconnect();
        }
    }
}
