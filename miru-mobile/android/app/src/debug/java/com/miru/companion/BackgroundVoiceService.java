package com.miru.companion;

import android.Manifest;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.media.AudioAttributes;
import android.os.*;
import java.io.*;
import java.net.*;
import java.util.concurrent.*;

/** Explicit, bounded microphone session. No saved enable flag or automatic restart. */
public final class BackgroundVoiceService extends Service {
    static final String START = "com.miru.companion.voice.START";
    static final String STOP = "com.miru.companion.voice.STOP";
    static final long LIMIT_MS = 15 * 60 * 1000L;
    private static final String CHANNEL = "sora_background_voice_test";
    private static final int NOTIFICATION = 5401;
    private static final BackgroundVoiceAdmission ADMISSION = new BackgroundVoiceAdmission();
    private static LocalPhoneActionClient pendingOwner;
    private static volatile boolean engaged;
    private static volatile String summary = "Background voice is off";
    private final Handler main = new Handler(Looper.getMainLooper());
    private final ExecutorService lifecycle = Executors.newSingleThreadExecutor();
    private final ExecutorService turns = Executors.newSingleThreadExecutor();
    private volatile boolean enabled;
    private boolean closing;
    private long deadline;
    private LocalPhoneActionClient owner;
    private DebugVoiceRuntime runtime;
    private ForegroundWakeInput input;
    private PowerManager.WakeLock cpu;
    private volatile HttpURLConnection inFlight;
    private SharedPreferences.OnSharedPreferenceChangeListener accountListener;
    private final Runnable safetyCheck = new Runnable() {
        public void run() {
            if (!active() || !permitted(BackgroundVoiceService.this)
                    || getSystemService(android.media.AudioManager.class).getMode() != android.media.AudioManager.MODE_NORMAL) {
                finishSession(); return;
            }
            main.postDelayed(this, 1000);
        }
    };

    static boolean engaged() { return engaged; }
    static String status() { return summary; }
    static boolean permitted(Context c) {
        if (c.checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) return false;
        if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return false;
        NotificationManager n = c.getSystemService(NotificationManager.class);
        NotificationChannel channel = n.getNotificationChannel(CHANNEL);
        return n.areNotificationsEnabled() && (channel == null || channel.getImportance() != NotificationManager.IMPORTANCE_NONE);
    }
    static synchronized boolean startFromVisible(Activity activity) {
        if (!BuildConfig.SORA_BACKGROUND_VOICE || engaged || activity.isFinishing() || activity.isDestroyed()
                || !activity.hasWindowFocus() || !permitted(activity) || !DebugVoiceSetup.installed(activity)) return false;
        LocalPhoneActionClient scope = null;
        try {
            scope = LocalPhoneActionClient.current(activity, MiruProfileStore.activeProfileKey(activity));
            String ticket = ADMISSION.issue(SystemClock.elapsedRealtime(), true, true, scope.active());
            pendingOwner = scope;
            engaged = true;
            summary = "Starting background voice…";
            activity.startForegroundService(new Intent(activity, BackgroundVoiceService.class)
                    .setAction(START).putExtra("ticket", ticket));
            return true;
        } catch (RuntimeException error) {
            ADMISSION.cancel(); pendingOwner = null; engaged = false;
            if (scope != null) scope.close();
            summary = "Background voice could not start. Keep Sora open and try again.";
            return false;
        }
    }
    static void stopFromOwner(Context c) {
        c.stopService(new Intent(c, BackgroundVoiceService.class));
    }
    private boolean active() {
        return enabled && owner != null && owner.active() && SystemClock.elapsedRealtime() < deadline;
    }
    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null && STOP.equals(intent.getAction())) { finishSession(); return START_NOT_STICKY; }
        if (enabled || closing) return START_NOT_STICKY;
        synchronized (BackgroundVoiceService.class) {
            owner = pendingOwner; pendingOwner = null;
            boolean accepted = intent != null && START.equals(intent.getAction()) && BuildConfig.SORA_BACKGROUND_VOICE
                    && ADMISSION.consume(intent.getStringExtra("ticket"), SystemClock.elapsedRealtime(), owner != null && owner.active());
            if (!accepted || !permitted(this)) {
                ADMISSION.cancel(); finishSession(); return START_NOT_STICKY;
            }
        }
        enabled = true; engaged = true;
        deadline = SystemClock.elapsedRealtime() + LIMIT_MS;
        try {
            NotificationManager n = getSystemService(NotificationManager.class);
            n.createNotificationChannel(new NotificationChannel(CHANNEL, "Sora background voice", NotificationManager.IMPORTANCE_LOW));
            startForeground(NOTIFICATION, notification("Preparing offline voice — 15-minute test"), ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE);
            android.util.Log.i("SoraBackgroundVoice", "owner_started_bounded_session");
            cpu = getSystemService(PowerManager.class).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "Sora:BackgroundVoiceTest");
            cpu.setReferenceCounted(false); cpu.acquire(LIMIT_MS + 10000);
            accountListener = (p, k) -> { if (!active()) main.post(this::finishSession); };
            MiruProfileStore.globals(this).registerOnSharedPreferenceChangeListener(accountListener);
            main.postDelayed(this::finishSession, LIMIT_MS);
            main.postDelayed(safetyCheck, 1000);
            runtime = new DebugVoiceRuntime(this);
            MiruPythonRuntime.start(this, new MiruPythonRuntime.StartCallback() {
                public void onReady(String ignored) { main.post(() -> {
                    if (!active() || closing) return;
                    lifecycle.execute(() -> {
                        try {
                            if (!active()) return;
                            String token = MiruProfileStore.globals(BackgroundVoiceService.this).getString("miru_auth_token", "");
                            if (!active()) return;
                            runtime.start(token, true);
                            main.post(BackgroundVoiceService.this::listen);
                        } catch (Exception | LinkageError error) { main.post(BackgroundVoiceService.this::finishSession); }
                    });
                }); }
                public void onError(String ignored) { main.post(BackgroundVoiceService.this::finishSession); }
            });
        } catch (RuntimeException error) { finishSession(); }
        return START_NOT_STICKY;
    }
    private Notification notification(String text) {
        PendingIntent stop = PendingIntent.getService(this, 0, new Intent(this, BackgroundVoiceService.class).setAction(STOP), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        PendingIntent open = PendingIntent.getActivity(this, 0, new Intent(this, PushToTalkProbeActivity.class), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        return new Notification.Builder(this, CHANNEL).setSmallIcon(android.R.drawable.ic_btn_speak_now)
                .setContentTitle("Sora background voice — 15-minute test").setContentText(text)
                .setContentIntent(open).setOngoing(true).setOnlyAlertOnce(true)
                .addAction(new Notification.Action.Builder(null, "Stop listening", stop).build()).build();
    }
    private void show(String text) {
        if (!active()) { finishSession(); return; }
        summary = text;
        getSystemService(NotificationManager.class).notify(NOTIFICATION, notification(text));
    }
    private void listen() {
        if (!active() || closing) { finishSession(); return; }
        try {
            input = ForegroundWakeInput.create(this, new ForegroundWakeInput.Listener() {
                public boolean active() { return BackgroundVoiceService.this.active(); }
                public void state(String text) { main.post(() -> show(text.replace("foreground ", ""))); }
                public void wake() { main.post(() -> {
                    if (!active()) return;
                    show("Heard Hey Sora — speak your request now");
                    Vibrator v = getSystemService(Vibrator.class);
                    if (v != null && v.hasVibrator()) v.vibrate(VibrationEffect.createOneShot(50, VibrationEffect.DEFAULT_AMPLITUDE),
                            new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION).build());
                }); }
                public void clip(byte[] pcm) { main.post(() -> {
                    if (!active() || input == null) return;
                    show("Replying on this phone. Microphone paused.");
                    long released = System.nanoTime();
                    Intent battery = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
                    int plugged = battery == null ? -1 : battery.getIntExtra(BatteryManager.EXTRA_PLUGGED, -1);
                    turns.execute(() -> send(pcm, released, plugged));
                }); }
                public void failed() { main.post(BackgroundVoiceService.this::finishSession); }
            });
        } catch (Exception | LinkageError error) { finishSession(); }
    }
    private void send(byte[] pcm, long released, int plugged) {
        HttpURLConnection c = null; boolean rearm = false;
        try {
            if (!active() || !permitted(this)) return;
            c = (HttpURLConnection) new URL(DebugVoiceRuntime.BRIDGE + "/utterance").openConnection(Proxy.NO_PROXY);
            inFlight = c;
            c.setInstanceFollowRedirects(false); c.setConnectTimeout(1500); c.setReadTimeout(55000);
            c.setRequestMethod("POST"); c.setRequestProperty("X-Sora-Probe", runtime.nonce);
            c.setRequestProperty("X-Sora-Release-Ns", Long.toString(released));
            c.setRequestProperty("X-Sora-Release-Plugged", Integer.toString(plugged));
            c.setRequestProperty("Content-Type", "application/octet-stream");
            c.setFixedLengthStreamingMode(pcm.length); c.setDoOutput(true);
            if (!active()) return;
            try (OutputStream out = c.getOutputStream()) { out.write(pcm); }
            int code = c.getResponseCode();
            android.util.Log.i("SoraBackgroundVoice", "reply_http_" + code);
            rearm = code == 200 || code == 422;
            if (rearm && active()) {
                File temporary = new File(getFilesDir(), "debug-voice/utterance.pcm");
                if (temporary.exists() && !temporary.delete()) rearm = false;
            }
        } catch (IOException | RuntimeException ignored) {
            // Outcome may be uncertain. Never replay an action automatically.
        } finally {
            if (c != null) c.disconnect(); inFlight = null;
            final boolean completed = rearm;
            main.post(() -> { if (completed && active() && input != null) input.resume(); else finishSession(); });
        }
    }
    private void finishSession() {
        if (closing) return;
        closing = true; enabled = false; engaged = true;
        summary = "Background voice stopped. Review saved tasks before retrying an interrupted request.";
        synchronized (BackgroundVoiceService.class) {
            ADMISSION.cancel();
            if (pendingOwner != null) { pendingOwner.close(); pendingOwner = null; }
        }
        android.util.Log.i("SoraBackgroundVoice", "stopping");
        main.removeCallbacksAndMessages(null);
        if (input != null) { input.close(); input = null; }
        if (accountListener != null) MiruProfileStore.globals(this).unregisterOnSharedPreferenceChangeListener(accountListener);
        if (owner != null) owner.close();
        HttpURLConnection request = inFlight; if (request != null) request.disconnect();
        if (cpu != null && cpu.isHeld()) cpu.release();
        if (runtime != null) runtime.requestStop();
        turns.shutdown();
        lifecycle.execute(() -> {
            // Wait for any current request to exit before a new owner may acquire fixed ports.
            try { turns.awaitTermination(60, TimeUnit.SECONDS); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            if (runtime != null) runtime.close();
            main.post(() -> { engaged = false; stopForeground(STOP_FOREGROUND_REMOVE); stopSelf(); android.util.Log.i("SoraBackgroundVoice", "stopped"); });
        });
        lifecycle.shutdown();
    }
    @Override public void onDestroy() { finishSession(); super.onDestroy(); }
    @Override public void onTaskRemoved(Intent root) { finishSession(); }
    @Override public IBinder onBind(Intent intent) { return null; }
}
