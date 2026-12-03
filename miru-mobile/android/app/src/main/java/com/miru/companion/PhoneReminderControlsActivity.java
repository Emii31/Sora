package com.miru.companion;

import android.Manifest;
import android.app.Activity;
import android.app.AlarmManager;
import android.app.AlertDialog;
import android.os.Build;
import android.os.Bundle;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.provider.Settings;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import org.json.JSONArray;
import org.json.JSONObject;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** Functional owner controls; final companion app design is deferred. */
public final class PhoneReminderControlsActivity extends Activity {
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private LocalPhoneActionClient client;
    private String profile;
    private TextView status;
    private LinearLayout rows;
    private int offset;
    private long generation;
    private boolean closed;
    private final android.content.SharedPreferences.OnSharedPreferenceChangeListener accountListener=(p,k)->runOnUiThread(()->{
        if(client!=null && !client.active()){rows.removeAllViews();status.setText("Account changed");finish();}
    });
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(24,24,24,24);
        status=new TextView(this);root.addView(status);
        button(root,"Enable background reminders",this::enable);
        button(root,"Pause background reminders",()->{
            if(!valid())return;
            PhoneReminderAlarms.pause(this);
            // Stop only the dedicated local mode; leave legacy remote connections alone.
            MiruConnectionService.pauseLocalReminders();refresh();
        });
        button(root,"Notification settings",()->startActivity(new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                .putExtra(Settings.EXTRA_APP_PACKAGE,getPackageName())));
        button(root,"Refresh",()->{offset=0;refresh();});
        ScrollView scroll=new ScrollView(this);rows=new LinearLayout(this);rows.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(rows);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        button(root,"Close",this::finish);setContentView(root);
        profile=MiruProfileStore.activeProfileKey(this);
        try{client=LocalPhoneActionClient.current(this,profile);}catch(RuntimeException ignored){finish();return;}
        MiruProfileStore.globals(this).registerOnSharedPreferenceChangeListener(accountListener);
        refresh();
    }
    private void button(LinearLayout parent,String label,Runnable action){
        Button b=new Button(this);b.setText(label);b.setOnClickListener(v->action.run());parent.addView(b);
    }
    private boolean valid(){
        if(closed || isFinishing() || client==null || !client.active()){if(!closed)finish();return false;}return true;
    }
    private void enable(){
        if(!valid())return;
        if(Build.VERSION.SDK_INT>=33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED){
            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},4901);return;
        }
        if(Build.VERSION.SDK_INT>=31 && !getSystemService(AlarmManager.class).canScheduleExactAlarms()){
            status.setText("Allow Alarms & reminders, return here, then tap Enable again.");
            startActivity(new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM,Uri.parse("package:"+getPackageName())));return;
        }
        try{PhoneReminderAlarms.enable(this,profile);PhoneReminderAlarms.start(this);refresh();}
        catch(RuntimeException ignored){status.setText("Not enabled. Allow notifications and Alarms & reminders, then retry.");}
    }
    @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] results){
        super.onRequestPermissionsResult(request,permissions,results);
        if(request==4901)status.setText("Permission updated. Tap Enable again when ready. Saved reminders are retained.");
    }
    private void refresh(){
        if(!valid())return;
        long request=++generation;
        status.setText((PhoneReminderAlarms.enabled(this)?"Background reminders enabled":"Background reminders paused")
                +(PhoneReminderAlarms.permitted(this)?"":" · permissions needed")+"\nLoading saved reminders…");
        worker.execute(()->{
            try{JSONObject result=client.reminders(offset);
                runOnUiThread(()->{
                    if(!valid() || request!=generation)return;
                    try{
                        rows.removeAllViews();JSONArray values=result.getJSONArray("reminders");
                        status.setText((PhoneReminderAlarms.enabled(this)?"Background reminders enabled":"Background reminders paused")
                                +"\nNotifications require permission. Android force-stop pauses delivery until Sora is reopened.");
                        if(values.length()==0){TextView empty=new TextView(this);empty.setText("No saved reminders");rows.addView(empty);}
                        for(int i=0;i<values.length();i++){
                            JSONObject row=values.getJSONObject(i);String title=row.getString("title"),state=row.getString("state");
                            TextView text=new TextView(this);text.setText(title+"\n"+row.getString("local_time")+" · "+row.getString("timezone")+" · "+state);rows.addView(text);
                            if("scheduled".equals(state)||"leased".equals(state)){
                                String id=row.getString("id");long revision=row.getLong("revision");
                                button(rows,"Cancel: "+title,()->{
                                    if(!valid())return;
                                    new AlertDialog.Builder(this).setTitle("Cancel reminder?").setMessage(title)
                                            .setNegativeButton("Keep",null).setPositiveButton("Cancel reminder",(d,w)->cancel(id,revision)).show();
                                });
                            }
                        }
                        if(!result.isNull("next_offset")){
                            int next=result.getInt("next_offset");button(rows,"Next page",()->{offset=next;refresh();});
                        }
                        if(offset>0)button(rows,"First page",()->{offset=0;refresh();});
                    }catch(Exception ignored){status.setText("Unable to display reminders. Refresh to retry.");}
                });
            }catch(Exception ignored){runOnUiThread(()->{if(valid() && request==generation)status.setText("Unable to load reminders. Saved data is unchanged.");});}
        });
    }
    private void cancel(String id,long revision){
        if(!valid())return;long request=++generation;status.setText("Cancelling reminder…");
        worker.execute(()->{
            try{client.cancelReminder(id,revision);runOnUiThread(()->{if(valid() && request==generation)refresh();});}
            catch(Exception ignored){runOnUiThread(()->{if(valid() && request==generation)status.setText("Not cancelled. It may have changed or finished; refresh before retrying.");});}
        });
    }
    @Override protected void onDestroy(){closed=true;generation++;MiruProfileStore.globals(this).unregisterOnSharedPreferenceChangeListener(accountListener);if(client!=null)client.close();worker.shutdownNow();super.onDestroy();}
}
