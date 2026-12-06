package com.miru.companion;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.view.WindowManager;
import android.widget.*;
import java.util.ArrayList;
import java.util.concurrent.*;
import java.util.function.Consumer;
import org.json.*;

/** Functional local-owner review. No skill execution, download or model inference. */
public final class PhoneSkillsActivity extends Activity {
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private final ArrayList<Button> buttons=new ArrayList<>();
    private LocalPhoneActionClient client;
    private LinearLayout content;
    private TextView status;
    private boolean closed,foreground,backendReady,busy;
    private String lastFailure="";
    private long generation;
    private AlertDialog confirmation,previewDialog;
    private final SharedPreferences.OnSharedPreferenceChangeListener accountListener=(p,k)->runOnUiThread(()->{
        if(client!=null && !client.active()){content.removeAllViews();finish();}
    });
    private boolean active(){return !closed && !isFinishing() && client!=null && client.active();}
    private void label(String text){TextView v=new TextView(this);v.setText(text);v.setTextIsSelectable(true);content.addView(v);}
    private Button button(String text,Runnable action){
        Button b=new Button(this);b.setText(text);b.setFilterTouchesWhenObscured(true);
        b.setEnabled(!busy);b.setOnClickListener(v->{if(active() && foreground && !busy)action.run();});
        content.addView(b);buttons.add(b);return b;
    }
    private void clear(){content.removeAllViews();buttons.clear();}
    private <T> void work(Callable<T> operation,Consumer<T> render){
        if(!active() || !foreground || busy || !backendReady)return;
        busy=true;long current=++generation;for(Button b:buttons)b.setEnabled(false);status.setText("Loading…");
        try{worker.execute(()->{
            try{T value=operation.call();runOnUiThread(()->{
                if(closed)return;if(!active()){clear();finish();return;}
                if(!foreground || current!=generation)return;
                busy=false;for(Button b:buttons)b.setEnabled(true);status.setText("Skills — nothing runs automatically.");render.accept(value);
            });}catch(Exception error){runOnUiThread(()->{
                lastFailure=error.getClass().getSimpleName();
                if(closed)return;if(!active()){clear();finish();return;}
                if(!foreground || current!=generation)return;
                busy=false;for(Button b:buttons)b.setEnabled(true);
                status.setText(error instanceof LocalPhoneActionClient.Rejected && ((LocalPhoneActionClient.Rejected)error).status==409
                    ?"The skill or control changed. Reload and review again."
                    :"Could not confirm the result. Reload before retrying. No skill execution was requested.");
            });}
        });}catch(RejectedExecutionException ignored){busy=false;}
    }
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(24,24,24,24);
        status=new TextView(this);status.setText("Opening local skills…");root.addView(status);
        ScrollView scroll=new ScrollView(this);content=new LinearLayout(this);content.setOrientation(LinearLayout.VERTICAL);scroll.addView(content);
        root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);
        try{client=LocalPhoneActionClient.current(this,MiruProfileStore.activeProfileKey(this));}
        catch(RuntimeException invalid){status.setText("Open your local Sora account first.");return;}
        MiruProfileStore.globals(this).registerOnSharedPreferenceChangeListener(accountListener);
        MiruPythonRuntime.start(this,new MiruPythonRuntime.StartCallback(){
            public void onReady(String ignored){runOnUiThread(()->{if(active()){backendReady=true;if(foreground)page(0);}});}
            public void onError(String ignored){runOnUiThread(()->{if(active())status.setText("Local service unavailable. Close and reopen to retry.");});}
        });
    }
    @Override public void onResume(){super.onResume();foreground=true;if(backendReady && !busy)page(0);}
    @Override public void onPause(){foreground=false;if(confirmation!=null)confirmation.dismiss();if(previewDialog!=null)previewDialog.dismiss();super.onPause();}
    @Override public void onStop(){super.onStop();finish();}
    private void page(int offset){work(()->{
        JSONObject result=client.skills(offset);JSONArray rows=result.getJSONArray("proposals");
        if(rows.length()>50)throw new IllegalArgumentException("Too many skills");
        for(int i=0;i<rows.length();i++)LocalPhoneActionClient.skillReview(rows.getJSONObject(i));
        if(!result.isNull("next_offset")){
            Object next=result.get("next_offset");if(!(next instanceof Integer || next instanceof Long) || ((Number)next).longValue()<=offset || ((Number)next).longValue()>Integer.MAX_VALUE)
                throw new IllegalArgumentException("Invalid skill page");
        }
        return result;
    },result->{
        clear();label("Supported skills: checklist text and personal checklist notes. Approval does not run a skill or install code.");
        try{JSONArray rows=result.getJSONArray("proposals");
            if(rows.length()==0)label("No skill proposals yet. Skills must be drafted before they can be reviewed here.");
            for(int i=0;i<rows.length();i++){
                SkillReview value=LocalPhoneActionClient.skillReview(rows.getJSONObject(i));
                button(value.name+" · v"+value.version+" · "+value.status,()->detail(value));
            }
            if(!result.isNull("next_offset")){int next=result.getInt("next_offset");button("Next page",()->page(next));}
        }catch(Exception invalid){status.setText("Invalid skill list. Close and reopen.");}
        if(offset>0)button("First page",()->page(0));button("Refresh",()->page(offset));button("Close",this::finish);
    });}
    private void detail(SkillReview reviewed){work(()->{
        SkillReview current=client.skill(reviewed);JSONObject control=client.skillControl(current);
        return new Object[]{current,control};
    },result->{
        SkillReview value=(SkillReview)result[0];JSONObject control=(JSONObject)result[1];clear();
        label(value.name+" · version "+value.version+"\n"+value.description+"\n\n"+value.effect()
            +"\nHeading: "+value.heading+(value.title.isEmpty()?"":"\nNote title: "+value.title)
            +"\nStatus: "+value.status+"\nDigest: "+value.digest);
        label("Execution control: "+control.optString("mode")+(control.has("version")?" · version "+control.optLong("version"):""));
        button("Preview sample (no changes)",()->work(()->client.previewSkill(value),preview->{
            previewDialog=new AlertDialog.Builder(this).setTitle("Sample preview — nothing saved")
                .setMessage(preview.optString("markdown")+"\n\n"+value.effect()).setPositiveButton("Close",null).show();
        }));
        if("pending".equals(value.status))button("Approve this version",()->confirm("Approve this exact version?",value.effect()+"\nNothing runs now.",()->
            work(()->client.approveSkill(value),this::detail)));
        else button("Select this approved version",()->confirm("Select version "+value.version+"?","Other versions cannot run while this selection is active. Nothing runs now.",()->
            work(()->client.setSkillControl(value,control.optLong("revision",-1),true),ignored->detail(value))));
        button("Disable skill",()->confirm("Disable this skill?","Future runs will be blocked. Existing notes are kept.",()->
            work(()->client.setSkillControl(value,control.optLong("revision",-1),false),ignored->detail(value))));
        button("Reload this version",()->detail(value));button("Back to skills",()->page(0));
    });}
    private void confirm(String title,String message,Runnable action){
        if(!active() || !foreground || busy)return;
        long reviewedGeneration=generation;
        confirmation=new AlertDialog.Builder(this).setTitle(title).setMessage(message).setNegativeButton("Cancel",null)
            .setPositiveButton("Confirm",(d,w)->{if(active() && foreground && !busy && generation==reviewedGeneration)action.run();}).create();
        confirmation.setOnShowListener(d->confirmation.getButton(AlertDialog.BUTTON_POSITIVE).setFilterTouchesWhenObscured(true));confirmation.show();
    }
    @Override public void onDestroy(){
        closed=true;generation++;if(confirmation!=null)confirmation.dismiss();
        if(previewDialog!=null)previewDialog.dismiss();
        MiruProfileStore.globals(this).unregisterOnSharedPreferenceChangeListener(accountListener);
        if(client!=null)client.close();worker.shutdownNow();super.onDestroy();
    }
}
