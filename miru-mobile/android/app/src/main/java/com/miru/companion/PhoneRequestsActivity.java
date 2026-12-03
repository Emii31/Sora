package com.miru.companion;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;

/** Functional entry to the existing exact native review, never an automatic handoff. */
public final class PhoneRequestsActivity extends Activity {
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private LocalPhoneActionClient client;
    private LinearLayout rows;
    private TextView status;
    private boolean closed,backendReady;
    private long generation;
    private final SharedPreferences.OnSharedPreferenceChangeListener accountListener=(p,k)->runOnUiThread(()->{
        if(client!=null && !client.active()){rows.removeAllViews();finish();}
    });
    private void button(LinearLayout parent,String text,Runnable action){
        Button b=new Button(this);b.setText(text);b.setOnClickListener(v->action.run());parent.addView(b);
    }
    private boolean active(){return !closed && !isFinishing() && client!=null && client.active();}
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(24,24,24,24);
        status=new TextView(this);status.setText("Loading phone requests…");root.addView(status);
        button(root,"Add a selected contact",()->{
            if(active())startActivity(new Intent(this,SoraContactSelectionActivity.class).putExtra("profile",client.profile));
        });
        button(root,"Refresh",this::refresh);
        ScrollView scroll=new ScrollView(this);rows=new LinearLayout(this);rows.setOrientation(LinearLayout.VERTICAL);scroll.addView(rows);
        root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));button(root,"Close",this::finish);setContentView(root);
        try{client=LocalPhoneActionClient.current(this,MiruProfileStore.activeProfileKey(this));}
        catch(RuntimeException ignored){status.setText("Open your local Sora account first.");return;}
        MiruProfileStore.globals(this).registerOnSharedPreferenceChangeListener(accountListener);
        MiruPythonRuntime.start(this,new MiruPythonRuntime.StartCallback(){
            public void onReady(String ignored){runOnUiThread(()->{if(active()){backendReady=true;refresh();}});}
            public void onError(String ignored){runOnUiThread(()->{if(active())status.setText("Local service unavailable. Close and reopen to retry.");});}
        });
    }
    @Override public void onResume(){super.onResume();if(backendReady)refresh();}
    private void refresh(){
        if(!active() || !backendReady)return;
        long request=++generation;status.setText("Loading phone requests…");rows.removeAllViews();
        try{worker.execute(()->{
            try{List<PhoneActionPolicy.Preview> pending=client.pending();
                runOnUiThread(()->{
                    if(!active() || request!=generation)return;
                    status.setText("Prepare requests by voice, then review here. Nothing is automatically called or sent.");
                    if(pending.isEmpty()){
                        TextView empty=new TextView(this);empty.setText("No pending phone requests. Add one selected contact, then say: Prepare a call to my saved contact NAME.");rows.addView(empty);
                    }
                    for(PhoneActionPolicy.Preview value:pending){
                        String label=value.recipientLabel.isEmpty()?"Number ending "+value.number.substring(value.number.length()-4):value.recipientLabel;
                        button(rows,("call".equals(value.kind)?"Review call: ":"Review message: ")+label,()->{
                            if(active())startActivity(new Intent(this,SoraPhoneActionActivity.class)
                                    .putExtra("profile",client.profile).putExtra("request_id",value.id));
                        });
                    }
                });
            }catch(Exception ignored){runOnUiThread(()->{if(active() && request==generation)status.setText("Requests could not be loaded. Refresh to retry; no call or message was sent.");});}
        });}catch(RejectedExecutionException ignored){}
    }
    @Override public void onDestroy(){closed=true;generation++;MiruProfileStore.globals(this).unregisterOnSharedPreferenceChangeListener(accountListener);if(client!=null)client.close();worker.shutdownNow();super.onDestroy();}
}
