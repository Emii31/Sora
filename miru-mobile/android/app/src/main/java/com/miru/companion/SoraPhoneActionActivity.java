package com.miru.companion;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.WindowManager;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.RejectedExecutionException;

/** Notification-only functional review; the external app still requires Call/Send. */
public final class SoraPhoneActionActivity extends Activity {
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private LocalPhoneActionClient client;
    private AlertDialog reviewDialog;
    private AlertDialog feedbackDialog;
    private volatile boolean closed;

    private AlertDialog secureShow(AlertDialog value) {
        if (value.getWindow()!=null) value.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        value.show();
        if (value.getWindow()!=null) value.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        return value;
    }

    private void submit(Runnable action) {
        if (closed) return;
        try { worker.execute(action); }
        catch (RejectedExecutionException ignored) { /* Activity was destroyed. */ }
    }

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        try {
            String id=PhoneActionPolicy.uuid(getIntent().getStringExtra("request_id"));
            client=LocalPhoneActionClient.current(this,getIntent().getStringExtra("profile"));
            MiruPythonRuntime.start(this,new MiruPythonRuntime.StartCallback() {
                public void onReady(String ignored) { submit(() -> load(id)); }
                public void onError(String ignored) { runOnUiThread(() -> failed()); }
            });
        } catch (Exception error) { failed(); }
    }
    private void load(String id) {
        try {
            PhoneActionPolicy.Preview value=client.read(id);
            runOnUiThread(() -> review(value));
        } catch (Exception error) { runOnUiThread(() -> failed()); }
    }
    private void review(PhoneActionPolicy.Preview value) {
        if (isFinishing() || isDestroyed()) return;
        if (!client.active() || !value.live(System.currentTimeMillis()/1000)) { failed(); return; }
        String details=(value.recipientLabel.isEmpty()?"":value.recipientLabel+"\n")+value.number+("sms".equals(value.kind) ? "\n\n"+value.message : "")
                +"\n\nThis only opens your phone app. You still choose Call or Send there.";
        reviewDialog=secureShow(new AlertDialog.Builder(this).setTitle("call".equals(value.kind) ? "Review call request" : "Review SMS request")
                .setMessage(details).setPositiveButton("call".equals(value.kind) ? "Open dialer" : "Open SMS composer", (dialog,which) -> handoff(value))
                .setNegativeButton("Cancel request", (dialog,which) -> submit(() -> {
                    try { client.cancel(value); runOnUiThread(this::finish); }
                    catch (Exception error) { runOnUiThread(() -> failed()); }
                })).setOnCancelListener(dialog -> finish()).create());
    }
    static Intent externalIntent(PhoneActionPolicy.Preview value) {
        PhoneActionPolicy.payload(value.kind,value.number,value.message);
        Intent intent=new Intent(PhoneActionPolicy.action(value.kind),Uri.parse(PhoneActionPolicy.uri(value.kind,value.number)));
        if ("sms".equals(value.kind)) intent.putExtra("sms_body",value.message);
        return intent;
    }
    private void handoff(PhoneActionPolicy.Preview value) {
        Intent target=externalIntent(value);
        if (!client.active() || target.resolveActivity(getPackageManager())==null) { failed(); return; }
        submit(() -> {
            try {
                client.release(value);
                runOnUiThread(() -> {
                    if (isFinishing() || isDestroyed()) return;
                    if (!client.active() || !value.live(System.currentTimeMillis()/1000)) { failed(); return; }
                    try { startActivity(target); finish(); }
                    catch (Exception error) { failed(); }
                });
            } catch (Exception error) { runOnUiThread(() -> failed()); }
        });
    }
    private void failed() {
        if (isFinishing() || isDestroyed()) return;
        if (reviewDialog!=null) reviewDialog.dismiss();
        if (feedbackDialog!=null && feedbackDialog.isShowing()) return;
        feedbackDialog=secureShow(new AlertDialog.Builder(this).setTitle("Phone request unavailable")
                .setMessage("The request expired, changed, or could not be opened. Sora did not automatically call or send a message. Review its status before creating a fresh request.")
                .setPositiveButton("Close",(dialog,which) -> finish()).setOnCancelListener(dialog -> finish()).create());
    }
    @Override public void onResume() {
        super.onResume();
        if (client!=null && !client.active() && !isFinishing()) {
            if (reviewDialog!=null) reviewDialog.dismiss();
            failed();
        }
    }
    @Override public void onDestroy() {
        closed=true;
        if (reviewDialog!=null) reviewDialog.dismiss();
        if (feedbackDialog!=null) feedbackDialog.dismiss();
        if (client!=null) client.close();
        worker.shutdownNow();
        super.onDestroy();
    }
}
