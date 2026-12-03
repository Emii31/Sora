package com.miru.companion;

import android.app.Activity;
import android.os.Bundle;
import android.os.SystemClock;
import android.widget.TextView;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;
import org.json.*;

/** Debug-only fresh-package harness, deliberately outside instrumentation. */
public final class PhoneReminderWakeTestHostActivity extends Activity {
    private final java.util.concurrent.ExecutorService worker=java.util.concurrent.Executors.newSingleThreadExecutor();
    private static final String BASE="http://127.0.0.1:15049";
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        if(!"com.miru.companion".equals(getPackageName()) || BuildConfig.SORA_EMBEDDED_PORT!=15049
                || !getIntent().getBooleanExtra("disposable_wake_test",false)
                || !new File(getFilesDir(),"sora-reminder-wake-test-only").isFile()){finish();return;}
        TextView text=new TextView(this);text.setText("Synthetic reminder wake qualification");setContentView(text);
        MiruPythonRuntime.start(this,new MiruPythonRuntime.StartCallback(){
            @Override public void onReady(String url){worker.execute(()->prepare());}
            @Override public void onError(String error){fail();}
        });
    }
    private void fail(){try{save(new JSONObject().put("setup_failed",true));}catch(Exception ignored){}}
    private JSONObject request(String path,JSONObject body,String token,String secret,int expected)throws Exception{
        HttpURLConnection con=(HttpURLConnection)new URL(BASE+path).openConnection(Proxy.NO_PROXY);
        try{
            con.setRequestMethod(body==null?"GET":"POST");con.setConnectTimeout(5000);con.setReadTimeout(15000);
            con.setInstanceFollowRedirects(false);
            if(token!=null)con.setRequestProperty("Authorization","Bearer "+token);
            if(secret!=null)con.setRequestProperty("X-Miru-Client-Secret",secret);
            if(body!=null){con.setDoOutput(true);con.setRequestProperty("Content-Type","application/json");
                try(OutputStream out=con.getOutputStream()){out.write(body.toString().getBytes(StandardCharsets.UTF_8));}}
            if(con.getResponseCode()!=expected)throw new IOException("Synthetic route status");
            try(InputStream in=con.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] b=new byte[2048];int n;while((n=in.read(b))!=-1){if(out.size()+n>65536)throw new IOException("Size");out.write(b,0,n);}
                return new JSONObject(out.toString("UTF-8"));}
        }finally{con.disconnect();}
    }
    private void save(JSONObject value)throws Exception{
        File staged=new File(getFilesDir(),"wake-test-state.part"),target=new File(getFilesDir(),"wake-test-state.json");
        try(FileOutputStream out=new FileOutputStream(staged)){out.write(value.toString().getBytes(StandardCharsets.UTF_8));out.getFD().sync();}
        Files.move(staged.toPath(),target.toPath(),StandardCopyOption.ATOMIC_MOVE,StandardCopyOption.REPLACE_EXISTING);
    }
    private void prepare(){
        try{
            JSONObject account=request("/api/client/local/start",new JSONObject(),null,MiruProfileStore.getOrCreateClientSecret(this),200);
            String token=account.getString("token");
            MiruProfileStore.activateProfile(this,"local",BASE,account.getString("user_id"),token,"");
            String profile=MiruProfileStore.activeProfileKey(this);
            if(PhoneReminderAlarms.enabled(this) || PhoneReminderAlarms.permitted(this))throw new IOException("Expected denied fresh state");
            boolean denied=false;try{PhoneReminderAlarms.enable(this,profile);}catch(IllegalStateException expected){denied=true;}
            if(!denied || PhoneReminderAlarms.enabled(this))throw new IOException("Permission refusal failed");
            save(new JSONObject().put("ready_for_test_permissions",true));
            long until=SystemClock.elapsedRealtime()+60000;
            while(!PhoneReminderAlarms.permitted(this) && SystemClock.elapsedRealtime()<until)SystemClock.sleep(100);
            if(!PhoneReminderAlarms.permitted(this))throw new IOException("Test permissions not supplied");
            ZonedDateTime now=ZonedDateTime.now(ZoneOffset.UTC),due=now.plusMinutes(1).truncatedTo(ChronoUnit.MINUTES);
            if(Duration.between(now,due).getSeconds()<40)due=due.plusMinutes(1);
            JSONObject body=new JSONObject().put("title","Synthetic wake reminder").put("timezone","UTC")
                .put("local_time",due.format(DateTimeFormatter.ofPattern("uuuu-MM-dd HH:mm")));
            JSONObject row=request("/api/reminders",body,token,null,201);
            body.put("title","Cancelled synthetic reminder");JSONObject cancelled=request("/api/reminders",body,token,null,201);
            request("/api/reminders/"+cancelled.getString("id")+"/cancel",new JSONObject().put("revision",1),token,null,200);
            PhoneReminderAlarms.enable(this,profile);PhoneReminderAlarms.start(this);
            until=SystemClock.elapsedRealtime()+15000;
            while(!PhoneReminderAlarms.prefs(this).getBoolean("armed",false) && SystemClock.elapsedRealtime()<until)SystemClock.sleep(100);
            if(!PhoneReminderAlarms.prefs(this).getBoolean("armed",false)
                    || PhoneReminderAlarms.prefs(this).getLong("due",0)!=due.toInstant().toEpochMilli())throw new IOException("Not armed");
            if(new File(getFilesDir(),"debug-voice").exists())throw new IOException("Unexpected voice models");
            save(new JSONObject().put("id",row.getString("id")).put("cancelled_id",cancelled.getString("id"))
                .put("tag",profile+":"+row.getString("delivery_id")).put("due_ms",due.toInstant().toEpochMilli())
                .put("pid",android.os.Process.myPid()).put("permission_refusal_verified",true));
        }catch(Exception ignored){fail();}
    }
    @Override protected void onDestroy(){worker.shutdownNow();super.onDestroy();}
}
