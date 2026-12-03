package com.miru.companion;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import android.util.Log;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.Proxy;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.HashSet;
import java.util.Set;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/** Local-phone reminders, only while the existing user-enabled service runs. */
final class SoraReminderClient implements ReminderDelivery.Transport, ReminderDelivery.Notifications {
    private static final String CHANNEL = "sora_reminders";
    private static final int NOTIFICATION_ID = 4100;
    private final Context context;
    private final String origin, token, profile;
    private final SharedPreferences ledger;
    private final ScheduledExecutorService executor = Executors.newSingleThreadScheduledExecutor();
    private volatile boolean closed = false;
    private volatile boolean authorized = true;
    private volatile HttpURLConnection inFlight;
    private final Set<String> postedThisSession = new HashSet<>();
    private final Runnable completed;
    private final java.util.concurrent.atomic.AtomicBoolean refreshQueued=new java.util.concurrent.atomic.AtomicBoolean();

    SoraReminderClient(Context context, String origin, String token, String profile) {
        this(context,origin,token,profile,()->{});
    }
    SoraReminderClient(Context context, String origin, String token, String profile,Runnable completed) {
        this.context = context.getApplicationContext();
        this.origin = localOrigin(origin);
        if (token == null || token.isEmpty() || profile == null || profile.isEmpty()) {
            throw new IllegalArgumentException("An active local account is required");
        }
        this.token = token;
        this.profile = profile;
        this.completed = completed;
        if(!active())throw new IllegalArgumentException("An active local account is required");
        this.ledger = this.context.getSharedPreferences("sora_reminder_deliveries", Context.MODE_PRIVATE);
        if (Build.VERSION.SDK_INT >= 26) {
            manager().createNotificationChannel(new NotificationChannel(CHANNEL, "Sora Reminders", NotificationManager.IMPORTANCE_DEFAULT));
        }
    }

    static String localOrigin(String value) {
        return ReminderDelivery.localOrigin(value);
    }

    void start() {
        executor.scheduleWithFixedDelay(this::tick,0,15,TimeUnit.SECONDS);
    }

    void refreshNow() {
        if(!closed && refreshQueued.compareAndSet(false,true))try{
            executor.execute(()->{refreshQueued.set(false);tick();});
        }catch(java.util.concurrent.RejectedExecutionException ignored){refreshQueued.set(false);}
    }

    private void tick() {
            try {
                ReminderDelivery.tick(this, this, this::active);
                if(active() && PhoneReminderAlarms.enabled(context)) {
                    JSONObject next=request("next-wake",null);
                    Long at=next.isNull("wake_at")?null:java.time.OffsetDateTime.parse(next.getString("wake_at")).toInstant().toEpochMilli();
                    PhoneReminderAlarms.schedule(context,profile,at);
                }
            } catch (Exception ignored) {
                // Never log a reminder title, account credential, lease or response.
                Log.w("SoraReminders", "Reminder delivery paused; pending work is retained");
                if(active() && !PhoneReminderAlarms.prefs(context).getBoolean("armed",false)) {
                    long due=PhoneReminderAlarms.prefs(context).getLong("due",0);
                    if(due>0)PhoneReminderAlarms.schedule(context,profile,due);
                }
            } finally {
                completed.run();
            }
    }

    private boolean active() {
        SharedPreferences p=MiruProfileStore.globals(context);
        try {
            return !closed && authorized && profile.equals(MiruProfileStore.activeProfileKey(context))
                && "local".equals(p.getString("active_profile_mode",""))
                && token.equals(p.getString("miru_auth_token",""))
                && origin.equals(localOrigin(p.getString("miru_server_url","")));
        }catch(IllegalArgumentException ignored){return false;}
    }

    boolean matches(String origin, String token, String profile) {
        try {
            return active() && this.origin.equals(localOrigin(origin))
                    && this.token.equals(token) && this.profile.equals(profile);
        } catch (IllegalArgumentException ignored) { return false; }
    }

    synchronized void close(boolean clearVisible) {
        closed = true;
        executor.shutdownNow();
        HttpURLConnection connection = inFlight;
        if (connection != null) connection.disconnect();
        if (clearVisible) {
            for (String tag : postedThisSession) manager().cancel(tag, NOTIFICATION_ID);
            for (String key : ledger.getAll().keySet()) {
                if (key.startsWith(profile + ":")) manager().cancel(key, NOTIFICATION_ID);
            }
        }
    }

    private NotificationManager manager() {
        return context.getSystemService(NotificationManager.class);
    }

    @Override public boolean permitted() {
        if (!active() || !manager().areNotificationsEnabled()) return false;
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationChannel channel = manager().getNotificationChannel(CHANNEL);
            return channel != null && channel.getImportance() != NotificationManager.IMPORTANCE_NONE;
        }
        return true;
    }

    @Override public boolean wasPosted(String deliveryId) {
        return ledger.getBoolean(profile + ":" + deliveryId, false);
    }

    @Override public void remember(String deliveryId) throws IOException {
        if (!ledger.edit().putBoolean(profile + ":" + deliveryId, true).commit()) {
            throw new IOException("Unable to persist notification receipt");
        }
    }

    @Override public synchronized void post(ReminderDelivery.Item item) throws IOException {
        if (!permitted()) throw new IOException("Notifications unavailable");
        Intent tap = new Intent(context,PhoneReminderControlsActivity.class);
        tap.setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        PendingIntent pending = PendingIntent.getActivity(context, NOTIFICATION_ID, tap,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder builder = Build.VERSION.SDK_INT >= 26
                ? new Notification.Builder(context, CHANNEL) : new Notification.Builder(context);
        manager().notify(profile + ":" + item.deliveryId, NOTIFICATION_ID, builder
                .setSmallIcon(context.getApplicationInfo().icon).setContentTitle("Sora Reminder")
                .setContentText(item.title).setStyle(new Notification.BigTextStyle().bigText(item.title))
                .setVisibility(Notification.VISIBILITY_PRIVATE).setOnlyAlertOnce(true)
                .setAutoCancel(true).setContentIntent(pending).build());
        postedThisSession.add(profile + ":" + item.deliveryId);
    }

    @Override public List<ReminderDelivery.Item> claim() throws IOException {
        try {
            JSONArray rows = request("deliveries/claim", new JSONObject()).getJSONArray("deliveries");
            if (rows.length() > 10) throw new IOException("Invalid delivery count");
            List<ReminderDelivery.Item> result = new ArrayList<>();
            for (int index = 0; index < rows.length(); index++) {
                JSONObject row = rows.getJSONObject(index);
                String id = uuid(row.getString("id")), delivery = uuid(row.getString("delivery_id"));
                String title = row.getString("title"), lease = row.getString("lease_token");
                if (title.trim().isEmpty() || title.codePointCount(0, title.length()) > 240
                        || !lease.matches("[A-Za-z0-9_-]{43}")) throw new IOException("Invalid reminder delivery");
                result.add(new ReminderDelivery.Item(id, delivery, title, lease));
            }
            return result;
        } catch (JSONException | IllegalArgumentException error) {
            throw new IOException("Invalid reminder response");
        }
    }

    private static String uuid(String value) {
        if (!UUID.fromString(value).toString().equals(value)) throw new IllegalArgumentException("Invalid delivery ID");
        return value;
    }

    @Override public void acknowledge(ReminderDelivery.Item item) throws IOException {
        try {
            JSONObject body = new JSONObject().put("delivery_id", item.deliveryId).put("lease_token", item.leaseToken);
            JSONObject result = request(item.id + "/ack", body);
            String state = result.getString("state");
            if ("cancelled".equals(state)) {
                // A linked task may have completed between claim and acknowledgement.
                manager().cancel(profile + ":" + item.deliveryId, NOTIFICATION_ID);
            } else if (!"delivered".equals(state)) {
                throw new IOException("Unexpected acknowledgement state");
            }
        } catch (JSONException error) {
            throw new IOException("Invalid delivery acknowledgement");
        }
    }

    private JSONObject request(String path, JSONObject body) throws IOException {
        if (!active()) throw new IOException("Account session ended");
        HttpURLConnection connection = (HttpURLConnection) URI.create(origin + "/api/reminders/" + path).toURL().openConnection(Proxy.NO_PROXY);
        inFlight = connection;
        try {
            connection.setInstanceFollowRedirects(false);
            connection.setConnectTimeout(5000);
            connection.setReadTimeout(5000);
            connection.setRequestMethod(body==null?"GET":"POST");
            connection.setRequestProperty("Authorization", "Bearer " + token);
            connection.setRequestProperty("Content-Type", "application/json");
            if(body!=null){
                connection.setDoOutput(true);
                byte[] bytes = body.toString().getBytes(StandardCharsets.UTF_8);
                connection.setFixedLengthStreamingMode(bytes.length);
                try (OutputStream stream = connection.getOutputStream()) { stream.write(bytes); }
            }
            int status = connection.getResponseCode();
            if (status == 401 || status == 403) authorized = false;
            if (status != 200) throw new IOException("Reminder operation rejected");
            try (InputStream stream = connection.getInputStream(); ByteArrayOutputStream result = new ByteArrayOutputStream()) {
                byte[] buffer = new byte[2048];
                int read;
                while ((read = stream.read(buffer)) != -1) {
                    if (result.size() + read > 65536) throw new IOException("Reminder response too large");
                    result.write(buffer, 0, read);
                }
                if(!active())throw new IOException("Account session changed");
                return new JSONObject(result.toString("UTF-8"));
            } catch (JSONException error) {
                throw new IOException("Invalid reminder response");
            }
        } finally {
            inFlight = null;
            connection.disconnect();
        }
    }
}
