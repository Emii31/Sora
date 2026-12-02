package com.miru.companion;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.Application;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.WindowManager;
import android.widget.*;
import org.json.JSONObject;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.RejectedExecutionException;

/** Phone-local core-memory review/edit; no background save or peer dependency. */
public final class CoreMemoryEditor implements AutoCloseable {
    private final Activity activity;
    private final ExecutorService executor;
    private final Handler handler=new Handler(Looper.getMainLooper());
    private LocalPhoneActionClient client;
    private volatile boolean closed;
    private boolean busy;
    private AlertDialog viewDialog,editDialog,confirmDialog;
    private TextView overview,status,counter;
    private EditText draftInput;
    private Button editHuman,editPersona,reload;
    private CoreMemoryEdit human,persona,editing;
    private final Runnable guard=new Runnable(){public void run(){
        if(!valid()){close();return;}handler.postDelayed(this,500);
    }};
    private final Application.ActivityLifecycleCallbacks lifecycle=new Application.ActivityLifecycleCallbacks(){
        public void onActivityCreated(Activity a,Bundle b){}
        public void onActivityStarted(Activity a){}
        public void onActivityResumed(Activity a){}
        public void onActivityPaused(Activity a){}
        public void onActivityStopped(Activity a){if(a==activity)close();}
        public void onActivitySaveInstanceState(Activity a,Bundle b){}
        public void onActivityDestroyed(Activity a){if(a==activity)close();}
    };
    private CoreMemoryEditor(Activity activity,ExecutorService executor){this.activity=activity;this.executor=executor;}
    public static CoreMemoryEditor show(Activity activity,ExecutorService executor){
        if(Looper.myLooper()!=Looper.getMainLooper())throw new IllegalStateException("Open memory on the UI thread");
        CoreMemoryEditor editor=new CoreMemoryEditor(activity,executor);editor.open();return editor;
    }
    private boolean valid(){return !closed && !activity.isDestroyed() && !activity.isFinishing() && client!=null && client.active();}
    private AlertDialog showDialog(AlertDialog dialog){
        if(dialog.getWindow()!=null)dialog.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        dialog.show();if(dialog.getWindow()!=null)dialog.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);return dialog;
    }
    private LinearLayout layout(){LinearLayout value=new LinearLayout(activity);value.setOrientation(LinearLayout.VERTICAL);value.setPadding(24,16,24,16);return value;}
    private void open(){
        LinearLayout layout=layout();overview=new TextView(activity);overview.setTextIsSelectable(true);overview.setText("Loading saved memory...");layout.addView(overview);
        editHuman=new Button(activity);editHuman.setText("Edit about you");editHuman.setEnabled(false);layout.addView(editHuman);
        editPersona=new Button(activity);editPersona.setText("Edit our relationship");editPersona.setEnabled(false);layout.addView(editPersona);
        editHuman.setOnClickListener(v->edit(human));editPersona.setOnClickListener(v->edit(persona));
        ScrollView scroll=new ScrollView(activity);scroll.addView(layout);
        viewDialog=showDialog(new AlertDialog.Builder(activity).setTitle("Memory").setView(scroll).setPositiveButton("Close",null).create());
        viewDialog.setOnDismissListener(d->close());
        try{
            client=LocalPhoneActionClient.current(activity,MiruProfileStore.activeProfileKey(activity));
            activity.getApplication().registerActivityLifecycleCallbacks(lifecycle);handler.post(guard);load();
        }catch(Exception error){overview.setText("Open the phone-local account before reviewing memory.");}
    }
    private static CoreMemoryEdit block(JSONObject value,String key)throws Exception {
        JSONObject row=value.getJSONObject("blocks").getJSONObject(key);
        Object revision=row.get("revision"),limit=row.get("limit"),content=row.get("content");
        if(!(revision instanceof Integer || revision instanceof Long) || !(limit instanceof Integer)
                || !(content instanceof String) || !Boolean.TRUE.equals(value.get("ok")))throw new IllegalArgumentException();
        return new CoreMemoryEdit(key,(String)content,((Number)revision).longValue(),(Integer)limit);
    }
    private void submit(Runnable operation){
        if(!valid()){close();return;}
        try{executor.execute(operation);}catch(RejectedExecutionException error){close();}
    }
    private void load(){
        busy=true;editHuman.setEnabled(false);editPersona.setEnabled(false);
        submit(()->{
            try{
                JSONObject snapshot=client.coreMemorySnapshot();CoreMemoryEdit h=block(snapshot,"human"),p=block(snapshot,"persona");
                activity.runOnUiThread(()->{
                    if(!valid()){close();return;}busy=false;human=h;persona=p;
                    overview.setText(h.title()+"\n"+(h.content.isEmpty()?"No saved notes yet.":h.content)+"\n\n"+p.title()+"\n"+(p.content.isEmpty()?"No saved notes yet.":p.content));
                    editHuman.setEnabled(true);editPersona.setEnabled(true);
                });
            }catch(Exception error){activity.runOnUiThread(()->{if(!valid()){close();return;}busy=false;overview.setText("Saved memory could not be loaded. Close and try again.");});}
        });
    }
    private void edit(CoreMemoryEdit value){
        if(!valid() || busy || value==null)return;editing=value;
        LinearLayout layout=layout();status=new TextView(activity);status.setText("Save changes only when you are ready. Closing or leaving this screen discards unsaved edits.");layout.addView(status);
        draftInput=new EditText(activity);draftInput.setMinLines(4);draftInput.setSingleLine(false);draftInput.setSaveEnabled(false);draftInput.setText(value.content);layout.addView(draftInput);
        counter=new TextView(activity);layout.addView(counter);
        reload=new Button(activity);reload.setText("Reload latest for review");reload.setOnClickListener(v->reviewLatest());layout.addView(reload);
        draftInput.addTextChangedListener(new TextWatcher(){public void beforeTextChanged(CharSequence s,int start,int count,int after){}
            public void onTextChanged(CharSequence s,int start,int before,int count){count();}public void afterTextChanged(Editable e){}});
        count();ScrollView scroll=new ScrollView(activity);scroll.addView(layout);
        editDialog=showDialog(new AlertDialog.Builder(activity).setTitle(value.title()).setView(scroll)
            .setPositiveButton("Save",null).setNeutralButton("Clear this block",null).setNegativeButton("Cancel",null).create());
        editDialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{
            if(!valid()){close();return;}if(busy)return;
            try{String draft=editing.validate(draftInput.getText().toString());if(draft.isEmpty())confirmClear();else save(draft);}
            catch(IllegalArgumentException error){status.setText(error.getMessage());}
        });
        editDialog.getButton(AlertDialog.BUTTON_NEUTRAL).setOnClickListener(v->confirmClear());
    }
    private void count(){if(counter!=null && editing!=null){String text=draftInput.getText().toString();counter.setText(text.codePointCount(0,text.length())+" / "+editing.limit+" characters");}}
    private void buttons(boolean enabled){
        draftInput.setEnabled(enabled);reload.setEnabled(enabled);
        for(int id:new int[]{AlertDialog.BUTTON_POSITIVE,AlertDialog.BUTTON_NEGATIVE,AlertDialog.BUTTON_NEUTRAL})editDialog.getButton(id).setEnabled(enabled);
    }
    private void confirmClear(){
        if(!valid()){close();return;}if(busy)return;
        confirmDialog=showDialog(new AlertDialog.Builder(activity).setTitle("Clear "+editing.title()+"?")
            .setMessage("This clears only this core memory block. Saved chat and other memories remain, and future conversations may add information again.")
            .setPositiveButton("Clear block",(d,w)->save("")).setNegativeButton("Cancel",null).create());
    }
    private void save(String draft){
        if(!valid()){close();return;}if(busy)return;
        CoreMemoryEdit baseline=editing;baseline.validate(draft);busy=true;buttons(false);status.setText("Saving...");
        submit(()->{
            try{
                client.saveCoreMemory(baseline,draft);
                activity.runOnUiThread(()->{if(!valid()){close();return;}busy=false;editDialog.dismiss();load();});
            }catch(Exception error){
                final boolean conflict=error instanceof LocalPhoneActionClient.Rejected && ((LocalPhoneActionClient.Rejected)error).status==409;
                activity.runOnUiThread(()->{
                    if(!valid()){close();return;}busy=false;buttons(true);
                    status.setText(conflict?"Saved memory changed. Your draft is kept. Reload the latest version for review before saving again."
                        :"Save could not be confirmed. Your draft is kept. Reload the latest version to check saved state before retrying.");
                });
            }
        });
    }
    private void reviewLatest(){
        if(!valid()){close();return;}if(busy)return;
        String key=editing.block;busy=true;buttons(false);status.setText("Loading latest memory. Your draft is kept...");
        submit(()->{
            try{
                CoreMemoryEdit latest=block(client.coreMemorySnapshot(),key);
                activity.runOnUiThread(()->{
                    if(!valid()){close();return;}busy=false;buttons(true);
                    confirmDialog=showDialog(new AlertDialog.Builder(activity).setTitle("Review latest saved memory")
                        .setMessage("Currently saved:\n\n"+(latest.content.isEmpty()?"(Empty)":latest.content)+"\n\nYour draft is unchanged. Choose Keep my draft only after reviewing this saved version.")
                        .setPositiveButton("Keep my draft",(d,w)->{if(!valid()){close();return;}editing=latest;count();status.setText("Latest version reviewed. Your draft is unchanged; review and save when ready.");})
                        .setNegativeButton("Cancel",null).create());
                });
            }catch(Exception error){activity.runOnUiThread(()->{if(!valid()){close();return;}busy=false;buttons(true);status.setText("Latest memory could not be loaded. Your draft is kept.");});}
        });
    }
    @Override public void close(){
        if(closed)return;closed=true;handler.removeCallbacks(guard);
        if(client!=null)client.close();activity.getApplication().unregisterActivityLifecycleCallbacks(lifecycle);
        for(AlertDialog dialog:new AlertDialog[]{confirmDialog,editDialog,viewDialog})if(dialog!=null)dialog.dismiss();
    }
}
