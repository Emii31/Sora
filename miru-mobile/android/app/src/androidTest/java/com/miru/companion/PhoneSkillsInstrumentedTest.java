package com.miru.companion;

import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.os.SystemClock;
import android.view.*;
import android.widget.*;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.io.*;
import java.lang.reflect.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

/** Only a fresh marker-guarded app and synthetic local account/proposal. */
@RunWith(AndroidJUnit4.class)
public final class PhoneSkillsInstrumentedTest {
    private final Instrumentation i=InstrumentationRegistry.getInstrumentation();
    private static final String BASE="http://127.0.0.1:5001",PATH="/api/skill-proposals/synthetic-packing";
    private Context context(){
        Context c=i.getTargetContext();assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_skills_test"));
        assertTrue(new File(c.getFilesDir(),"sora-skills-review-test-only").isFile());
        assertFalse(new File(c.getFilesDir(),"debug-voice/qwen.gguf").exists());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission("android.permission.RECORD_AUDIO"));return c;
    }
    private Class<?> type(String name)throws Exception{return context().getClassLoader().loadClass("com.miru.companion."+name);}
    private Object stat(String owner,String name,Class<?>[] types,Object... args)throws Exception{
        Method m=type(owner).getDeclaredMethod(name,types);m.setAccessible(true);return m.invoke(null,args);
    }
    private Object field(Object owner,String name)throws Exception{Field f=owner.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(owner);}
    private Object call(Object owner,String name,Class<?>[] types,Object... args)throws Exception{
        Method m=owner.getClass().getDeclaredMethod(name,types);m.setAccessible(true);return m.invoke(owner,args);
    }
    private JSONObject request(String method,String path,JSONObject body,String token,String secret,int expected)throws Exception{
        HttpURLConnection c=(HttpURLConnection)new URL(BASE+path).openConnection(java.net.Proxy.NO_PROXY);
        try{
            c.setRequestMethod(method);c.setConnectTimeout(5000);c.setReadTimeout(10000);c.setInstanceFollowRedirects(false);
            if(token!=null)c.setRequestProperty("Authorization","Bearer "+token);
            if(secret!=null)c.setRequestProperty("X-Miru-Client-Secret",secret);
            if(body!=null){c.setDoOutput(true);c.setRequestProperty("Content-Type","application/json");try(OutputStream out=c.getOutputStream()){out.write(body.toString().getBytes(StandardCharsets.UTF_8));}}
            assertEquals(expected,c.getResponseCode());
            try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1){assertTrue(out.size()+n<1048576);out.write(b,0,n);}return new JSONObject(out.toString("UTF-8"));}
        }finally{c.disconnect();}
    }
    interface Check{boolean done()throws Exception;}
    private void await(Check check)throws Exception{long end=SystemClock.elapsedRealtime()+25000;while(SystemClock.elapsedRealtime()<end){if(check.done())return;SystemClock.sleep(100);}fail("Skill review timed out");}
    private void ui(Runnable r){i.runOnMainSync(r);}
    private Button find(View root,String name){
        if(root instanceof Button && name.contentEquals(((Button)root).getText()))return (Button)root;
        if(root instanceof ViewGroup)for(int n=0;n<((ViewGroup)root).getChildCount();n++){Button b=find(((ViewGroup)root).getChildAt(n),name);if(b!=null)return b;}
        return null;
    }
    private Button button(Activity a,String name){AtomicReference<Button> result=new AtomicReference<>();ui(()->result.set(find(a.getWindow().getDecorView(),name)));return result.get();}
    private void click(Activity a,String name)throws Exception{
        try{await(()->button(a,name)!=null && button(a,name).isEnabled());}
        catch(AssertionError failure){
            AtomicReference<String> state=new AtomicReference<>();
            ui(()->{try{state.set("status="+((TextView)field(a,"status")).getText()+"; foreground="+field(a,"foreground")
                +"; busy="+field(a,"busy")+"; backendReady="+field(a,"backendReady")+"; lastFailure="+field(a,"lastFailure")+"; finishing="+a.isFinishing());}
                catch(Exception e){state.set("Diagnostic state unavailable");}});
            throw new AssertionError("Missing control "+name+"; "+state.get(),failure);
        }
        Button target=button(a,name);ui(target::performClick);
    }
    private void confirm(Activity a,boolean yes)throws Exception{
        await(()->field(a,"confirmation")!=null && ((AlertDialog)field(a,"confirmation")).isShowing());
        ui(()->{try{((AlertDialog)field(a,"confirmation")).getButton(yes?AlertDialog.BUTTON_POSITIVE:AlertDialog.BUTTON_NEGATIVE).performClick();}catch(Exception e){throw new RuntimeException(e);}});
    }
    private JSONObject bootstrap()throws Exception{
        Context c=context();Class<?> callback=type("MiruPythonRuntime$StartCallback");AtomicBoolean ready=new AtomicBoolean(),failed=new AtomicBoolean();
        Object cb=java.lang.reflect.Proxy.newProxyInstance(callback.getClassLoader(),new Class<?>[]{callback},(p,m,a)->{if("onReady".equals(m.getName()))ready.set(true);if("onError".equals(m.getName()))failed.set(true);return null;});
        stat("MiruPythonRuntime","start",new Class<?>[]{Context.class,callback},c,cb);
        long end=SystemClock.elapsedRealtime()+75000;while(!ready.get() && !failed.get() && SystemClock.elapsedRealtime()<end)SystemClock.sleep(100);
        assertTrue(ready.get());assertFalse(failed.get());
        String secret=(String)stat("MiruProfileStore","getOrCreateClientSecret",new Class<?>[]{Context.class},c);
        JSONObject account=request("POST","/api/client/local/start",new JSONObject(),null,secret,200);String token=account.getString("token");
        stat("MiruProfileStore","activateProfile",new Class<?>[]{Context.class,String.class,String.class,String.class,String.class,String.class},c,"local",BASE,account.getString("user_id"),token,"");
        return account;
    }
    @Test public void reviewPreviewApprovalSelectionAndSessionRefusal()throws Exception{
        JSONObject account=bootstrap();Context c=context();String token=account.getString("token");
        JSONObject proposed=new JSONObject().put("schema_version",1).put("skill_id","synthetic-packing").put("name","Synthetic packing")
            .put("description","Format synthetic packing items").put("capability","notes.checklist")
            .put("settings",new JSONObject().put("heading","Packing").put("title","Synthetic packing note"));
        JSONObject proposal=request("POST","/api/skill-proposals",proposed,token,null,201);
        Activity a=i.startActivitySync(new Intent().setClassName(c,"com.miru.companion.PhoneSkillsActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        try{
            click(a,"Synthetic packing · v1 · pending");click(a,"Preview sample (no changes)");
            await(()->field(a,"previewDialog")!=null && ((AlertDialog)field(a,"previewDialog")).isShowing());
            ui(()->{try{((AlertDialog)field(a,"previewDialog")).dismiss();}catch(Exception e){throw new RuntimeException(e);}});
            assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            click(a,"Approve this version");confirm(a,false);
            assertEquals("pending",request("GET",PATH+"/1",null,token,null,200).getString("status"));
            click(a,"Approve this version");confirm(a,true);await(()->button(a,"Select this approved version")!=null && button(a,"Select this approved version").isEnabled());
            assertEquals("approved",request("GET",PATH+"/1",null,token,null,200).getString("status"));
            click(a,"Select this approved version");confirm(a,true);await(()->"selected".equals(request("GET",PATH+"/control",null,token,null,200).getString("mode")));
            click(a,"Reload this version");click(a,"Select this approved version");confirm(a,true);
            await(()->button(a,"Disable skill")!=null && button(a,"Disable skill").isEnabled());
            assertEquals(1,request("GET",PATH+"/control",null,token,null,200).getInt("revision"));
            click(a,"Disable skill");confirm(a,false);assertEquals("selected",request("GET",PATH+"/control",null,token,null,200).getString("mode"));
            click(a,"Disable skill");confirm(a,true);await(()->"disabled".equals(request("GET",PATH+"/control",null,token,null,200).getString("mode")));
            click(a,"Reload this version");
            await(()->button(a,"Disable skill")!=null && button(a,"Disable skill").isEnabled());
            JSONObject selected=new JSONObject().put("mode","selected").put("revision",2).put("confirm",true).put("version",1).put("digest",proposal.getString("digest"));
            request("PUT",PATH+"/control",selected,token,null,200);
            click(a,"Disable skill");confirm(a,true);
            await(()->((TextView)field(a,"status")).getText().toString().contains("changed"));
            assertEquals("selected",request("GET",PATH+"/control",null,token,null,200).getString("mode"));
            assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            ui(()->c.getSharedPreferences("miru_prefs",0).edit().putString("miru_auth_token","invalidated-synthetic-session").commit());
            await(a::isFinishing);
            JSONObject report=new JSONObject().put("sample_preview_has_no_note_effect",true).put("cancel_does_not_approve",true)
                .put("exact_version_approval",true).put("selection_and_idempotent_retry",true).put("cancel_does_not_disable",true)
                .put("explicit_disable",true).put("stale_revision_refused",true).put("account_change_closes_view",true)
                .put("no_skill_execution",true).put("real_owner_data_accessed",false).put("microphone_used",false).put("speaker_used",false);
            Files.write(new File(c.getFilesDir(),"skills-review-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
        }finally{ui(a::finish);}
    }
    @Test public void clientReviewWithoutForeground()throws Exception{
        JSONObject account=bootstrap();Context c=context();String token=account.getString("token");
        JSONObject proposed=new JSONObject().put("schema_version",1).put("skill_id","synthetic-client").put("name","Synthetic client checklist")
            .put("description","Synthetic client qualification").put("capability","notes.checklist")
            .put("settings",new JSONObject().put("heading","Packing").put("title","Synthetic checklist"));
        JSONObject proposal=request("POST","/api/skill-proposals",proposed,token,null,201);
        String profile=(String)stat("MiruProfileStore","activeProfileKey",new Class<?>[]{Context.class},c);
        Object client=stat("LocalPhoneActionClient","current",new Class<?>[]{Context.class,String.class},c,profile);
        Class<?> review=type("SkillReview");Object value=stat("LocalPhoneActionClient","skillReview",new Class<?>[]{JSONObject.class},proposal);
        try{
            JSONObject preview=(JSONObject)call(client,"previewSkill",new Class<?>[]{review},value);assertTrue(preview.getBoolean("synthetic"));
            assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            Object approved=call(client,"approveSkill",new Class<?>[]{review},value);assertEquals("approved",field(approved,"status"));
            JSONObject selected=(JSONObject)call(client,"setSkillControl",new Class<?>[]{review,long.class,boolean.class},approved,0L,true);
            assertEquals("selected",selected.getString("mode"));assertEquals(1,selected.getInt("revision"));
            JSONObject replay=(JSONObject)call(client,"setSkillControl",new Class<?>[]{review,long.class,boolean.class},approved,0L,true);
            assertEquals(1,replay.getInt("revision"));
            JSONObject disabled=(JSONObject)call(client,"setSkillControl",new Class<?>[]{review,long.class,boolean.class},approved,1L,false);
            assertEquals("disabled",disabled.getString("mode"));assertEquals(2,disabled.getInt("revision"));
            try{call(client,"setSkillControl",new Class<?>[]{review,long.class,boolean.class},approved,1L,true);fail("Stale mutation accepted");}
            catch(InvocationTargetException stale){assertEquals(409,field(stale.getCause(),"status"));}
            Constructor<?> constructor=review.getDeclaredConstructor(String.class,long.class,String.class,String.class,String.class,String.class,String.class,String.class,String.class);constructor.setAccessible(true);
            Object changed=constructor.newInstance("synthetic-client",1L,"0".repeat(64),"Synthetic client checklist","Synthetic client qualification","notes.checklist","Packing","Synthetic checklist","pending");
            try{call(client,"approveSkill",new Class<?>[]{review},changed);fail("Changed digest accepted");}
            catch(InvocationTargetException mismatch){assertTrue(mismatch.getCause() instanceof IOException);}
            c.getSharedPreferences("miru_prefs",0).edit().putString("miru_auth_token","invalidated-synthetic-client").commit();
            assertEquals(false,call(client,"active",new Class<?>[]{}));
            try{call(client,"previewSkill",new Class<?>[]{review},approved);fail("Ended session accepted");}
            catch(InvocationTargetException ended){assertTrue(ended.getCause() instanceof IOException);}
            assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            JSONObject report=new JSONObject().put("sample_preview_has_no_note_effect",true).put("exact_version_approval",true)
                .put("selection_and_idempotent_retry",true).put("explicit_disable",true).put("stale_revision_refused",true)
                .put("account_session_refused",true).put("digest_mismatch_refused",true).put("no_skill_execution",true)
                .put("real_owner_data_accessed",false).put("microphone_used",false).put("speaker_used",false);
            Files.write(new File(c.getFilesDir(),"skills-client-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
        }finally{call(client,"close",new Class<?>[]{});}
    }
}
