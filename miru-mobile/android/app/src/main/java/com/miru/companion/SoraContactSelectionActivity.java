package com.miru.companion;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.os.Bundle;
import android.provider.ContactsContract.CommonDataKinds.Phone;
import android.text.InputType;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;

/** Explicit selected-contact import. No READ_CONTACTS or automatic save. */
public final class SoraContactSelectionActivity extends Activity {
    private static final int PICK_PHONE=6701;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private LocalPhoneActionClient client;
    private volatile boolean closed;
    private String requestId;
    private AlertDialog introDialog,formDialog,feedbackDialog;
    private EditText nameInput,numberInput,aliasInput;
    private TextView status;
    private String[] frozen;

    private AlertDialog secureShow(AlertDialog value) {
        if (value.getWindow()!=null) value.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        value.show();
        if (value.getWindow()!=null) value.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        return value;
    }

    private void submit(Runnable action) {
        if (closed) return;
        try { worker.execute(action); } catch (RejectedExecutionException ignored) { }
    }
    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        requestId=saved==null?UUID.randomUUID().toString():saved.getString("request_id",UUID.randomUUID().toString());
        try {
            client=LocalPhoneActionClient.current(this,getIntent().getStringExtra("profile"));
            MiruPythonRuntime.start(this,new MiruPythonRuntime.StartCallback() {
                public void onReady(String ignored) {
                    submit(() -> {
                        try { client.verifyContactAccess();runOnUiThread(() -> intro()); }
                        catch (Exception error) { runOnUiThread(() -> failed()); }
                    });
                }
                public void onError(String ignored) { runOnUiThread(() -> failed()); }
            });
        } catch (Exception error) { failed(); }
    }
    private boolean active() { return !closed && !isFinishing() && client!=null && client.active(); }
    private void intro() {
        if (!active()) { failed();return; }
        introDialog=secureShow(new AlertDialog.Builder(this).setTitle("Save a selected contact")
                .setMessage("Choose one phone-number entry, then review its name, exact number and optional alias. Sora saves only what you confirm; it does not scan your address book.")
                .setPositiveButton("Choose contact",(dialog,which) -> pick())
                .setNegativeButton("Cancel",(dialog,which) -> finish()).setOnCancelListener(dialog -> finish()).create());
    }
    static Intent pickerIntent() { return new Intent(Intent.ACTION_PICK).setType(Phone.CONTENT_TYPE); }
    private void pick() {
        if (!active()) { failed();return; }
        Intent intent=pickerIntent();
        if (intent.resolveActivity(getPackageManager())==null) { failed();return; }
        try { startActivityForResult(intent,PICK_PHONE); }
        catch (Exception error) { failed(); }
    }
    @Override public void onActivityResult(int request,int result,Intent data) {
        super.onActivityResult(request,result,data);
        if (request!=PICK_PHONE) return;
        if (!active()) { failed();return; }
        if (result!=RESULT_OK) { finish();return; }
        if (data==null || data.getData()==null || (data.getClipData()!=null && data.getClipData().getItemCount()>1)) { failed();return; }
        submit(() -> {
            try {
                client.verifyContactAccess();
                if (!active()) throw new IllegalStateException();
                SelectedPhoneContactReader.Selected selected=SelectedPhoneContactReader.read(getContentResolver(),data.getData());
                runOnUiThread(() -> form(selected));
            } catch (Exception error) { runOnUiThread(() -> failed()); }
        });
    }
    private EditText input(LinearLayout layout,String title,String value,int type) {
        TextView label=new TextView(this);label.setText(title);layout.addView(label);
        EditText edit=new EditText(this);edit.setSingleLine(true);edit.setInputType(type);edit.setText(value);
        layout.addView(edit,new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,ViewGroup.LayoutParams.WRAP_CONTENT));
        return edit;
    }
    private void form(SelectedPhoneContactReader.Selected selected) {
        if (!active()) { failed();return; }
        LinearLayout layout=new LinearLayout(this);layout.setOrientation(LinearLayout.VERTICAL);
        int padding=(int)(20*getResources().getDisplayMetrics().density);layout.setPadding(padding,padding,padding,padding);
        nameInput=input(layout,"Name",selected.name,InputType.TYPE_CLASS_TEXT);
        numberInput=input(layout,"Exact international number",selected.number,InputType.TYPE_CLASS_PHONE);
        aliasInput=input(layout,"Optional alias (for example Mom)","",InputType.TYPE_CLASS_TEXT);
        status=new TextView(this);status.setText("Nothing is saved until you choose Save to Sora. No call or message will be sent.");layout.addView(status);
        formDialog=secureShow(new AlertDialog.Builder(this).setTitle("Review selected contact").setView(layout)
                .setPositiveButton("Save to Sora",null).setNegativeButton("Cancel",(dialog,which) -> finish())
                .setOnCancelListener(dialog -> finish()).create());
        formDialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(view -> save());
    }
    private void save() {
        if (!active()) { failed();return; }
        try {
            if (frozen==null) frozen=new String[]{ContactSelectionPolicy.label(nameInput.getText().toString(),false),
                    ContactSelectionPolicy.internationalNumber(numberInput.getText().toString()),
                    ContactSelectionPolicy.label(aliasInput.getText().toString(),true)};
        } catch (IllegalArgumentException error) { status.setText(error.getMessage());return; }
        nameInput.setEnabled(false);numberInput.setEnabled(false);aliasInput.setEnabled(false);
        formDialog.getButton(AlertDialog.BUTTON_POSITIVE).setEnabled(false);
        status.setText("Saving selected contact...");
        submit(() -> {
            try {
                client.saveSelectedContact(requestId,frozen[0],frozen[1],frozen[2]);
                runOnUiThread(() -> {
                    if (!active()) { failed();return; }
                    formDialog.dismiss();
                    feedbackDialog=secureShow(new AlertDialog.Builder(this).setTitle("Contact saved to Sora")
                            .setMessage("Only the reviewed entry was saved. No call or message was sent.")
                            .setPositiveButton("Close",(dialog,which) -> finish()).setOnCancelListener(dialog -> finish()).create());
                });
            } catch (Exception error) {
                runOnUiThread(() -> {
                    if (!active()) { failed();return; }
                    status.setText("Save status could not be confirmed. Retry the same details, or close and review your saved contacts.");
                    formDialog.getButton(AlertDialog.BUTTON_POSITIVE).setText("Retry same save");
                    formDialog.getButton(AlertDialog.BUTTON_POSITIVE).setEnabled(true);
                });
            }
        });
    }
    private void failed() {
        if (closed || isFinishing() || isDestroyed()) return;
        if (introDialog!=null) introDialog.dismiss();if (formDialog!=null) formDialog.dismiss();
        if (feedbackDialog!=null && feedbackDialog.isShowing()) return;
        feedbackDialog=secureShow(new AlertDialog.Builder(this).setTitle("Contact selection unavailable")
                .setMessage("The local account or selected row is unavailable. No address-book scan or automatic contact import was performed.")
                .setPositiveButton("Close",(dialog,which) -> finish()).setOnCancelListener(dialog -> finish()).create());
    }
    @Override public void onResume() { super.onResume();if (client!=null && !client.active()) failed(); }
    @Override public void onSaveInstanceState(Bundle state) { state.putString("request_id",requestId);super.onSaveInstanceState(state); }
    @Override public void onDestroy() {
        closed=true;
        if (introDialog!=null) introDialog.dismiss();if (formDialog!=null) formDialog.dismiss();if (feedbackDialog!=null) feedbackDialog.dismiss();
        if (client!=null) client.close();worker.shutdownNow();super.onDestroy();
    }
}
