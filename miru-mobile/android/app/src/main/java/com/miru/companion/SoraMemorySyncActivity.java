package com.miru.companion;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.os.Bundle;
import android.view.WindowManager;
import android.widget.*;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.concurrent.Callable;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.function.Consumer;

/** Functional local-owner review controls; no automatic network operation. */
public final class SoraMemorySyncActivity extends Activity {
    private static final int PICK_BUNDLE=6801;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private PhoneMemorySync sync;
    private volatile boolean closed;
    private AlertDialog statusDialog,formDialog,choiceDialog,confirmDialog,resultDialog;
    private EditText fingerprintInput;
    private TextView bundleLabel;
    private String bundle;
    private String localReplicaId="";
    private final LinkedHashMap<String,CheckBox> selected=new LinkedHashMap<>();

    private AlertDialog show(AlertDialog dialog) {
        if(dialog.getWindow()!=null)dialog.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        dialog.show();if(dialog.getWindow()!=null)dialog.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);return dialog;
    }
    private void dismissAll() {
        for(AlertDialog d:new AlertDialog[]{statusDialog,formDialog,choiceDialog,confirmDialog,resultDialog})if(d!=null)d.dismiss();
    }
    private void work(Callable<JSONObject> task,Consumer<JSONObject> done) {
        if(closed || isFinishing())return;
        dismissAll();
        statusDialog=show(new AlertDialog.Builder(this).setTitle("Memory connection")
            .setMessage("Working... You can close this screen to stop further work.")
            .setNegativeButton("Close",(d,w)->finish()).setOnCancelListener(d->finish()).create());
        worker.execute(()->{
            try{JSONObject value=task.call();runOnUiThread(()->{if(!closed&&!isFinishing()){dismissAll();done.accept(value);}});}
            catch(Exception error){runOnUiThread(()->{if(!closed&&!isFinishing())unavailable();});}
        });
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        MiruPythonRuntime.start(this,new MiruPythonRuntime.StartCallback(){
            public void onReady(String ignored){runOnUiThread(()->{
                if(closed || isFinishing())return;
                try{sync=new PhoneMemorySync(SoraMemorySyncActivity.this,getIntent().getStringExtra("profile"));refresh();}
                catch(Exception error){unavailable();}
            });}
            public void onError(String ignored){runOnUiThread(()->{if(!closed&&!isFinishing())unavailable();});}
        });
    }
    private String label(String key) {
        switch(key){case "core":return "Core memory";case "notes":return "Notes";
            case "archive":return "Archives";case "journals":return "Journals";default:throw new IllegalArgumentException();}
    }
    private String description(JSONObject value)throws Exception {
        StringBuilder out=new StringBuilder(value.getString("origin"));out.append("\n\nCA fingerprint:\n").append(value.getString("ca_sha256"));
        out.append("\n\nApproved memories:");JSONArray scopes=value.getJSONArray("datasets");
        for(int i=0;i<scopes.length();i++)out.append("\n• ").append(label(scopes.getString(i)));
        return out.toString();
    }
    private void refresh(){work(()->sync.status(),this::renderStatus);}
    private void renderStatus(JSONObject value) {
        try {
            localReplicaId=value.getString("local_replica_id");
            if("none".equals(value.getString("phase"))){enrollmentForm();return;}
            boolean pending="pending".equals(value.getString("phase"));
            statusDialog=show(new AlertDialog.Builder(this).setTitle(pending?"Finish memory connection":"Memory connection")
                .setMessage(description(value)+(pending?"\n\nResume the saved enrollment. No new invitation will be redeemed.":"\n\nSynchronization runs only when you request it. Conflicts remain for review."))
                .setPositiveButton(pending?"Resume enrollment":"Choose memories",(d,w)->{
                    if(pending)work(()->sync.resume(),ignored->refresh());else choose(value);
                }).setNeutralButton("Remove local connection",(d,w)->forget())
                .setNegativeButton("Close",(d,w)->finish()).setOnCancelListener(d->finish()).create());
        }catch(Exception error){unavailable();}
    }
    private void enrollmentForm() {
        LinearLayout layout=new LinearLayout(this);layout.setOrientation(LinearLayout.VERTICAL);layout.setPadding(24,12,24,12);
        TextView identity=new TextView(this);identity.setText("Phone ID:\n"+localReplicaId+"\nUse this ID when requesting an enrollment file from your laptop.");layout.addView(identity);
        Button copy=new Button(this);copy.setText("Copy phone ID");layout.addView(copy);
        copy.setOnClickListener(v->((android.content.ClipboardManager)getSystemService(CLIPBOARD_SERVICE))
            .setPrimaryClip(android.content.ClipData.newPlainText("Sora phone replica",localReplicaId)));
        bundleLabel=new TextView(this);bundleLabel.setText(bundle==null?"No enrollment file selected.":"Enrollment file selected. It will be checked before review.");layout.addView(bundleLabel);
        Button pick=new Button(this);pick.setText("Choose enrollment file");layout.addView(pick);
        pick.setOnClickListener(v->{
            Intent intent=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/json");
            try{startActivityForResult(intent,PICK_BUNDLE);}catch(Exception error){bundleLabel.setText("File selection is unavailable.");}
        });
        TextView help=new TextView(this);help.setText("Independently verify the CA fingerprint shown on your laptop, then enter it below. Selecting a file does not connect or sync.");layout.addView(help);
        fingerprintInput=new EditText(this);fingerprintInput.setSingleLine(true);fingerprintInput.setSaveEnabled(false);
        fingerprintInput.setHint("Verified SHA-256 fingerprint");layout.addView(fingerprintInput);
        formDialog=show(new AlertDialog.Builder(this).setTitle("Connect memory with your laptop").setView(layout)
            .setPositiveButton("Review connection",null).setNegativeButton("Close",(d,w)->finish()).setOnCancelListener(d->finish()).create());
        formDialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{
            if(bundle==null){bundleLabel.setText("Choose an enrollment file first.");return;}
            String frozen=bundle,fp=fingerprintInput.getText().toString();
            work(()->sync.previewEnrollment(frozen,fp,"Sora phone"),preview->{
                try{confirmDialog=show(new AlertDialog.Builder(this).setTitle("Review memory connection")
                    .setMessage(description(preview)+"\n\nConnect only if this is your verified laptop. Enrollment does not transfer memories.")
                    .setPositiveButton("Connect",(d,w)->work(()->{
                        JSONObject data=new JSONObject(frozen);
                        return sync.enroll(data.getJSONObject("invitation").toString(),data.getString("origin"),data.getString("ca_pem"),fp,"Sora phone");
                    },ignored->refresh())).setNegativeButton("Cancel",(d,w)->enrollmentForm()).setOnCancelListener(d->enrollmentForm()).create());
                }catch(Exception error){unavailable();}
            });
        });
    }
    @Override public void onActivityResult(int request,int result,Intent data) {
        super.onActivityResult(request,result,data);if(request!=PICK_BUNDLE || result!=RESULT_OK)return;
        if(data==null || data.getData()==null || !"content".equals(data.getData().getScheme())
                || (data.getClipData()!=null && data.getClipData().getItemCount()>1))return;
        final android.net.Uri uri=data.getData();
        work(()->{
            try(InputStream in=getContentResolver().openInputStream(uri);ByteArrayOutputStream out=new ByteArrayOutputStream()){
                if(in==null)throw new IllegalArgumentException();byte[] buffer=new byte[4096];int n;
                while((n=in.read(buffer))!=-1){if(out.size()+n>192*1024)throw new IllegalArgumentException();out.write(buffer,0,n);}
                JSONObject value=new JSONObject(out.toString(StandardCharsets.UTF_8.name()));
                if(value.length()!=4 || value.getInt("version")!=1 || !value.has("origin") || !value.has("invitation") || !value.has("ca_pem"))throw new IllegalArgumentException();
                return value;
            }
        },value->{bundle=value.toString();enrollmentForm();});
    }
    private void choose(JSONObject value) {
        try {
            selected.clear();LinearLayout layout=new LinearLayout(this);layout.setOrientation(LinearLayout.VERTICAL);layout.setPadding(24,12,24,12);
            JSONArray scopes=value.getJSONArray("datasets");
            for(int i=0;i<scopes.length();i++){String key=scopes.getString(i);CheckBox box=new CheckBox(this);box.setText(label(key));layout.addView(box);selected.put(key,box);}
            choiceDialog=show(new AlertDialog.Builder(this).setTitle("Choose memories to sync").setView(layout)
                .setPositiveButton("Review",null).setNegativeButton("Cancel",(d,w)->refresh()).setOnCancelListener(d->refresh()).create());
            choiceDialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{
                JSONArray chosen=new JSONArray();StringBuilder names=new StringBuilder();
                for(String key:selected.keySet())if(selected.get(key).isChecked()){chosen.put(key);names.append("\n• ").append(label(key));}
                if(chosen.length()==0){choiceDialog.setTitle("Choose at least one memory type");return;}
                choiceDialog.dismiss();String frozen=chosen.toString();
                confirmDialog=show(new AlertDialog.Builder(this).setTitle("Review synchronization")
                    .setMessage(value.optString("origin")+"\n\nSync only these memories:"+names+"\n\nConflicting versions remain for review. Accepted pages may remain if the connection later stops.")
                    .setPositiveButton("Sync now",(d,w)->work(()->sync.syncOnce(frozen),this::finished))
                    .setNegativeButton("Cancel",(d,w)->refresh()).setOnCancelListener(d->refresh()).create());
            });
        }catch(Exception error){unavailable();}
    }
    private void finished(JSONObject value) {
        try {
            int local=0,peer=0;JSONObject datasets=value.getJSONObject("datasets");java.util.Iterator<String> keys=datasets.keys();
            while(keys.hasNext()){JSONObject counts=datasets.getJSONObject(keys.next());local+=counts.getInt("local_conflicts");peer+=counts.getInt("remote_conflicts");}
            resultDialog=show(new AlertDialog.Builder(this).setTitle("Memory sync finished")
                .setMessage("Local conflicts: "+local+"\nLaptop conflicts: "+peer+"\n\nConflicts are retained for explicit review.")
                .setPositiveButton("Back",(d,w)->refresh()).setOnCancelListener(d->refresh()).create());
        }catch(Exception error){unavailable();}
    }
    private void forget() {
        confirmDialog=show(new AlertDialog.Builder(this).setTitle("Remove local memory connection?")
            .setMessage("This removes only this phone's saved connection. Existing memories, laptop credentials and replica trust remain. Revoke the credential on the laptop separately.")
            .setPositiveButton("Remove local connection",(d,w)->work(()->sync.forgetLocalProfile(),ignored->{bundle=null;refresh();}))
            .setNegativeButton("Cancel",(d,w)->refresh()).setOnCancelListener(d->refresh()).create());
    }
    private void unavailable() {
        dismissAll();AlertDialog.Builder builder=new AlertDialog.Builder(this).setTitle("Memory connection unavailable")
            .setMessage("Check the local account, invitation, independently verified fingerprint and laptop availability. A saved pending connection can be resumed. If enrollment stopped before saving, review laptop credentials before requesting another invitation.")
            .setNegativeButton("Close",(d,w)->finish()).setOnCancelListener(d->finish());
        if(sync!=null)builder.setPositiveButton("Try again",(d,w)->refresh()).setNeutralButton("Remove local connection",(d,w)->forget());
        statusDialog=show(builder.create());
    }
    @Override public void onDestroy(){closed=true;dismissAll();if(sync!=null)sync.close();worker.shutdownNow();super.onDestroy();}
}
