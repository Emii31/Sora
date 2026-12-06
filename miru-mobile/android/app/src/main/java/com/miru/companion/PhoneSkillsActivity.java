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
    private SkillInvocationStore runs;
    private LinearLayout content;
    private TextView status;
    private boolean closed,foreground,backendReady,busy;
    private String lastFailure="";
    private long generation;
    private AlertDialog confirmation,previewDialog,inputDialog,templateDialog;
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
        work(operation,render,null);
    }
    private <T> void work(Callable<T> operation,Consumer<T> render,Consumer<Exception> failed){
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
                    :"Could not confirm the result. Keep any saved run and review before retrying.");
                if(failed!=null)failed.accept(error);
            });}
        });}catch(RejectedExecutionException ignored){busy=false;}
    }
    @Override public void onCreate(Bundle saved){
        super.onCreate(saved);getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(24,24,24,24);
        status=new TextView(this);status.setText("Opening local skills…");root.addView(status);
        ScrollView scroll=new ScrollView(this);content=new LinearLayout(this);content.setOrientation(LinearLayout.VERTICAL);scroll.addView(content);
        root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);
        try{client=LocalPhoneActionClient.current(this,MiruProfileStore.activeProfileKey(this));runs=new SkillInvocationStore(this,client);}
        catch(Exception invalid){status.setText("Local skill storage/session unavailable. Close and reopen.");return;}
        MiruProfileStore.globals(this).registerOnSharedPreferenceChangeListener(accountListener);
        MiruPythonRuntime.start(this,new MiruPythonRuntime.StartCallback(){
            public void onReady(String ignored){runOnUiThread(()->{if(active()){backendReady=true;if(foreground)page(0);}});}
            public void onError(String ignored){runOnUiThread(()->{if(active())status.setText("Local service unavailable. Close and reopen to retry.");});}
        });
    }
    @Override public void onResume(){super.onResume();foreground=true;if(backendReady && !busy)page(0);}
    @Override public void onPause(){foreground=false;if(confirmation!=null)confirmation.dismiss();if(previewDialog!=null)previewDialog.dismiss();if(inputDialog!=null)inputDialog.dismiss();if(templateDialog!=null)templateDialog.dismiss();super.onPause();}
    @Override public void onStop(){super.onStop();finish();}
    private void page(int offset){work(()->{
        JSONObject result=client.skills(offset);JSONArray rows=result.getJSONArray("proposals");
        if(rows.length()>50)throw new IllegalArgumentException("Too many skills");
        for(int i=0;i<rows.length();i++)LocalPhoneActionClient.skillReview(rows.getJSONObject(i));
        if(!result.isNull("next_offset")){
            Object next=result.get("next_offset");if(!(next instanceof Integer || next instanceof Long) || ((Number)next).longValue()<=offset || ((Number)next).longValue()>Integer.MAX_VALUE)
                throw new IllegalArgumentException("Invalid skill page");
        }
        return new Object[]{result,runs.load()};
    },loaded->{
        JSONObject result=(JSONObject)loaded[0];SkillInvocationStore.Record saved=(SkillInvocationStore.Record)loaded[1];
        clear();label("Supported skills: checklist text and personal checklist notes. Approval does not run a skill or install code.");
        button("New checklist skill",this::newTemplate);
        if(saved!=null)button("Review saved run",()->savedRun(saved));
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
    private void newTemplate(){
        if(!active() || !foreground || busy)return;
        String id="skill-"+java.util.UUID.randomUUID();
        LinearLayout form=new LinearLayout(this);form.setOrientation(LinearLayout.VERTICAL);form.setPadding(24,0,24,0);
        EditText name=new EditText(this);name.setHint("Skill name, for example Packing list");form.addView(name);
        EditText heading=new EditText(this);heading.setHint("Checklist heading (optional)");form.addView(heading);
        CheckBox note=new CheckBox(this);note.setText("Save a personal note when explicitly run");form.addView(note);
        EditText title=new EditText(this);title.setHint("Note title (required for note skills)");title.setEnabled(false);form.addView(title);
        note.setOnCheckedChangeListener((b,checked)->title.setEnabled(checked));
        templateDialog=new AlertDialog.Builder(this).setTitle("New supported skill").setView(form)
            .setMessage("Creates a pending proposal. Review and approval are separate; nothing runs now.")
            .setNegativeButton("Cancel",null).setPositiveButton("Create proposal",null).create();
        templateDialog.setOnShowListener(d->{Button create=templateDialog.getButton(AlertDialog.BUTTON_POSITIVE);create.setFilterTouchesWhenObscured(true);
            create.setOnClickListener(v->{if(!active() || !foreground || busy)return;
                try{SkillTemplate draft=new SkillTemplate(id,name.getText().toString(),heading.getText().toString(),title.getText().toString(),note.isChecked());
                    work(()->client.submitSkill(draft),saved->{templateDialog.dismiss();detail(saved);},error->name.setError("Creation may have completed. Refresh skills before retrying; this form keeps the same proposal identity."));
                }catch(IllegalArgumentException invalid){name.setError("Use a name up to 80 characters, a heading up to 80, and a note title up to 120 when enabled.");}
            });});templateDialog.show();
    }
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
        if("approved".equals(value.status))button("Run with my input",()->input(value));
        button("Disable skill",()->confirm("Disable this skill?","Future runs will be blocked. Existing notes are kept.",()->
            work(()->client.setSkillControl(value,control.optLong("revision",-1),false),ignored->detail(value))));
        button("Reload this version",()->detail(value));button("Back to skills",()->page(0));
    });}
    private void input(SkillReview review){work(runs::load,saved->{
        if(saved!=null){savedRun(saved);return;}
        EditText draft=new EditText(this);draft.setMinLines(3);draft.setHint("One checklist item per line");
        draft.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        inputDialog=new AlertDialog.Builder(this).setTitle("Input for "+review.name).setView(draft)
            .setMessage("Nothing runs until you preview and confirm. Closing now discards this unsaved input.")
            .setNegativeButton("Cancel",null).setPositiveButton("Preview exact input",null).create();
        inputDialog.setOnShowListener(d->{Button preview=inputDialog.getButton(AlertDialog.BUTTON_POSITIVE);preview.setFilterTouchesWhenObscured(true);
            preview.setOnClickListener(v->{if(!active() || !foreground || busy)return;
                try{SkillInvocation value=new SkillInvocation(review,draft.getText().toString(),java.util.UUID.randomUUID().toString());
                    work(()->client.previewSkillInput(value),result->confirmRun(value,result),error->draft.setError("Preview unavailable. Nothing was run; review the skill and your input."));
                }catch(IllegalArgumentException invalid){draft.setError("Enter valid checklist text, up to 4096 characters.");}
            });});inputDialog.show();
    });}
    private void confirmRun(SkillInvocation value,JSONObject preview){
        String markdown=preview.optString("markdown"),digest=preview.optString("input_sha256");
        confirm("Run "+value.review.name+" v"+value.review.version+"?",value.review.effect()+"\n\nExact input:\n"+value.input+"\n\nFormatted result:\n"+markdown,()->{
            if(inputDialog!=null)inputDialog.dismiss();
            work(()->{runs.prepare(value);JSONObject receipt=client.runSkill(value,markdown,digest);runs.complete(value,receipt);return runs.load();},this::savedRun,
                error->work(runs::load,saved->{if(saved!=null)savedRun(saved);else status.setText("No saved run could be loaded. Check your notes before starting again.");}));
        });
    }
    private void savedRun(SkillInvocationStore.Record saved){
        if(saved==null || !active() || !foreground)return;
        SkillInvocation value=saved.invocation;clear();label("Saved run: "+value.review.name+" · v"+value.review.version+"\n\nExact input:\n"+value.input);
        if(saved.receipt==null){
            label("Result unconfirmed. A retry uses the same request and will not overwrite an edited note or recreate a deleted note.");
            button("Preview and retry saved run",()->work(()->client.previewSkillInput(value),preview->confirmRun(value,preview)));
        }else{
            JSONObject receipt=saved.receipt;
            label("text".equals(receipt.optString("kind"))?"Formatted checklist — no note saved:\n"+receipt.optString("markdown")
                :"note_deleted".equals(receipt.optString("outcome"))?"The original note had been deleted. This retry created no replacement."
                :"created".equals(receipt.optString("outcome"))?"This run originally saved a checklist note. Review your notes for its current content."
                :"The original note was returned without duplicate creation or overwriting your edits.");
        }
        button(saved.receipt==null?"Forget this retry":"Start another run",()->confirm("Forget the saved retry link?",
            "This does not cancel or undo work that may already be saved. Review your notes before starting another run.",()->
                work(()->{runs.discard(value.requestId);return true;},ignored->page(0))));
        button("Back to skills",()->page(0));
    }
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
        if(inputDialog!=null)inputDialog.dismiss();
        if(templateDialog!=null)templateDialog.dismiss();
        MiruProfileStore.globals(this).unregisterOnSharedPreferenceChangeListener(accountListener);
        if(client!=null)client.close();worker.shutdownNow();super.onDestroy();
    }
}
