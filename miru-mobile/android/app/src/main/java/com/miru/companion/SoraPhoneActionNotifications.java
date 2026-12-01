package com.miru.companion;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Build;
import android.util.Log;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/** Generic review notices, only while the owner-enabled companion service runs. */
final class SoraPhoneActionNotifications {
    static final String CHANNEL="sora_phone_actions";
    static final int ID=4200;
    private final Context context;
    private final LocalPhoneActionClient client;
    private final SharedPreferences receipts;
    private final ScheduledExecutorService worker=Executors.newSingleThreadScheduledExecutor();
    private volatile boolean closed;
    SoraPhoneActionNotifications(Context context,String origin,String token,String profile) {
        this.context=context.getApplicationContext();
        client=new LocalPhoneActionClient(context,origin,token,profile);
        receipts=context.getSharedPreferences("sora_phone_action_notices",Context.MODE_PRIVATE);
        if (Build.VERSION.SDK_INT>=26) manager().createNotificationChannel(new NotificationChannel(CHANNEL,"Sora Phone Requests",NotificationManager.IMPORTANCE_DEFAULT));
    }
    private NotificationManager manager() { return context.getSystemService(NotificationManager.class); }
    private String prefix() { return client.profile+":phone:"; }
    boolean matches(String origin,String token,String profile) { return !closed && client.matches(origin,token,profile); }
    void start() {
        worker.scheduleWithFixedDelay(() -> {
            try { tick(); }
            catch (Exception ignored) { Log.w("SoraPhoneActions","Phone request review paused"); }
        },0,15,TimeUnit.SECONDS);
    }
    void tick() throws Exception {
        if (closed || !client.active() || !manager().areNotificationsEnabled()) return;
        if (Build.VERSION.SDK_INT>=26) {
            NotificationChannel channel=manager().getNotificationChannel(CHANNEL);
            if (channel==null || channel.getImportance()==NotificationManager.IMPORTANCE_NONE) return;
        }
        List<PhoneActionPolicy.Preview> rows=client.pending();
        Set<String> active=new HashSet<>();
        for (PhoneActionPolicy.Preview row:rows) {
            if (closed || !client.active()) return;
            String tag=prefix()+row.id;
            active.add(tag);
            synchronized (this) {
            if (closed || !client.active()) return;
            if (receipts.getBoolean(tag,false)) continue;
            Intent tap=new Intent(context,SoraPhoneActionActivity.class)
                    .setData(Uri.parse("sora-phone-action:"+client.profile+":"+row.id))
                    .putExtra("request_id",row.id).putExtra("profile",client.profile)
                    .setFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TASK);
            PendingIntent pending=PendingIntent.getActivity(context,ID,tap,
                    PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
            Notification.Builder builder=Build.VERSION.SDK_INT>=26
                    ?new Notification.Builder(context,CHANNEL):new Notification.Builder(context);
            builder
                    .setSmallIcon(context.getApplicationInfo().icon).setContentTitle("Sora phone request")
                    .setContentText("call".equals(row.kind)?"Tap to review a call request":"Tap to review an SMS request")
                    .setVisibility(Notification.VISIBILITY_PRIVATE).setOnlyAlertOnce(true).setAutoCancel(true)
                    .setContentIntent(pending);
            if (Build.VERSION.SDK_INT>=26) builder.setTimeoutAfter(Math.max(1,row.expiresAt*1000-System.currentTimeMillis()));
            manager().notify(tag,ID,builder.build());
            if (!receipts.edit().putBoolean(tag,true).commit()) throw new java.io.IOException("Receipt unavailable");
            }
        }
        for (String tag:receipts.getAll().keySet()) {
            if (tag.startsWith(prefix()) && !active.contains(tag)) {
                manager().cancel(tag,ID);
                receipts.edit().remove(tag).commit();
            }
        }
    }
    synchronized void close(boolean clearVisible) {
        closed=true; client.close(); worker.shutdownNow();
        if (clearVisible) {
            for (String tag:receipts.getAll().keySet()) {
                if (tag.startsWith(prefix())) {
                    manager().cancel(tag,ID);
                    receipts.edit().remove(tag).commit();
                }
            }
        }
    }
}
