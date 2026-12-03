package com.miru.companion;

import android.app.*;
import android.content.*;
import android.os.SystemClock;
import android.view.*;
import android.widget.*;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.io.*;
import java.lang.reflect.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

/** Synthetic contacts and intercepted external intents; separate backend port. */
@RunWith(AndroidJUnit4.class)
public final class VoicePhoneRequestsInstrumentedTest {
    private static final String BASE="http://127.0.0.1:15050",PATH="/api/phone-drafts/local";
    private final Instrumentation i=InstrumentationRegistry.getInstrumentation();
    private Context c(){
        Context c=i.getTargetContext();assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_voice_phone"));
        assertTrue(new File(c.getFilesDir(),"sora-voice-phone-test-only").isFile());return c;
    }
    private Object invoke(String owner,String name,Class<?>[] types,Object...args)throws Exception{
        Method m=c().getClassLoader().loadClass("com.miru.companion."+owner).getDeclaredMethod(name,types);m.setAccessible(true);return m.invoke(null,args);
    }
    private void await(java.util.concurrent.Callable<Boolean> check)throws Exception{
        long end=SystemClock.elapsedRealtime()+60000;
        while(SystemClock.elapsedRealtime()<end){if(check.call())return;SystemClock.sleep(150);}fail("Synthetic phone request check timed out");
    }
    private JSONObject request(String path,JSONObject body,String token,String secret,int expected)throws Exception{
        HttpURLConnection con=(HttpURLConnection)new URL(BASE+path).openConnection(java.net.Proxy.NO_PROXY);
        try{
            con.setRequestMethod(body==null?"GET":"POST");con.setConnectTimeout(5000);con.setReadTimeout(15000);con.setInstanceFollowRedirects(false);
            if(token!=null)con.setRequestProperty("Authorization","Bearer "+token);
            if(secret!=null)con.setRequestProperty("X-Miru-Client-Secret",secret);
            if(body!=null){con.setDoOutput(true);con.setRequestProperty("Content-Type","application/json");try(OutputStream o=con.getOutputStream()){o.write(body.toString().getBytes(StandardCharsets.UTF_8));}}
            assertEquals(expected,con.getResponseCode());
            try(InputStream in=con.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] b=new byte[2048];int n;while((n=in.read(b))!=-1){assertTrue(out.size()+n<1048576);out.write(b,0,n);}return new JSONObject(out.toString("UTF-8"));}
        }finally{con.disconnect();}
    }
    private JSONObject voice(String text,String token)throws Exception{
        JSONObject r=request("/api/chat",new JSONObject().put("text",text).put("turn_complete",true).put("voice_reply",true),token,null,200);
        assertTrue(r.getBoolean("voice_task"));assertEquals(200,r.getInt("task_status"));assertFalse(r.getBoolean("communication_sent"));return r;
    }
    private Activity open(String name)throws Exception{return i.startActivitySync(new Intent().setClassName(c(),"com.miru.companion."+name).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));}
    private Button find(View v,String text){
        if(v instanceof Button && text.equalsIgnoreCase(((Button)v).getText().toString()))return (Button)v;
        if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int n=0;n<g.getChildCount();n++){Button b=find(g.getChildAt(n),text);if(b!=null)return b;}}return null;
    }
    private void click(Activity a,String text)throws Exception{
        AtomicReference<Button> b=new AtomicReference<>();await(()->{i.runOnMainSync(()->b.set(find(a.getWindow().getDecorView(),text)));return b.get()!=null;});
        i.runOnMainSync(()->b.get().performClick());
    }
    private AlertDialog dialog(Activity a,String field)throws Exception{
        Field f=a.getClass().getDeclaredField(field);f.setAccessible(true);return (AlertDialog)f.get(a);
    }
    private Activity review(Activity list,String kind)throws Exception{
        Instrumentation.ActivityMonitor monitor=i.addMonitor("com.miru.companion.SoraPhoneActionActivity",null,false);
        try{click(list,"Review "+kind+": Synthetic Amma");Activity a=i.waitForMonitorWithTimeout(monitor,10000);assertNotNull(a);await(()->dialog(a,"reviewDialog")!=null);return a;}
        finally{i.removeMonitor(monitor);}
    }
    @Test public void voiceToNativeReviewAndInterceptedHandoff()throws Exception{
        Field port=c().getClassLoader().loadClass("com.miru.companion.BuildConfig").getDeclaredField("SORA_EMBEDDED_PORT");port.setAccessible(true);assertEquals(15050,port.getInt(null));
        Class<?> callback=c().getClassLoader().loadClass("com.miru.companion.MiruPythonRuntime$StartCallback");
        Object cb=java.lang.reflect.Proxy.newProxyInstance(callback.getClassLoader(),new Class[]{callback},(p,m,a)->null);
        invoke("MiruPythonRuntime","start",new Class[]{Context.class,callback},c(),cb);
        await(()->(Boolean)invoke("MiruPythonRuntime","isReady",new Class[]{}));
        String secret=(String)invoke("MiruProfileStore","getOrCreateClientSecret",new Class[]{Context.class},c());
        JSONObject account=request("/api/client/local/start",new JSONObject(),null,secret,200);String token=account.getString("token");
        invoke("MiruProfileStore","activateProfile",new Class[]{Context.class,String.class,String.class,String.class,String.class,String.class},c(),"local",BASE,account.getString("user_id"),token,"");
        request("/api/local-contacts",new JSONObject().put("request_id",UUID.randomUUID().toString()).put("display_name","Synthetic Amma")
            .put("number","+12025550100").put("aliases",new JSONArray().put("Mom")).put("confirm",true),token,null,201);
        Activity list=open("PhoneRequestsActivity");
        Instrumentation.ActivityMonitor contact=i.addMonitor("com.miru.companion.SoraContactSelectionActivity",null,false);
        try{
            click(list,"Add a selected contact");Activity picker=i.waitForMonitorWithTimeout(contact,10000);assertNotNull(picker);
            await(()->dialog(picker,"introDialog")!=null);AlertDialog intro=dialog(picker,"introDialog");
            // Cancel before the OS picker; never read a real phone contact.
            i.runOnMainSync(()->intro.getButton(AlertDialog.BUTTON_NEGATIVE).performClick());
        }finally{i.removeMonitor(contact);}
        JSONObject cancelled=voice("Prepare a call to my saved contact Mom",token).getJSONObject("request");
        click(list,"Refresh");Activity first=review(list,"call");AlertDialog d=dialog(first,"reviewDialog");
        i.runOnMainSync(()->d.getButton(AlertDialog.BUTTON_NEGATIVE).performClick());
        await(()->"cancelled".equals(request(PATH+"/"+cancelled.getString("id"),null,token,null,200).getJSONObject("request").getString("state")));
        AtomicReference<Intent> outgoing=new AtomicReference<>();
        Instrumentation.ActivityMonitor block=new Instrumentation.ActivityMonitor(){
            @Override public Instrumentation.ActivityResult onStartActivity(Intent value){
                if(Intent.ACTION_DIAL.equals(value.getAction())||Intent.ACTION_SENDTO.equals(value.getAction())){
                    outgoing.set(new Intent(value));return new Instrumentation.ActivityResult(Activity.RESULT_CANCELED,null);
                }return null;
            }};i.addMonitor(block);
        try{
            for(String kind:new String[]{"call","message"}){
                String text="call".equals(kind)?"Prepare a call to my saved contact Mom":"Prepare a text to my saved contact Mom saying Synthetic tea.";
                JSONObject row=voice(text,token).getJSONObject("request");assertEquals("draft",row.getString("state"));
                click(list,"Refresh");Activity review=review(list,kind);AlertDialog exact=dialog(review,"reviewDialog");
                AtomicReference<String> shown=new AtomicReference<>();i.runOnMainSync(()->shown.set(((TextView)exact.findViewById(android.R.id.message)).getText().toString()));
                assertTrue(shown.get().contains("Synthetic Amma")&&shown.get().contains("+12025550100"));
                if("message".equals(kind))assertTrue(shown.get().contains("Synthetic tea."));
                outgoing.set(null);i.runOnMainSync(()->exact.getButton(AlertDialog.BUTTON_POSITIVE).performClick());
                await(()->outgoing.get()!=null);
                assertEquals("call".equals(kind)?Intent.ACTION_DIAL:Intent.ACTION_SENDTO,outgoing.get().getAction());
                assertEquals("call".equals(kind)?"tel:+12025550100":"smsto:+12025550100",outgoing.get().getDataString());
                if("message".equals(kind))assertEquals("Synthetic tea.",outgoing.get().getStringExtra("sms_body"));
                assertEquals("released",request(PATH+"/"+row.getString("id"),null,token,null,200).getJSONObject("request").getString("state"));
            }
        }finally{i.removeMonitor(block);}
        assertEquals(0,request(PATH+"/pending",null,token,null,200).getJSONArray("requests").length());
        i.runOnMainSync(()->c().getSharedPreferences("miru_prefs",0).edit().putString("miru_auth_token","invalid-synthetic-session").commit());
        await(list::isFinishing);
        JSONObject report=new JSONObject().put("real_voice_routes",true).put("exact_native_review",true).put("selected_contact_entry_cancelled_before_picker",true)
            .put("native_cancel_persisted",true).put("dialer_and_sms_intercepted",true).put("one_time_release_state",true).put("session_change_closed_list",true)
            .put("calls_or_messages_sent",false).put("real_contacts_accessed",false).put("voice_models_or_microphone_used",false).put("separate_loopback_port",15050);
        try(FileOutputStream out=new FileOutputStream(new File(c().getFilesDir(),"voice-phone-report.json"))){out.write(report.toString().getBytes(StandardCharsets.UTF_8));}
    }
}
