package com.miru.companion;

import android.Manifest;
import android.app.AlarmManager;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.os.Build;

/** Private time-only wake metadata; never puts a title or bearer in an Intent. */
final class PhoneReminderAlarms {
    private PhoneReminderAlarms() {}
    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("sora_local_reminder_wake",0); }
    static boolean enabled(Context c) {
        SharedPreferences p=prefs(c);
        return p.getBoolean("enabled",false) && p.getString("profile","").equals(MiruProfileStore.activeProfileKey(c))
                && "local".equals(MiruProfileStore.globals(c).getString("active_profile_mode",""));
    }
    static boolean permitted(Context c) {
        if (Build.VERSION.SDK_INT>=33 && c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED) return false;
        NotificationManager nm=c.getSystemService(NotificationManager.class);
        if (!nm.areNotificationsEnabled()) return false;
        NotificationChannel channel=nm.getNotificationChannel("sora_reminders");
        if (channel!=null && channel.getImportance()==NotificationManager.IMPORTANCE_NONE) return false;
        return Build.VERSION.SDK_INT<31 || c.getSystemService(AlarmManager.class).canScheduleExactAlarms();
    }
    static synchronized void enable(Context c,String profile) {
        // Validate the full current local connection before recording opt-in.
        LocalPhoneActionClient client=LocalPhoneActionClient.current(c,profile);client.close();
        if (!permitted(c)) throw new IllegalStateException("Allow notifications and Alarms & reminders first");
        if (!prefs(c).edit().clear().putString("profile",profile).putBoolean("enabled",true).commit())
            throw new IllegalStateException("Unable to save reminder preference");
    }
    static synchronized void pause(Context c) {
        c.getSystemService(AlarmManager.class).cancel(pending(c));
        prefs(c).edit().clear().commit();
    }
    private static PendingIntent pending(Context c) {
        return PendingIntent.getBroadcast(c,4901,new Intent(c,PhoneReminderWakeReceiver.class).setAction("com.miru.companion.REMINDER_WAKE"),
                PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
    }
    static synchronized void schedule(Context c,String profile,Long logicalTime) {
        if (!enabled(c) || !profile.equals(MiruProfileStore.activeProfileKey(c))) return;
        if (!permitted(c)) { c.getSystemService(AlarmManager.class).cancel(pending(c)); return; }
        if (logicalTime==null) {
            c.getSystemService(AlarmManager.class).cancel(pending(c));
            prefs(c).edit().remove("due").remove("armed").commit();return;
        }
        SharedPreferences p=prefs(c);
        if (p.getBoolean("armed",false) && p.getLong("due",0)==logicalTime) return;
        // Due/failed work is retried no faster than once a minute in idle.
        long now=System.currentTimeMillis();
        long wake=logicalTime>now?Math.max(now+1000,logicalTime):now+60000;
        if (!p.edit().putLong("due",logicalTime).putBoolean("armed",false).commit()) return;
        try { c.getSystemService(AlarmManager.class).setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,wake,pending(c)); }
        catch(SecurityException denied){return;}
        p.edit().putBoolean("armed",true).commit();
    }
    static synchronized void restore(Context c) {
        if (!enabled(c)) return;
        long due=prefs(c).getLong("due",0);
        prefs(c).edit().putBoolean("armed",false).commit();
        if (due>0) schedule(c,MiruProfileStore.activeProfileKey(c),due);
    }
    static void start(Context c) {
        if (!enabled(c) || !permitted(c)) return;
        Intent intent=new Intent(c,MiruConnectionService.class).setAction("LOCAL_REMINDERS")
                .putExtra("profile",MiruProfileStore.activeProfileKey(c));
        if(Build.VERSION.SDK_INT>=26)c.startForegroundService(intent);else c.startService(intent);
    }
}
