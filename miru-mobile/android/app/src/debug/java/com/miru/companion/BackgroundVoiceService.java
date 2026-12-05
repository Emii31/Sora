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
    private static final String CHANNEL = "sora_background_voice_test";
    private static final int NOTIFICATION = 5401;
    private static final BackgroundVoiceAdmission ADMISSION = new BackgroundVoiceAdmission();
    private static LocalPhoneActionClient pendingOwner;
    private static int pendingMinutes;
    private static volatile boolean engaged;
    private static volatile String summary = "Background voice is off";
    private final Handler main = new Handler(Looper.getMainLooper());
    private final ExecutorService lifecycle = Executors.newSingleThreadExecutor();
    private final ExecutorService turns = Executors.newSingleThreadExecutor();
    private volatile boolean enabled;
    private boolean closing;
    private volatile BackgroundVoiceSession session;
    private BroadcastReceiver powerListener;
    private LocalPhoneActionClient owner;
    private DebugVoiceRuntime runtime;
    private ForegroundWakeInput input;
    private PowerManager.WakeLock cpu;
    private volatile HttpURLConnection inFlight;
    private SharedPreferences.OnSharedPreferenceChangeListener accountListener;
    private final Runnable safetyCheck = new Runnable() {
        public void run() {
            if (!enabled || owner == null || !owner.active()) { finishSession("account_changed"); return; }
            if (session == null || session.expired(SystemClock.elapsedRealtime())) { finishSession("time_limit"); return; }
            if (!permitted(BackgroundVoiceService.this)) { finishSession("permission_or_notifications"); return; }
            if (getSystemService(android.media.AudioManager.class).getMode() != android.media.AudioManager.MODE_NORMAL) {
                finishSession("audio_interruption"); return;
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
        return startFromVisible(activity, 15);
    }
    static synchronized boolean startFromVisible(Activity activity, int minutes) {
        if (!BuildConfig.SORA_BACKGROUND_VOICE || engaged || activity.isFinishing() || activity.isDestroyed()
                || !activity.hasWindowFocus() || !permitted(activity) || !DebugVoiceSetup.installed(activity)) return false;
        try { BackgroundVoiceSession.durationMillis(minutes); } catch (IllegalArgumentException invalid) { return false; }
        LocalPhoneActionClient scope = null;
        try {
            scope = LocalPhoneActionClient.current(activity, MiruProfileStore.activeProfileKey(activity));
            String ticket = ADMISSION.issue(SystemClock.elapsedRealtime(), true, true, scope.active());
            pendingOwner = scope;
            pendingMinutes = minutes;
            engaged = true;
            summary = "Starting background voice…";
            activity.startForegroundService(new Intent(activity, BackgroundVoiceService.class)
                    .setAction(START).putExtra("ticket", ticket));
            return true;
        } catch (RuntimeException error) {
            ADMISSION.cancel(); pendingOwner = null; pendingMinutes = 0; engaged = false;
            if (scope != null) scope.close();
            summary = "Background voice could not start. Keep Sora open and try again.";
            return false;
        }
    }
    static void stopFromOwner(Context c) {
        c.stopService(new Intent(c, BackgroundVoiceService.class));
    }
    private boolean active() {
        BackgroundVoiceSession current = session;
        return enabled && owner != null && owner.active() && current != null && !current.expired(SystemClock.elapsedRealtime());
    }
    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null && STOP.equals(intent.getAction())) { finishSession("owner_stop"); return START_NOT_STICKY; }
        if (enabled || closing) return START_NOT_STICKY;
        final int minutes;
        synchronized (BackgroundVoiceService.class) {
            owner = pendingOwner; pendingOwner = null;
            minutes = pendingMinutes; pendingMinutes = 0;
            boolean accepted = intent != null && START.equals(intent.getAction()) && BuildConfig.SORA_BACKGROUND_VOICE
                    && ADMISSION.consume(intent.getStringExtra("ticket"), SystemClock.elapsedRealtime(), owner != null && owner.active());
            if (!accepted || !permitted(this)) {
                ADMISSION.cancel(); finishSession(); return START_NOT_STICKY;
            }
        }
        session = new BackgroundVoiceSession(minutes, SystemClock.elapsedRealtime(), readPower(null));
        enabled = true; engaged = true;
        try {
            NotificationManager n = getSystemService(NotificationManager.class);
            n.createNotificationChannel(new NotificationChannel(CHANNEL, "Sora background voice", NotificationManager.IMPORTANCE_LOW));
            startForeground(NOTIFICATION, notification("Preparing offline voice — " + minutes + "-minute session"), ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE);
            android.util.Log.i("SoraBackgroundVoice", "owner_started_bounded_session");
            cpu = getSystemService(PowerManager.class).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "Sora:BackgroundVoiceTest");
            cpu.setReferenceCounted(false); cpu.acquire(BackgroundVoiceSession.durationMillis(minutes) + 10000);
            accountListener = (p, k) -> { if (!active()) main.post(() -> finishSession("account_changed")); };
            MiruProfileStore.globals(this).registerOnSharedPreferenceChangeListener(accountListener);
            powerListener = new BroadcastReceiver() {
                @Override public void onReceive(Context ignored, Intent battery) {
                    if (enabled) session.observe(readPower(battery));
                }
            };
            registerReceiver(powerListener, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
            main.postDelayed(() -> finishSession("time_limit"), BackgroundVoiceSession.durationMillis(minutes));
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
                            main.post(() -> show("Preparing conversation before listening…"));
                            int warmup = VoiceChatWarmup.run(token, MiruProfileStore.getOrCreateClientSecret(BackgroundVoiceService.this),
                                    thisServiceActive(), connection -> inFlight = connection);
                            android.util.Log.i("SoraBackgroundVoice", "chat_warmup_http_" + warmup);
                            main.post(BackgroundVoiceService.this::listen);
                        } catch (Exception | LinkageError error) { main.post(() -> finishSession("startup_failed")); }
                    });
                }); }
                public void onError(String ignored) { main.post(() -> finishSession("startup_failed")); }
            });
        } catch (RuntimeException error) { finishSession("startup_failed"); }
        return START_NOT_STICKY;
    }
    private Notification notification(String text) {
        PendingIntent stop = PendingIntent.getService(this, 0, new Intent(this, BackgroundVoiceService.class).setAction(STOP), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        PendingIntent open = PendingIntent.getActivity(this, 0, new Intent(this, PushToTalkProbeActivity.class), PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        return new Notification.Builder(this, CHANNEL).setSmallIcon(android.R.drawable.ic_btn_speak_now)
                .setContentTitle("Sora background voice — " + session.minutes + " minutes").setContentText(text)
                .setContentIntent(open).setOngoing(true).setOnlyAlertOnce(true)
                .addAction(new Notification.Action.Builder(null, "Stop listening", stop).build()).build();
    }
    private java.util.function.BooleanSupplier thisServiceActive() { return this::active; }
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
                    session.wake();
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
                public void noSpeech() { main.post(() -> { if(active()) { session.captureNoSpeech(); retryAfterNoSpeech(); } }); }
                public void failed() { main.post(() -> finishSession("microphone_unavailable")); }
            });
        } catch (Exception | LinkageError error) { finishSession("microphone_unavailable"); }
    }
    private void send(byte[] pcm, long released, int plugged) {
        HttpURLConnection c = null; boolean rearm = false; int status = -1;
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
            status = code;
            session.reply(code);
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
            final int finalStatus = status;
            main.post(() -> {
                if (completed && active() && input != null) { if(finalStatus==422)retryAfterNoSpeech();else input.resume(); }
                else finishSession("turn_failed");
            });
        }
    }
    private void finishSession() {
        finishSession("service_stopped");
    }
    private void retryAfterNoSpeech() {
        if(!active() || input==null)return;
        ForegroundWakeInput source=input;
        show("I didn't catch the question. Say Hey Sora and try again.");
        Vibrator v=getSystemService(Vibrator.class);
        if(v!=null && v.hasVibrator())v.vibrate(VibrationEffect.createWaveform(new long[]{0,40,80,40},-1),
                new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION).build());
        main.postDelayed(()->{if(active() && input==source)source.resume();},500);
    }
    private void finishSession(String reason) {
        if (closing) return;
        closing = true; enabled = false; engaged = true;
        final java.util.Map<String, Object> report = session == null ? null
                : session.finish(SystemClock.elapsedRealtime(), reason, readPower(null));
        summary = "Background voice stopped. Review saved tasks before retrying an interrupted request.";
        synchronized (BackgroundVoiceService.class) {
            ADMISSION.cancel();
            pendingMinutes = 0;
            if (pendingOwner != null) { pendingOwner.close(); pendingOwner = null; }
        }
        android.util.Log.i("SoraBackgroundVoice", "stopping");
        main.removeCallbacksAndMessages(null);
        if (input != null) { input.close(); input = null; }
        if (accountListener != null) MiruProfileStore.globals(this).unregisterOnSharedPreferenceChangeListener(accountListener);
        if (powerListener != null) {
            try { unregisterReceiver(powerListener); } catch (IllegalArgumentException ignored) {}
        }
        if (owner != null) owner.close();
        HttpURLConnection request = inFlight; if (request != null) request.disconnect();
        if (cpu != null && cpu.isHeld()) cpu.release();
        if (runtime != null) runtime.requestStop();
        turns.shutdown();
        lifecycle.execute(() -> {
            // Wait for any current request to exit before a new owner may acquire fixed ports.
            try { turns.awaitTermination(60, TimeUnit.SECONDS); } catch (InterruptedException e) { Thread.currentThread().interrupt(); }
            if (runtime != null) runtime.close();
            if (report != null) saveReport(report);
            main.post(() -> { engaged = false; stopForeground(STOP_FOREGROUND_REMOVE); stopSelf(); android.util.Log.i("SoraBackgroundVoice", "stopped"); });
        });
        lifecycle.shutdown();
    }
    private BackgroundVoiceSession.Power readPower(Intent battery) {
        try {
            if (battery == null) battery = registerReceiver(null, new IntentFilter(Intent.ACTION_BATTERY_CHANGED));
            int level = battery == null ? -1 : battery.getIntExtra(BatteryManager.EXTRA_LEVEL, -1);
            int scale = battery == null ? -1 : battery.getIntExtra(BatteryManager.EXTRA_SCALE, -1);
            Integer percent = scale > 0 && level >= 0 && level <= scale ? (int)(level * 100L / scale) : null;
            boolean known = battery != null && battery.hasExtra(BatteryManager.EXTRA_PLUGGED);
            boolean plugged = known && battery.getIntExtra(BatteryManager.EXTRA_PLUGGED, -1) != 0;
            int charge = getSystemService(BatteryManager.class).getIntProperty(BatteryManager.BATTERY_PROPERTY_CHARGE_COUNTER);
            return new BackgroundVoiceSession.Power(percent, charge, known, plugged);
        } catch (RuntimeException error) { return new BackgroundVoiceSession.Power(null, null, false, false); }
    }
    private void saveReport(java.util.Map<String, Object> report) {
        boolean saved = BackgroundVoiceSessionEvidence.save(this, report);
        android.util.Log.i("SoraBackgroundVoice", saved ? "session_summary_saved" : "session_summary_unavailable");
    }
    @Override public void onDestroy() { finishSession(); super.onDestroy(); }
    @Override public void onTaskRemoved(Intent root) { finishSession(); }
    @Override public IBinder onBind(Intent intent) { return null; }
}
