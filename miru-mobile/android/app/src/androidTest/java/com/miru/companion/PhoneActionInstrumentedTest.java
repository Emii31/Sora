package com.miru.companion;

import static org.junit.Assert.*;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.Instrumentation;
import android.app.NotificationManager;
import android.content.Context;
import android.content.Intent;
import android.os.ParcelFileDescriptor;
import android.os.SystemClock;
import android.service.notification.StatusBarNotification;
import android.widget.TextView;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;
import java.io.*;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;

/** Fresh disposable package only. External dialer/composer starts are intercepted. */
@RunWith(AndroidJUnit4.class)
public class PhoneActionInstrumentedTest {
    private static final String BASE="http://127.0.0.1:5001", PATH="/api/phone-drafts/local";
    private static final String NUMBER="+12025550100", MESSAGE="Synthetic tea\nচা";
    interface Check { boolean ready() throws Exception; }
    private final Instrumentation instrumentation=InstrumentationRegistry.getInstrumentation();
    private void await(Check check,long millis) throws Exception {
        long end=SystemClock.elapsedRealtime()+millis;
        while (SystemClock.elapsedRealtime()<end) { if (check.ready()) return; SystemClock.sleep(200); }
        fail("Phone action qualification timed out");
    }
    private Context context() {
        Context value=instrumentation.getTargetContext();
        assertEquals("com.miru.companion",value.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_phone_action_test"));
        assertTrue(new File(value.getFilesDir(),"sora-phone-action-test-only").isFile());
        return value;
    }
    private Object invoke(String owner,String method,Class<?>[] types,Object... args) throws Exception {
        Class<?> type=context().getClassLoader().loadClass("com.miru.companion."+owner);
        Method target=type.getDeclaredMethod(method,types); target.setAccessible(true);
        return target.invoke(null,args);
    }
    private String profile(String method) throws Exception {
        return (String) invoke("MiruProfileStore",method,new Class<?>[]{Context.class},context());
    }
    private Activity openMain() throws Exception {
        Activity activity=instrumentation.startActivitySync(new Intent().setClassName(context(),"com.miru.companion.MainActivity")
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        await(() -> (Boolean) invoke("MiruPythonRuntime","isReady",new Class<?>[0]),60000);
        return activity;
    }
    private JSONObject request(String method,String path,JSONObject body,String token,String secret,int expected) throws Exception {
        HttpURLConnection connection=(HttpURLConnection)new URL(BASE+path).openConnection();
        try {
            connection.setConnectTimeout(5000); connection.setReadTimeout(5000); connection.setInstanceFollowRedirects(false);
            connection.setRequestMethod(method);
            if(token!=null) connection.setRequestProperty("Authorization","Bearer "+token);
            if(secret!=null) connection.setRequestProperty("X-Miru-Client-Secret",secret);
            if(body!=null) {
                connection.setRequestProperty("Content-Type","application/json");connection.setDoOutput(true);
                try(OutputStream output=connection.getOutputStream()){output.write(body.toString().getBytes(StandardCharsets.UTF_8));}
            }
            assertEquals(expected,connection.getResponseCode());
            try(InputStream input=connection.getInputStream();ByteArrayOutputStream output=new ByteArrayOutputStream()) {
                byte[] bytes=new byte[2048];int size;
                while((size=input.read(bytes))!=-1){assertTrue(output.size()+size<=65536);output.write(bytes,0,size);}
                return new JSONObject(output.toString("UTF-8"));
            }
        } finally {connection.disconnect();}
    }
    private void shell(String command) throws Exception {
        ParcelFileDescriptor descriptor=instrumentation.getUiAutomation().executeShellCommand(command);
        try(InputStream input=new ParcelFileDescriptor.AutoCloseInputStream(descriptor)){byte[] bytes=new byte[1024];while(input.read(bytes)!=-1){}}
    }
    private void startService(String token) throws Exception {
        context().startForegroundService(new Intent(context(),MiruConnectionService.class).putExtra("serverUrl",BASE)
                .putExtra("authToken",token).putExtra("deviceId",profile("getOrCreateInstallDeviceId")));
    }
    private StatusBarNotification notice(String tag) {
        for(StatusBarNotification value:context().getSystemService(NotificationManager.class).getActiveNotifications())
            if(tag.equals(value.getTag()) && value.getId()==4200)return value;
        return null;
    }
    private JSONObject create(String token,String kind) throws Exception {
        return request("POST",PATH,new JSONObject().put("request_id",UUID.randomUUID().toString()).put("kind",kind)
                .put("number",NUMBER).put("message","sms".equals(kind)?MESSAGE:""),token,null,201).getJSONObject("request");
    }
    private AlertDialog dialog(Activity activity,String name) throws Exception {
        Field field=activity.getClass().getDeclaredField(name);field.setAccessible(true);
        return (AlertDialog)field.get(activity);
    }
    private Activity tap(StatusBarNotification notice) throws Exception {
        Instrumentation.ActivityMonitor monitor=instrumentation.addMonitor("com.miru.companion.SoraPhoneActionActivity",null,false);
        try {
            notice.getNotification().contentIntent.send();
            Activity activity=instrumentation.waitForMonitorWithTimeout(monitor,15000);
            assertNotNull("Review Activity did not open",activity);
            return activity;
        } finally {instrumentation.removeMonitor(monitor);}
    }
    private void save(String name,JSONObject data) throws Exception {
        try(FileOutputStream output=new FileOutputStream(new File(context().getFilesDir(),name))){output.write(data.toString().getBytes(StandardCharsets.UTF_8));output.getFD().sync();}
    }
    @Test public void reviewCancelAndInterceptHandoffs() throws Exception {
        openMain();
        JSONObject account=request("POST","/api/client/local/start",new JSONObject(),null,profile("getOrCreateClientSecret"),200);
        String token=account.getString("token");
        invoke("MiruProfileStore","activateProfile",new Class<?>[]{Context.class,String.class,String.class,String.class,String.class,String.class},
                context(),"local",BASE,account.getString("user_id"),token,"");
        String profile=profile("activeProfileKey");
        Class<?> clientType=context().getClassLoader().loadClass("com.miru.companion.LocalPhoneActionClient");
        java.lang.reflect.Constructor<?> constructor=clientType.getDeclaredConstructor(Context.class,String.class,String.class,String.class);
        constructor.setAccessible(true);Object client=constructor.newInstance(context(),BASE,token,profile);
        Method active=clientType.getDeclaredMethod("active");active.setAccessible(true);
        assertTrue((Boolean)active.invoke(client));
        context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).edit().putString("active_profile_key","synthetic-other-profile").commit();
        assertFalse((Boolean)active.invoke(client));
        context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).edit().putString("active_profile_key",profile).commit();
        Method close=clientType.getDeclaredMethod("close");close.setAccessible(true);close.invoke(client);
        JSONObject cancel=create(token,"sms");String cancelTag=profile+":phone:"+cancel.getString("id");
        startService(token);SystemClock.sleep(17000);
        assertNull(notice(cancelTag));
        assertEquals("draft",request("GET",PATH+"/"+cancel.getString("id"),null,token,null,200).getJSONObject("request").getString("state"));
        shell("pm grant com.miru.companion android.permission.POST_NOTIFICATIONS");
        await(() -> notice(cancelTag)!=null,30000);
        StatusBarNotification first=notice(cancelTag);
        assertFalse(first.getNotification().extras.toString().contains(NUMBER));
        assertFalse(first.getNotification().extras.toString().contains(MESSAGE));
        Activity cancelled=tap(first);await(() -> dialog(cancelled,"reviewDialog")!=null,15000);
        AlertDialog review=dialog(cancelled,"reviewDialog");
        AtomicReference<String> visible=new AtomicReference<>();
        instrumentation.runOnMainSync(() -> visible.set(((TextView)review.findViewById(android.R.id.message)).getText().toString()));
        assertTrue(visible.get().contains(NUMBER));assertTrue(visible.get().contains(MESSAGE));
        instrumentation.runOnMainSync(() -> review.getButton(AlertDialog.BUTTON_NEGATIVE).performClick());
        await(() -> "cancelled".equals(request("GET",PATH+"/"+cancel.getString("id"),null,token,null,200).getJSONObject("request").getString("state")),10000);
        Activity stale=tap(first);await(() -> dialog(stale,"feedbackDialog")!=null,10000);
        assertNull(dialog(stale,"reviewDialog"));instrumentation.runOnMainSync(stale::finish);
        AtomicReference<Intent> intercepted=new AtomicReference<>();
        Instrumentation.ActivityMonitor block=new Instrumentation.ActivityMonitor(){
            @Override public Instrumentation.ActivityResult onStartActivity(Intent intent){
                if(Intent.ACTION_DIAL.equals(intent.getAction()) || Intent.ACTION_SENDTO.equals(intent.getAction())) {
                    intercepted.set(new Intent(intent));return new Instrumentation.ActivityResult(Activity.RESULT_CANCELED,null);
                }
                return null;
            }};
        instrumentation.addMonitor(block);
        JSONObject last=null;
        try {
            for(String kind:new String[]{"call","sms"}) {
                JSONObject row=create(token,kind);last=row;
                String tag=profile+":phone:"+row.getString("id");
                await(() -> notice(tag)!=null,30000);
                Activity activity=tap(notice(tag));await(() -> dialog(activity,"reviewDialog")!=null,15000);
                AlertDialog ready=dialog(activity,"reviewDialog");intercepted.set(null);
                instrumentation.runOnMainSync(() -> ready.getButton(AlertDialog.BUTTON_POSITIVE).performClick());
                await(() -> intercepted.get()!=null,15000);
                Intent intent=intercepted.get();assertEquals("call".equals(kind)?Intent.ACTION_DIAL:Intent.ACTION_SENDTO,intent.getAction());
                assertEquals(("call".equals(kind)?"tel:":"smsto:")+NUMBER,intent.getDataString());
                if("sms".equals(kind))assertEquals(MESSAGE,intent.getStringExtra("sms_body"));
                JSONObject released=request("GET",PATH+"/"+row.getString("id"),null,token,null,200);
                assertEquals("released",released.getJSONObject("request").getString("state"));
                assertFalse(released.getBoolean("communication_sent"));
            }
        } finally {instrumentation.removeMonitor(block);}
        save("phone-action-state.json",new JSONObject().put("id",last.getString("id")).put("pid",android.os.Process.myPid()));
        save("phone-action-qualification.json",new JSONObject().put("permission_denial_kept_draft",true)
                .put("generic_actual_notification",true).put("exact_native_review",true).put("native_cancel_persisted",true)
                .put("stale_notice_blocked",true).put("profile_switch_invalidates_native_client",true)
                .put("dial_and_sms_intents_intercepted",true).put("messages_or_calls_sent",false));
        context().stopService(new Intent(context(),MiruConnectionService.class));
    }
    @Test public void afterRestartReleasedRequestDoesNotReappear() throws Exception {
        JSONObject state=new JSONObject(new String(Files.readAllBytes(new File(context().getFilesDir(),"phone-action-state.json").toPath()),StandardCharsets.UTF_8));
        assertNotEquals(state.getInt("pid"),android.os.Process.myPid());
        openMain();String token=context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).getString("miru_auth_token","");
        startService(token);SystemClock.sleep(17000);
        JSONObject row=request("GET",PATH+"/"+state.getString("id"),null,token,null,200).getJSONObject("request");
        assertEquals("released",row.getString("state"));
        assertNull(notice(profile("activeProfileKey")+":phone:"+state.getString("id")));
        JSONObject report=new JSONObject(new String(Files.readAllBytes(new File(context().getFilesDir(),"phone-action-qualification.json").toPath()),StandardCharsets.UTF_8));
        report.put("released_request_survives_app_restart_without_repost",true);save("phone-action-qualification.json",report);
        context().stopService(new Intent(context(),MiruConnectionService.class));
    }
}
