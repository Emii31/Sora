package com.miru.companion;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.SystemClock;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.io.*;
import java.lang.reflect.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.time.*;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

/** Separate port, fresh package, synthetic schedule; never loads voice models. */
@RunWith(AndroidJUnit4.class)
public final class PhoneReminderWakeInstrumentedTest {
    private static final String BASE="http://127.0.0.1:15049";
    private Context c(){
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_wake"));
        assertTrue(new File(c.getFilesDir(),"sora-reminder-wake-test-only").isFile());return c;
    }
    private Object invoke(String owner,String name,Class<?>[] types,Object...args)throws Exception{
        Method m=c().getClassLoader().loadClass("com.miru.companion."+owner).getDeclaredMethod(name,types);m.setAccessible(true);return m.invoke(null,args);
    }
    private Object alarm(String name)throws Exception{return invoke("PhoneReminderAlarms",name,new Class[]{Context.class},c());}
    private void await(java.util.concurrent.Callable<Boolean> check,long timeout)throws Exception{
        long end=SystemClock.elapsedRealtime()+timeout;
        while(SystemClock.elapsedRealtime()<end){if(check.call())return;SystemClock.sleep(200);}fail("Timed out waiting for synthetic reminder state");
    }
    private JSONObject request(String path,JSONObject body,String token,String secret,int status)throws Exception{
        HttpURLConnection con=(HttpURLConnection)new URL(BASE+path).openConnection(java.net.Proxy.NO_PROXY);
        try{
            con.setRequestMethod(body==null?"GET":"POST");con.setConnectTimeout(5000);con.setReadTimeout(15000);con.setInstanceFollowRedirects(false);
            if(token!=null)con.setRequestProperty("Authorization","Bearer "+token);
            if(secret!=null)con.setRequestProperty("X-Miru-Client-Secret",secret);
            if(body!=null){con.setDoOutput(true);con.setRequestProperty("Content-Type","application/json");try(OutputStream o=con.getOutputStream()){o.write(body.toString().getBytes(StandardCharsets.UTF_8));}}
            assertEquals(status,con.getResponseCode());
            InputStream stream=status>=400?con.getErrorStream():con.getInputStream();
            try(InputStream in=stream;ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] b=new byte[2048];int n;while((n=in.read(b))!=-1){assertTrue(out.size()+n<65536);out.write(b,0,n);}return new JSONObject(out.toString("UTF-8"));}
        }finally{con.disconnect();}
    }
    private void save(JSONObject value)throws Exception{
        try(FileOutputStream out=new FileOutputStream(new File(c().getFilesDir(),"wake-test-state.json"))){out.write(value.toString().getBytes(StandardCharsets.UTF_8));out.getFD().sync();}
    }
    private JSONObject state()throws Exception{return new JSONObject(new String(Files.readAllBytes(new File(c().getFilesDir(),"wake-test-state.json").toPath()),StandardCharsets.UTF_8));}
    private void shell(String cmd)throws Exception{
        try(InputStream in=new android.os.ParcelFileDescriptor.AutoCloseInputStream(InstrumentationRegistry.getInstrumentation().getUiAutomation().executeShellCommand(cmd))){byte[] b=new byte[1024];while(in.read(b)!=-1){}}
    }
    private Activity foreground()throws Exception{
        new File(c().getFilesDir(),"sora-core-memory-test-only").createNewFile();
        return InstrumentationRegistry.getInstrumentation().startActivitySync(new Intent().setClassName(c(),"com.miru.companion.CoreMemoryTestHostActivity")
                .putExtra("disposable_memory_test",true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
    }
    private void backend()throws Exception{
        Field port=c().getClassLoader().loadClass("com.miru.companion.BuildConfig").getDeclaredField("SORA_EMBEDDED_PORT");port.setAccessible(true);assertEquals(15049,port.getInt(null));
        Class<?> callback=c().getClassLoader().loadClass("com.miru.companion.MiruPythonRuntime$StartCallback");
        Object cb=java.lang.reflect.Proxy.newProxyInstance(callback.getClassLoader(),new Class[]{callback},(p,m,a)->null);
        invoke("MiruPythonRuntime","start",new Class[]{Context.class,callback},c(),cb);
        await(()->(Boolean)invoke("MiruPythonRuntime","isReady",new Class[]{}),60000);
    }
    @Test public void verifyDeliveryPauseAndSessionChange()throws Exception{
        JSONObject state=state();backend();
        SharedPreferences p=c().getSharedPreferences("miru_prefs",0);String token=p.getString("miru_auth_token","");
        JSONObject row=request("/api/reminders/"+state.getString("id"),null,token,null,200);
        assertEquals("delivered",row.getString("state"));int revision=row.getInt("revision");
        assertEquals("cancelled",request("/api/reminders/"+state.getString("cancelled_id"),null,token,null,200).getString("state"));
        assertTrue(c().getSharedPreferences("sora_reminder_deliveries",0).getBoolean(state.getString("tag"),false));
        Activity host=foreground();alarm("start");
        SystemClock.sleep(1500);
        // A changed credential invalidates the running owner-enabled consumer.
        assertTrue(p.edit().putString("miru_auth_token","invalid-synthetic-session").commit());
        await(()->!(Boolean)alarm("enabled"),5000);
        assertFalse(c().getSharedPreferences("sora_local_reminder_wake",0).getBoolean("armed",false));
        p.edit().putString("miru_auth_token",token).commit();
        assertEquals(revision,request("/api/reminders/"+state.getString("id"),null,token,null,200).getInt("revision"));
        alarm("pause");assertFalse((Boolean)alarm("enabled"));
        state.put("delivered_once",true).put("cancelled_not_posted",true).put("session_change_disarmed",true).put("pause_verified",true);
        save(state);InstrumentationRegistry.getInstrumentation().runOnMainSync(host::finish);
    }
}
