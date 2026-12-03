package com.miru.companion;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** Reboot runs only after unlock (credential-encrypted preferences). */
public final class PhoneReminderWakeReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context c,Intent intent) {
        if(intent==null || !PhoneReminderAlarms.enabled(c))return;
        String action=intent.getAction();
        if("com.miru.companion.REMINDER_WAKE".equals(action)) {
            if(!PhoneReminderAlarms.prefs(c).getBoolean("armed",false))return;
            PhoneReminderAlarms.prefs(c).edit().putBoolean("armed",false).commit();
            try { PhoneReminderAlarms.start(c); } catch(RuntimeException ignored) { /* pending stays durable */ }
        } else if(Intent.ACTION_BOOT_COMPLETED.equals(action) || Intent.ACTION_TIME_CHANGED.equals(action)
                || AlarmPermission.ACTION.equals(action)) {
            PhoneReminderAlarms.restore(c);
        }
    }
    private static final class AlarmPermission {
        static final String ACTION="android.app.action.SCHEDULE_EXACT_ALARM_PERMISSION_STATE_CHANGED";
    }
}
