package com.miru.companion;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.BatteryManager;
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
    private static final int CHOOSE_MODELS = 101;
    private static final String TAG = "SoraVoiceProbe";
    private final ExecutorService savedViewExecutor = Executors.newSingleThreadExecutor();
    private final ExecutorService captureExecutor = Executors.newSingleThreadExecutor();
    private final ExecutorService lifecycleExecutor = Executors.newSingleThreadExecutor();
    private final ExecutorService warmupExecutor = Executors.newSingleThreadExecutor();
    private TextView status;
    private Button talk;
    private Button restartVoice;
    private Button importModels;
    private Button handsFree;
    private Button backgroundVoice;
    private boolean backgroundTransition;
    private final android.os.Handler backgroundUi = new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable backgroundRefresh = new Runnable() {
        public void run() {
            if (!foreground || isDestroyed()) return;
            boolean engaged = BackgroundVoiceService.engaged();
            backgroundVoice.setText(engaged ? "Stop background voice" : "Start background voice");
            backgroundVoice.setEnabled(!backgroundTransition && (engaged || ready));
            if (engaged) {
                talk.setEnabled(false); handsFree.setEnabled(false); restartVoice.setEnabled(false); importModels.setEnabled(false);
                status.setText(BackgroundVoiceService.status());
            } else if (!backgroundTransition) {
                importModels.setEnabled(true);
                openVoiceIfReady();
            }
            backgroundUi.postDelayed(this, 500);
        }
    };
    private ForegroundWakeInput wakeInput;
    private volatile boolean handsFreeEnabled;
    private volatile long wakeGeneration;
    private DebugVoiceRuntime runtime;
    private Capture capture;
    private volatile boolean foreground;
    private volatile boolean ready;
    private boolean installingModels;
    private boolean microphoneDenied;

    private static final class Capture {
        final String nonce;
        int releasePlugged = -1;
        volatile long releaseNanos;

        Capture(String nonce) {
            this.nonce = nonce;
        }
        volatile boolean cancelled;
    }

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        status = new TextView(this);
        status.setGravity(Gravity.CENTER);
        status.setText("Hold the button while speaking. Release to send.");
        talk = new Button(this);
        talk.setText("Hold to talk");
        restartVoice = new Button(this);
        restartVoice.setText("Restart voice");
        restartVoice.setOnClickListener(view -> {
            cancelCapture();
            stopVoice();
            openVoiceIfReady();
        });
        importModels = new Button(this);
        importModels.setText("Import offline models");
        importModels.setOnClickListener(view -> {
            Intent picker = new Intent(Intent.ACTION_OPEN_DOCUMENT)
                    .addCategory(Intent.CATEGORY_OPENABLE).setType("application/zip");
            startActivityForResult(picker, CHOOSE_MODELS);
        });
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setGravity(Gravity.CENTER);
        layout.setPadding(42, 0, 42, 0);
        LinearLayout savedViews = new LinearLayout(this);
        for (boolean memory : new boolean[]{false, true}) {
            Button button = new Button(this);
            button.setText(memory ? "Memory" : "Conversation");
            button.setOnClickListener(view -> {
                stopHandsFree();
                cancelCapture();
                SavedCompanionView.show(this, savedViewExecutor, memory);
            });
            savedViews.addView(button, new LinearLayout.LayoutParams(0, -2, 1));
        }
        layout.addView(savedViews, new LinearLayout.LayoutParams(-1, -2));
        Button reminders=new Button(this);reminders.setText("Reminders");
        reminders.setOnClickListener(v->{cancelCapture();startActivity(new Intent(this,PhoneReminderControlsActivity.class));});
        layout.addView(reminders,new LinearLayout.LayoutParams(-1,-2));
        Button phoneRequests=new Button(this);phoneRequests.setText("Phone requests");
        phoneRequests.setOnClickListener(v->{cancelCapture();startActivity(new Intent(this,PhoneRequestsActivity.class));});
        LinearLayout taskViews=new LinearLayout(this);
        taskViews.addView(phoneRequests,new LinearLayout.LayoutParams(0,-2,1));
        Button skills=new Button(this);skills.setText("Skills");
        skills.setOnClickListener(v->{stopHandsFree();cancelCapture();startActivity(new Intent(this,PhoneSkillsActivity.class));});
        taskViews.addView(skills,new LinearLayout.LayoutParams(0,-2,1));
        layout.addView(taskViews,new LinearLayout.LayoutParams(-1,-2));
        handsFree=new Button(this);handsFree.setText("Enable hands-free (screen open)");
        handsFree.setVisibility(BuildConfig.SORA_WAKE?android.view.View.VISIBLE:android.view.View.GONE);
        handsFree.setEnabled(false);handsFree.setOnClickListener(v->toggleHandsFree());
        layout.addView(handsFree,new LinearLayout.LayoutParams(-1,-2));
        backgroundVoice = new Button(this);
        backgroundVoice.setText("Start background voice");
        backgroundVoice.setVisibility(BuildConfig.SORA_BACKGROUND_VOICE ? android.view.View.VISIBLE : android.view.View.GONE);
        backgroundVoice.setEnabled(false);
        backgroundVoice.setOnClickListener(v -> toggleBackgroundVoice());
        layout.addView(backgroundVoice, new LinearLayout.LayoutParams(-1, -2));
        layout.addView(status, new LinearLayout.LayoutParams(-1, -2));
        layout.addView(importModels, new LinearLayout.LayoutParams(-1, -2));
        layout.addView(talk, new LinearLayout.LayoutParams(-1, -2));
        layout.addView(restartVoice, new LinearLayout.LayoutParams(-1, -2));
        setContentView(layout);
        talk.setEnabled(false);
        talk.setOnTouchListener((view, event) -> {
            switch (event.getActionMasked()) {
                case MotionEvent.ACTION_DOWN:
                    if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
                        requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, 100);
                    } else if (foreground && ready && capture == null && runtime != null) {
                        Capture next = new Capture(runtime.nonce);
                        capture = next;
                        status.setText("Opening microphone");
                        trace("press");
                        captureExecutor.execute(() -> record(next));
                    }
                    return true;
                case MotionEvent.ACTION_UP:
                    if (capture != null && capture.releaseNanos == 0 && !capture.cancelled) {
                        long releasedAt = System.nanoTime();
                        Intent battery = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
                        if (battery != null) capture.releasePlugged = battery.getIntExtra(BatteryManager.EXTRA_PLUGGED, -1);
                        capture.releaseNanos = releasedAt;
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

    private void toggleBackgroundVoice() {
        if (BackgroundVoiceService.engaged()) {
            BackgroundVoiceService.stopFromOwner(this); return;
        }
        if (!foreground || !ready || backgroundTransition || capture != null) return;
        new android.app.AlertDialog.Builder(this).setTitle("Background listening duration")
                .setItems(new String[]{"15 minutes", "60 minutes (extended test)"}, (dialog, choice) -> {
                    if (choice == 0 || choice == 1) startBackgroundVoice(choice == 0 ? 15 : 60);
                }).setNegativeButton("Cancel", null).show();
    }
    private void startBackgroundVoice(int minutes) {
        if (!BuildConfig.SORA_BACKGROUND_VOICE || !foreground || !ready || backgroundTransition || capture != null) return;
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, 100); return;
        }
        if (android.os.Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 102); return;
        }
        if (!BackgroundVoiceService.permitted(this)) {
            status.setText("Allow Sora notifications in Android settings before starting background voice."); return;
        }
        backgroundTransition = true; backgroundVoice.setEnabled(false);
        cancelCapture(); stopVoice();
        status.setText("Closing screen-open voice before background listening…");
        lifecycleExecutor.execute(() -> runOnUiThread(() -> {
            backgroundTransition = false;
            if (!foreground || isDestroyed()) return;
            if (!BackgroundVoiceService.startFromVisible(this, minutes)) {
                status.setText(BackgroundVoiceService.status()); openVoiceIfReady();
            }
        }));
    }

    private void stopHandsFree(){
        handsFreeEnabled=false;wakeGeneration++;
        ForegroundWakeInput previous=wakeInput;wakeInput=null;if(previous!=null)previous.close();
        getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if(handsFree!=null)handsFree.setText("Enable hands-free (screen open)");
        if(talk!=null)talk.setEnabled(ready && capture==null);
    }
    private void toggleHandsFree(){
        if(handsFreeEnabled){stopHandsFree();status.setText("Hands-free paused. Hold to talk.");return;}
        if(!BuildConfig.SORA_WAKE || !foreground || !ready || runtime==null || capture!=null)return;
        if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED){
            requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO},100);return;
        }
        handsFreeEnabled=true;long generation=++wakeGeneration;String nonce=runtime.nonce;
        talk.setEnabled(false);handsFree.setText("Pause hands-free");
        getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        try{
            wakeInput=ForegroundWakeInput.create(this,new ForegroundWakeInput.Listener(){
                public boolean active(){return handsFreeEnabled && generation==wakeGeneration && foreground && ready && runtime!=null && runtime.nonce.equals(nonce) && !isDestroyed();}
                public void state(String value){runOnUiThread(()->{if(active())status.setText(value);});}
                public void wake(){runOnUiThread(()->{if(active()){
                    status.setText("Heard Hey Sora — speak your request now.");
                    boolean signalled=handsFree.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS);
                    trace("wake_cue_"+(signalled?"accepted":"unavailable"));
                }});}
                public void clip(byte[] body){runOnUiThread(()->{
                    if(!active() || capture!=null || wakeInput==null || !wakeInput.active())return;
                    ForegroundWakeInput source=wakeInput;Capture session=new Capture(nonce);
                    session.releaseNanos=System.nanoTime();
                    Intent battery=registerReceiver(null,new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
                    if(battery!=null)session.releasePlugged=battery.getIntExtra(BatteryManager.EXTRA_PLUGGED,-1);
                    capture=session;status.setText("Processing on this phone. Microphone paused.");
                    captureExecutor.execute(()->{
                        String message=source.active()?sendClip(session,body):"Hands-free paused";
                        runOnUiThread(()->{
                            if(capture==session){capture=null;talk.setEnabled(ready&&!handsFreeEnabled);}
                            if(active() && wakeInput==source){
                                if(message.startsWith("Sora replied.") || message.startsWith("No clear speech."))source.resume();
                                else{stopHandsFree();status.setText(message+". Review saved tasks before retrying.");}
                            }
                        });
                    });
                });}
                public void failed(){runOnUiThread(()->{if(generation==wakeGeneration){stopHandsFree();status.setText("Hands-free paused. Check microphone access, then enable again.");}});}
                public void noSpeech(){runOnUiThread(()->{
                    if(!active() || wakeInput==null)return;
                    ForegroundWakeInput source=wakeInput;
                    status.setText("I didn't catch the question. Say Hey Sora and try again.");
                    handsFree.performHapticFeedback(HapticFeedbackConstants.REJECT);
                    backgroundUi.postDelayed(()->{if(active() && wakeInput==source)source.resume();},500);
                });}
            });
        }catch(Exception|LinkageError error){stopHandsFree();status.setText("Hands-free unavailable. Hold to talk still works.");}
    }

    @Override
    protected void onStart() {
        super.onStart();
        if(PhoneReminderAlarms.enabled(this)){
            try{PhoneReminderAlarms.restore(this);PhoneReminderAlarms.start(this);}catch(RuntimeException ignored){}
        }
        openVoiceIfReady();
    }

    private void openVoiceIfReady() {
        if (installingModels || runtime != null || backgroundTransition || BackgroundVoiceService.engaged()) return;
        restartVoice.setEnabled(false);
        boolean installed = DebugVoiceSetup.installed(this);
        importModels.setVisibility(installed ? android.view.View.GONE : android.view.View.VISIBLE);
        if (!installed) {
            status.setText("Select the Sora offline model archive");
            return;
        }
        DebugVoiceRuntime next = new DebugVoiceRuntime(this);
        runtime = next;
        status.setText("Starting local voice");
        MiruPythonRuntime.start(this, new MiruPythonRuntime.StartCallback() {
            @Override
            public void onReady(String url) {
                runOnUiThread(() -> {
                    if (runtime == next) lifecycleExecutor.execute(() -> startVoice(next));
                });
            }

            @Override
            public void onError(String message) {
                runOnUiThread(() -> {
                    if (runtime == next) {
                        runtime = null;
                        restartVoice.setEnabled(true);
                        status.setText("Local Sora backend unavailable. Tap Restart voice to retry.");
                    }
                });
            }
        });
    }

    @Override
    protected void onResume() {
        super.onResume();
        foreground = true;
        openVoiceIfReady();
        backgroundUi.removeCallbacks(backgroundRefresh);
        backgroundUi.post(backgroundRefresh);
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != CHOOSE_MODELS || resultCode != RESULT_OK || data == null || data.getData() == null) return;
        installingModels = true;
        importModels.setEnabled(false);
        status.setText("Verifying and installing models");
        lifecycleExecutor.execute(() -> {
            boolean installed;
            try {
                DebugVoiceSetup.install(this, data.getData());
                installed = true;
                trace("model_pack_installed");
            } catch (Exception error) {
                installed = false;
                Log.w(TAG, "Model import failed: " + error.getClass().getSimpleName());
            }
            final boolean success = installed;
            runOnUiThread(() -> {
                if (isDestroyed()) return;
                installingModels = false;
                importModels.setEnabled(true);
                if (success && foreground) openVoiceIfReady();
                else if (!success) status.setText("Model archive could not be installed. Select it again.");
            });
        });
    }

    private void startVoice(DebugVoiceRuntime next) {
        final String token;
        try {
            token = DebugVoiceSetup.prepareAccount(this);
            next.start(token, !getIntent().getBooleanExtra("skip_speech_warmup", false));
        } catch (Exception error) {
            next.close();
            Log.w(TAG, "Voice startup failed: " + error.getClass().getSimpleName());
            runOnUiThread(() -> {
                if (runtime == next) {
                    runtime = null;
                    restartVoice.setEnabled(true);
                    status.setText("Voice could not start. Tap Restart voice to retry.");
                }
            });
            return;
        }
        runOnUiThread(() -> {
            if (runtime != next) return;
            ready = true;
            handsFree.setEnabled(BuildConfig.SORA_WAKE);
            restartVoice.setEnabled(true);
            talk.setEnabled(!handsFreeEnabled);
            status.setText(microphoneDenied
                    ? "Allow microphone access in Android app settings to talk."
                    : "Hold the button while speaking. Release to send.");
            warmupExecutor.execute(() -> warmVoicePrompt(token));
        });
    }

    private void warmVoicePrompt(String token) {
        HttpURLConnection request = null;
        try {
            request = openLoopback("http://127.0.0.1:5001/api/client/voice/warmup", 20000);
            request.setRequestMethod("POST");
            request.setRequestProperty("Authorization", "Bearer " + token);
            request.setRequestProperty("X-Miru-Client-Secret", MiruProfileStore.getOrCreateClientSecret(this));
            trace("warmup_start");
            trace("warmup_http_" + request.getResponseCode());
        } catch (IOException error) {
            trace("warmup_unavailable");
        } finally {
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
        backgroundUi.removeCallbacks(backgroundRefresh);
        stopHandsFree();
        cancelCapture();
        super.onPause();
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == 100) {
            boolean granted = grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED;
            microphoneDenied = !granted;
            status.setText(granted ? "Microphone ready. Hold to talk."
                    : "Allow microphone access in Android app settings to talk.");
        }
        if (requestCode == 102) status.setText("Tap Start background voice again after allowing notifications. Listening has not started.");
    }

    private void stopVoice() {
        stopHandsFree();
        ready = false;
        if(handsFree!=null)handsFree.setEnabled(false);
        talk.setEnabled(false);
        DebugVoiceRuntime previous = runtime;
        runtime = null;
        if (previous != null) {
            previous.requestStop();
            lifecycleExecutor.execute(previous::close);
        }
    }

    @Override
    protected void onStop() {
        stopVoice();
        super.onStop();
    }

    @Override
    protected void onDestroy() {
        savedViewExecutor.shutdown();
        lifecycleExecutor.shutdown();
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
                talk.setEnabled(ready&&!handsFreeEnabled);
                if (ready && runtime != null && runtime.nonce.equals(session.nonce)) status.setText(message);
            }
        });
    }

    private String sendClip(Capture session, byte[] body) {
        HttpURLConnection connection = null;
        try {
            if (session.cancelled) return "Recording cancelled";
            connection = openLoopback(DebugVoiceRuntime.BRIDGE + "/utterance", 55000);
            connection.setRequestMethod("POST");
            connection.setRequestProperty("X-Sora-Probe", session.nonce);
            connection.setRequestProperty("X-Sora-Release-Ns", Long.toString(session.releaseNanos));
            connection.setRequestProperty("X-Sora-Release-Plugged", Integer.toString(session.releasePlugged));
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
