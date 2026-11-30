package com.miru.companion;

import static org.junit.Assert.*;

import android.app.Activity;
import android.app.Instrumentation;
import android.app.Notification;
import android.app.NotificationManager;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.os.ParcelFileDescriptor;
import android.os.SystemClock;
import android.service.notification.StatusBarNotification;

import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;

import org.json.JSONObject;
import org.junit.Assume;
import org.junit.Test;
import org.junit.runner.RunWith;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.lang.reflect.Method;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.time.Duration;
import java.time.ZoneOffset;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;

/** Run only in a newly installed, disposable standard-package test app. */
@RunWith(AndroidJUnit4.class)
public class ReminderNotificationInstrumentedTest {
    private static final String TITLE = "Sora reminder qualification";
    private static final String BASE = "http://127.0.0.1:5001";

    interface Check { boolean ready() throws Exception; }

    private void await(Check check, long timeout, String label) throws Exception {
        long end = SystemClock.elapsedRealtime() + timeout;
        while (SystemClock.elapsedRealtime() < end) {
            if (check.ready()) return;
            SystemClock.sleep(250);
        }
        fail(label);
    }

    private Context context() {
        Context context = InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("Only run in the separate disposable package", "com.miru.companion", context.getPackageName());
        assertEquals("Explicit disposable-test opt-in required", "1",
                InstrumentationRegistry.getArguments().getString("sora_disposable_reminder_test"));
        assertTrue("Fresh-install harness marker required", new File(context.getFilesDir(), "sora-reminder-test-only").isFile());
        return context;
    }

    private Activity open(Context context) throws Exception {
        Instrumentation instrumentation = InstrumentationRegistry.getInstrumentation();
        Activity activity = instrumentation.startActivitySync(new Intent()
                .setClassName(context, "com.miru.companion.MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        await(() -> (Boolean) invoke("MiruPythonRuntime", "isReady", new Class<?>[0]),
                60000, "Embedded backend did not start");
        return activity;
    }

    // Instrumentation and app DEX classes can use different runtime packages.
    // Keep test access here rather than widening the app's production API.
    private Object invoke(String owner, String name, Class<?>[] types, Object... args) throws Exception {
        Class<?> type = context().getClassLoader().loadClass("com.miru.companion." + owner);
        Method method = type.getDeclaredMethod(name, types);
        method.setAccessible(true);
        return method.invoke(null, args);
    }

    private String profileString(String name, Context context) throws Exception {
        return (String) invoke("MiruProfileStore", name, new Class<?>[]{Context.class}, context);
    }

    private boolean serviceRunning() throws Exception {
        Class<?> type = context().getClassLoader().loadClass("com.miru.companion.MiruConnectionService");
        Field field = type.getDeclaredField("isRunning");
        field.setAccessible(true);
        return field.getBoolean(null);
    }

    private JSONObject request(String method, String path, JSONObject body, String token, String secret, int expected) throws Exception {
        HttpURLConnection connection = (HttpURLConnection) new URL(BASE + path).openConnection();
        try {
            connection.setInstanceFollowRedirects(false);
            connection.setConnectTimeout(5000);
            connection.setReadTimeout(5000);
            connection.setRequestMethod(method);
            if (token != null) connection.setRequestProperty("Authorization", "Bearer " + token);
            if (secret != null) connection.setRequestProperty("X-Miru-Client-Secret", secret);
            if (body != null) {
                byte[] bytes = body.toString().getBytes(StandardCharsets.UTF_8);
                connection.setRequestProperty("Content-Type", "application/json");
                connection.setDoOutput(true);
                try (OutputStream output = connection.getOutputStream()) { output.write(bytes); }
            }
            assertEquals("Unexpected HTTP status for test operation", expected, connection.getResponseCode());
            try (InputStream input = connection.getInputStream(); ByteArrayOutputStream output = new ByteArrayOutputStream()) {
                byte[] buffer = new byte[2048];
                int count;
                while ((count = input.read(buffer)) != -1) {
                    assertTrue("Response too large", output.size() + count <= 65536);
                    output.write(buffer, 0, count);
                }
                return new JSONObject(output.toString("UTF-8"));
            }
        } finally { connection.disconnect(); }
    }

    private void shell(String command) throws Exception {
        ParcelFileDescriptor descriptor = InstrumentationRegistry.getInstrumentation().getUiAutomation().executeShellCommand(command);
        try (InputStream input = new ParcelFileDescriptor.AutoCloseInputStream(descriptor)) {
            byte[] buffer = new byte[1024];
            while (input.read(buffer) != -1) { /* Do not echo test-app data. */ }
        }
    }

    private StatusBarNotification notification(Context context, String tag) {
        for (StatusBarNotification notification : context.getSystemService(NotificationManager.class).getActiveNotifications()) {
            if (tag.equals(notification.getTag()) && notification.getId() == 4100) return notification;
        }
        return null;
    }

    private void startService(Context context, String token) throws Exception {
        Intent intent = new Intent(context, MiruConnectionService.class)
                .putExtra("serverUrl", BASE).putExtra("authToken", token)
                .putExtra("deviceId", profileString("getOrCreateInstallDeviceId", context));
        context.startForegroundService(intent);
        await(this::serviceRunning, 10000, "Companion service did not start");
    }

    private void save(Context context, String name, JSONObject data) throws Exception {
        try (FileOutputStream output = new FileOutputStream(new File(context.getFilesDir(), name))) {
            output.write(data.toString().getBytes(StandardCharsets.UTF_8));
            output.getFD().sync();
        }
    }

    @Test public void permissionAndDelivery() throws Exception {
        Assume.assumeTrue(Build.VERSION.SDK_INT >= 33);
        Context context = context();
        open(context);
        NotificationManager manager = context.getSystemService(NotificationManager.class);
        assertFalse("Install a fresh disposable package with notification permission denied", manager.areNotificationsEnabled());
        String secret = profileString("getOrCreateClientSecret", context);
        JSONObject account = request("POST", "/api/client/local/start", new JSONObject(), null, secret, 200);
        String token = account.getString("token");
        invoke("MiruProfileStore", "activateProfile", new Class<?>[]{Context.class, String.class, String.class,
                String.class, String.class, String.class}, context, "local", BASE, account.getString("user_id"), token, "");
        invoke("MiruProfileStore", "updateActiveTransport", new Class<?>[]{Context.class, String.class, String.class,
                String.class}, context, BASE, token, profileString("getOrCreateInstallDeviceId", context));
        String profile = profileString("activeProfileKey", context);

        ZonedDateTime now = ZonedDateTime.now(ZoneOffset.UTC);
        ZonedDateTime due = now.plusMinutes(1).truncatedTo(ChronoUnit.MINUTES);
        if (Duration.between(now, due).getSeconds() < 15) due = due.plusMinutes(1);
        String localTime = due.format(DateTimeFormatter.ofPattern("uuuu-MM-dd HH:mm"));
        JSONObject scheduled = request("POST", "/api/reminders", new JSONObject().put("title", TITLE)
                .put("local_time", localTime).put("timezone", "UTC"), token, null, 201);
        JSONObject cancelled = request("POST", "/api/reminders", new JSONObject().put("title", "Cancelled qualification")
                .put("local_time", localTime).put("timezone", "UTC"), token, null, 201);
        request("POST", "/api/reminders/" + cancelled.getString("id") + "/cancel",
                new JSONObject().put("revision", cancelled.getInt("revision")), token, null, 200);
        startService(context, token);
        long wait = Math.max(0, due.toInstant().toEpochMilli() - System.currentTimeMillis()) + 18000;
        SystemClock.sleep(wait);
        String path = "/api/reminders/" + scheduled.getString("id");
        assertEquals("Denied permission must leave due work unclaimed", "scheduled",
                request("GET", path, null, token, null, 200).getString("state"));
        String tag = profile + ":" + scheduled.getString("delivery_id");
        assertNull(notification(context, tag));
        shell("pm grant com.miru.companion android.permission.POST_NOTIFICATIONS");
        await(manager::areNotificationsEnabled, 5000, "Notification permission not granted");
        shell("input keyevent KEYCODE_HOME");
        await(() -> "delivered".equals(request("GET", path, null, token, null, 200).getString("state")),
                45000, "Due reminder was not acknowledged");
        await(() -> notification(context, tag) != null, 5000, "Actual Android notification missing");
        assertEquals(TITLE, notification(context, tag).getNotification().extras.getCharSequence(Notification.EXTRA_TEXT).toString());
        assertTrue(context.getSharedPreferences("sora_reminder_deliveries", Context.MODE_PRIVATE).getBoolean(tag, false));
        assertNull(notification(context, profile + ":" + cancelled.getString("delivery_id")));
        assertEquals("cancelled", request("GET", "/api/reminders/" + cancelled.getString("id"), null, token, null, 200).getString("state"));
        JSONObject delivered = request("GET", path, null, token, null, 200);
        save(context, "reminder-qualification-state.json", new JSONObject().put("id", scheduled.getString("id"))
                .put("tag", tag).put("revision", delivered.getInt("revision"))
                .put("pid", android.os.Process.myPid()));
        manager.cancel(tag, 4100); // Simulate dismissal before the process-restart check.
        context.stopService(new Intent(context, MiruConnectionService.class));
        save(context, "reminder-qualification.json", new JSONObject().put("actual_notification_seen", true)
                .put("permission_denial_kept_work_pending", true).put("cancelled_not_posted", true)
                .put("receipt_saved", true).put("background_service_delivery", true));
    }

    @Test public void afterProcessRestartDoesNotRepeat() throws Exception {
        Context context = context();
        open(context);
        JSONObject state = new JSONObject(new String(Files.readAllBytes(new File(context.getFilesDir(),
                "reminder-qualification-state.json").toPath()), StandardCharsets.UTF_8));
        assertNotEquals("Expected a fresh application process", state.getInt("pid"), android.os.Process.myPid());
        String token = context.getSharedPreferences("miru_prefs", Context.MODE_PRIVATE).getString("miru_auth_token", "");
        assertFalse("Saved local account missing", token.isEmpty());
        assertTrue(context.getSharedPreferences("sora_reminder_deliveries", Context.MODE_PRIVATE).getBoolean(state.getString("tag"), false));
        startService(context, token);
        shell("input keyevent KEYCODE_HOME");
        SystemClock.sleep(32000); // More than two 15-second polling intervals.
        assertTrue("Restarted companion service did not stay active", serviceRunning());
        JSONObject row = request("GET", "/api/reminders/" + state.getString("id"), null, token, null, 200);
        assertEquals("delivered", row.getString("state"));
        assertEquals(state.getInt("revision"), row.getInt("revision"));
        assertNull("Dismissed reminder was posted again", notification(context, state.getString("tag")));
        context.stopService(new Intent(context, MiruConnectionService.class));
        JSONObject report = new JSONObject(new String(Files.readAllBytes(new File(context.getFilesDir(),
                "reminder-qualification.json").toPath()), StandardCharsets.UTF_8));
        report.put("no_repeat_after_app_process_restart", true);
        save(context, "reminder-qualification.json", report);
    }
}
