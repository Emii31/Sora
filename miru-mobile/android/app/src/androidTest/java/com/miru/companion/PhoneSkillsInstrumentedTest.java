package com.miru.companion;

import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.os.SystemClock;
import android.util.AtomicFile;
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
import java.util.UUID;
import java.util.ArrayList;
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
    private Object invocation(Object review,String text,String id)throws Exception{
        Constructor<?> ctor=type("SkillInvocation").getDeclaredConstructor(type("SkillReview"),String.class,String.class);ctor.setAccessible(true);return ctor.newInstance(review,text,id);
    }
    private Object store(Object client)throws Exception{
        Constructor<?> ctor=type("SkillInvocationStore").getDeclaredConstructor(Context.class,type("LocalPhoneActionClient"));ctor.setAccessible(true);return ctor.newInstance(context(),client);
    }
    private Object client()throws Exception{
        String profile=(String)stat("MiruProfileStore","activeProfileKey",new Class<?>[]{Context.class},context());
        return stat("LocalPhoneActionClient","current",new Class<?>[]{Context.class,String.class},context(),profile);
    }
    @Test public void prepareRunForRestart()throws Exception{
        String token=bootstrap().getString("token");Context c=context();Object client=client();
        try{
            JSONObject proposal=request("POST","/api/skill-proposals",new JSONObject().put("schema_version",1).put("skill_id","synthetic-run")
                .put("name","Synthetic run").put("description","Synthetic execution fixture").put("capability","notes.checklist")
                .put("settings",new JSONObject().put("heading","Packing").put("title","Synthetic run note")),token,null,201);
            Class<?> review=type("SkillReview"),inv=type("SkillInvocation");
            Object value=stat("LocalPhoneActionClient","skillReview",new Class<?>[]{JSONObject.class},proposal);
            Object approved=call(client,"approveSkill",new Class<?>[]{review},value);
            String id=UUID.randomUUID().toString();Object run=invocation(approved,"  Tea 🌸\r\nCharger\n",id),saved=store(client);
            JSONObject preview=(JSONObject)call(client,"previewSkillInput",new Class<?>[]{inv},run);
            assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            call(saved,"prepare",new Class<?>[]{inv},run);
            Object restored=call(store(client),"load",new Class<?>[]{});assertEquals(id,field(field(restored,"invocation"),"requestId"));
            Object other=invocation(approved,"Different text",UUID.randomUUID().toString());
            try{call(saved,"prepare",new Class<?>[]{inv},other);fail("Pending run overwritten");}catch(InvocationTargetException conflict){assertTrue(conflict.getCause() instanceof IOException);}
            JSONObject result=(JSONObject)call(client,"runSkill",new Class<?>[]{inv,String.class,String.class},run,preview.getString("markdown"),preview.getString("input_sha256"));
            assertEquals("created",result.getString("outcome"));String note=result.getString("note_id");
            request("PUT","/api/notes/"+note,new JSONObject().put("title","Owner edits").put("content","Keep owner edits").put("revision",1),token,null,200);
            // Simulate a lost acknowledgement and an interrupted local write before process death.
            assertNull(field(call(saved,"load",new Class<?>[]{}),"receipt"));
            AtomicFile disk=(AtomicFile)field(saved,"file");try(FileOutputStream out=disk.startWrite()){out.write("interrupted".getBytes(StandardCharsets.UTF_8));out.getFD().sync();}
            JSONObject state=new JSONObject().put("pid",android.os.Process.myPid()).put("request_id",id).put("note_id",note);
            Files.write(new File(c.getFilesDir(),"skill-run-restart-state.json").toPath(),state.toString().getBytes(StandardCharsets.UTF_8));
        }finally{call(client,"close",new Class<?>[]{});}
    }
    @Test public void afterProcessRestartReplaysWithoutDuplicate()throws Exception{
        String token=bootstrap().getString("token");Context c=context();Object client=client();
        try{
            JSONObject state=new JSONObject(new String(Files.readAllBytes(new File(c.getFilesDir(),"skill-run-restart-state.json").toPath()),StandardCharsets.UTF_8));
            assertNotEquals(state.getInt("pid"),android.os.Process.myPid());
            Object saved=store(client),record=call(saved,"load",new Class<?>[]{}),run=field(record,"invocation");Class<?> inv=type("SkillInvocation"),review=type("SkillReview");
            assertEquals(state.getString("request_id"),field(run,"requestId"));assertEquals("  Tea 🌸\r\nCharger\n",field(run,"input"));assertNull(field(record,"receipt"));
            Object approved=field(run,"review");JSONObject preview=(JSONObject)call(client,"previewSkillInput",new Class<?>[]{inv},run);
            JSONObject result=(JSONObject)call(client,"runSkill",new Class<?>[]{inv,String.class,String.class},run,preview.getString("markdown"),preview.getString("input_sha256"));
            assertEquals("existing_note",result.getString("outcome"));assertTrue(result.getBoolean("replayed"));assertEquals(state.getString("note_id"),result.getString("note_id"));
            JSONArray notes=request("GET","/api/notes",null,token,null,200).getJSONArray("notes");assertEquals(1,notes.length());
            assertEquals("Keep owner edits",request("GET","/api/notes/"+state.getString("note_id"),null,token,null,200).getString("content"));
            call(saved,"complete",new Class<?>[]{inv,JSONObject.class},run,result);
            assertEquals("existing_note",((JSONObject)field(call(store(client),"load",new Class<?>[]{}),"receipt")).getString("outcome"));
            call(client,"setSkillControl",new Class<?>[]{review,long.class,boolean.class},approved,0L,false);
            try{call(client,"runSkill",new Class<?>[]{inv,String.class,String.class},run,preview.getString("markdown"),preview.getString("input_sha256"));fail("Disabled replay accepted");}
            catch(InvocationTargetException denied){assertEquals(409,field(denied.getCause(),"status"));}
            call(client,"setSkillControl",new Class<?>[]{review,long.class,boolean.class},approved,1L,true);
            HttpURLConnection deletion=(HttpURLConnection)new URL(BASE+"/api/notes/"+state.getString("note_id")+"?revision=2").openConnection(java.net.Proxy.NO_PROXY);
            try{deletion.setRequestMethod("DELETE");deletion.setRequestProperty("Authorization","Bearer "+token);deletion.setReadTimeout(5000);assertEquals(204,deletion.getResponseCode());}finally{deletion.disconnect();}
            JSONObject deleted=(JSONObject)call(client,"runSkill",new Class<?>[]{inv,String.class,String.class},run,preview.getString("markdown"),preview.getString("input_sha256"));
            assertEquals("note_deleted",deleted.getString("outcome"));call(saved,"complete",new Class<?>[]{inv,JSONObject.class},run,deleted);
            assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            try{call(saved,"discard",new Class<?>[]{String.class},UUID.randomUUID().toString());fail("Different run discarded");}catch(InvocationTargetException conflict){assertTrue(conflict.getCause() instanceof IOException);}
            c.getSharedPreferences("miru_prefs",0).edit().putString("miru_auth_token","invalidated-synthetic-run").commit();
            try{call(saved,"load",new Class<?>[]{});fail("Old profile input exposed");}catch(InvocationTargetException denied){assertTrue(denied.getCause() instanceof IOException);}
            JSONObject report=new JSONObject().put("exact_input_preview_no_note_effect",true).put("saved_before_execution",true).put("different_pending_run_refused",true)
                .put("actual_process_restart",true).put("interrupted_atomic_write_recovered",true).put("same_uuid_replayed_once",true)
                .put("owner_edits_preserved",true).put("completed_receipt_persisted",true).put("disabled_replay_refused",true)
                .put("deleted_note_not_recreated",true).put("different_discard_refused",true).put("account_change_blocks_saved_input",true)
                .put("real_owner_data_accessed",false).put("microphone_used",false).put("speaker_used",false);
            Files.write(new File(c.getFilesDir(),"skills-execution-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
        }finally{call(client,"close",new Class<?>[]{});}
    }
    @Test public void clientTemplateCreationAndTextRunWithoutForeground()throws Exception{
        String token=bootstrap().getString("token");Context c=context();Object client=client();
        try{
            Class<?> template=type("SkillTemplate"),review=type("SkillReview"),inv=type("SkillInvocation");
            Constructor<?> ctor=template.getDeclaredConstructor(String.class,String.class,String.class,String.class,boolean.class);ctor.setAccessible(true);
            Object draft=ctor.newInstance("synthetic-template","  Synthetic packing  ","  Travel  ","Ignored note title",false);
            Object first=call(client,"submitSkill",new Class<?>[]{template},draft);assertEquals("pending",field(first,"status"));assertEquals(1L,field(first,"version"));
            Object repeated=call(client,"submitSkill",new Class<?>[]{template},draft);assertEquals(field(first,"digest"),field(repeated,"digest"));assertEquals(1L,field(repeated,"version"));
            try{invocation(first,"Tea",UUID.randomUUID().toString());fail("Pending run accepted");}catch(InvocationTargetException denied){assertTrue(denied.getCause() instanceof IllegalArgumentException);}
            Object changed=ctor.newInstance("synthetic-template","Synthetic packing","Updated heading","",false);
            Object second=call(client,"submitSkill",new Class<?>[]{template},changed);assertEquals(2L,field(second,"version"));assertEquals("pending",field(second,"status"));
            assertEquals("Travel",request("GET","/api/skill-proposals/synthetic-template/1",null,token,null,200).getJSONObject("settings").getString("heading"));
            assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            Object approved=call(client,"approveSkill",new Class<?>[]{review},second);
            Object run=invocation(approved,"Charger\nTea",UUID.randomUUID().toString()),saved=store(client);
            JSONObject preview=(JSONObject)call(client,"previewSkillInput",new Class<?>[]{inv},run);assertEquals(0,preview.getJSONArray("side_effects").length());
            call(saved,"prepare",new Class<?>[]{inv},run);
            JSONObject result=(JSONObject)call(client,"runSkill",new Class<?>[]{inv,String.class,String.class},run,preview.getString("markdown"),preview.getString("input_sha256"));
            assertEquals("text",result.getString("kind"));assertFalse(result.has("note_id"));assertFalse(result.has("request_id"));
            call(saved,"complete",new Class<?>[]{inv,JSONObject.class},run,result);
            assertEquals("text",((JSONObject)field(call(store(client),"load",new Class<?>[]{}),"receipt")).getString("kind"));
            Object noteDraft=ctor.newInstance("synthetic-note-template","Note template","","Reusable note",true);
            Object note=call(client,"submitSkill",new Class<?>[]{template},noteDraft);
            assertEquals("pending",field(note,"status"));assertEquals("notes.checklist",field(note,"capability"));assertEquals("Reusable note",field(note,"title"));
            assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            c.getSharedPreferences("miru_prefs",0).edit().putString("miru_auth_token","invalidated-template-session").commit();
            try{call(client,"submitSkill",new Class<?>[]{template},noteDraft);fail("Ended session submitted");}catch(InvocationTargetException denied){assertTrue(denied.getCause() instanceof IOException);}
            JSONObject report=new JSONObject().put("creation_pending_only",true).put("same_id_repeat_idempotent",true).put("changed_template_new_immutable_version",true)
                .put("pending_run_refused",true).put("explicit_approval_required",true).put("text_preview_has_no_note_effect",true)
                .put("text_run_saves_no_note",true).put("text_receipt_persisted",true).put("note_template_pending_without_note",true)
                .put("account_change_prevents_creation",true).put("real_owner_data_accessed",false).put("microphone_used",false).put("speaker_used",false);
            Files.write(new File(c.getFilesDir(),"skills-creation-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
        }finally{call(client,"close",new Class<?>[]{});}
    }
    private JSONObject spoken(String token,String text)throws Exception {
        JSONObject result=request("POST","/api/chat",new JSONObject().put("text",text).put("turn_complete",true).put("voice_reply",true),token,null,200);
        assertTrue(result.getBoolean("voice_task"));assertEquals("skill_command",result.getString("kind"));
        HttpURLConnection c=(HttpURLConnection)new URL(BASE+"/api/chat/history").openConnection(java.net.Proxy.NO_PROXY);
        try{
            c.setRequestProperty("Authorization","Bearer "+token);c.setReadTimeout(5000);assertEquals(200,c.getResponseCode());
            try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1){assertTrue(out.size()+n<1048576);out.write(b,0,n);}
                JSONArray history=new JSONArray(out.toString("UTF-8"));int found=0;
                for(int i=0;i<history.length();i++){
                    JSONObject row=history.getJSONObject(i);
                    if((result.getString("msg_id")+"_reply").equals(row.optString("id"))){found++;assertEquals(result.getString("reply"),row.getString("text"));}
                }assertEquals(1,found);
            }
        }finally{c.disconnect();}
        return result;
    }
    @Test public void completedSpokenSkillPreparationWithoutAudio()throws Exception{
        String token=bootstrap().getString("token");Context c=context();
        JSONObject first=spoken(token,"Create a note checklist skill called Shopping.");assertEquals(200,first.getInt("task_status"));
        JSONObject proposal=first.getJSONObject("proposal");assertEquals("pending",proposal.getString("status"));assertEquals("Shopping",proposal.getJSONObject("settings").getString("title"));
        JSONObject repeated=spoken(token,"Create a note checklist skill called Shopping");assertFalse(repeated.getBoolean("created"));
        assertEquals(proposal.getString("digest"),repeated.getJSONObject("proposal").getString("digest"));
        assertEquals(1,request("GET","/api/skill-proposals",null,token,null,200).getJSONArray("proposals").length());
        JSONObject listing=spoken(token,"Show my skills.");assertTrue(listing.getString("reply").contains("Shopping (pending)"));
        JSONObject blocked=spoken(token,"Run my skill Shopping");assertEquals(400,blocked.getInt("task_status"));
        assertEquals("pending",request("GET","/api/skill-proposals/"+proposal.getString("skill_id")+"/1",null,token,null,200).getString("status"));
        assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
        JSONObject report=new JSONObject().put("completed_voice_route_without_audio",true).put("pending_only_preparation",true)
            .put("same_spoken_request_deduplicated",true).put("listing_reports_pending",true).put("voice_run_refused",true)
            .put("exact_reply_persisted_for_bridge",true).put("no_note_or_approval_effect",true)
            .put("real_owner_data_accessed",false).put("microphone_used",false).put("speaker_used",false);
        Files.write(new File(c.getFilesDir(),"skills-spoken-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
    }
    private void edits(View root,ArrayList<EditText> out){
        if(root instanceof EditText)out.add((EditText)root);
        if(root instanceof ViewGroup)for(int n=0;n<((ViewGroup)root).getChildCount();n++)edits(((ViewGroup)root).getChildAt(n),out);
    }
    private CheckBox checkbox(View root){
        if(root instanceof CheckBox)return (CheckBox)root;
        if(root instanceof ViewGroup)for(int n=0;n<((ViewGroup)root).getChildCount();n++){CheckBox b=checkbox(((ViewGroup)root).getChildAt(n));if(b!=null)return b;}
        return null;
    }
    @Test public void foregroundCreationPreviewRunAndReceiptResume()throws Exception{
        String token=bootstrap().getString("token");Context c=context();
        Activity a=i.startActivitySync(new Intent().setClassName(c,"com.miru.companion.PhoneSkillsActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        AtomicReference<Activity> current=new AtomicReference<>(a);
        try{
            ui(()->a.getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON));
            click(a,"New checklist skill");await(()->field(a,"templateDialog")!=null && ((AlertDialog)field(a,"templateDialog")).isShowing());
            AlertDialog template=(AlertDialog)field(a,"templateDialog");
            ui(()->{
                ArrayList<EditText> fields=new ArrayList<>();edits(template.getWindow().getDecorView(),fields);assertEquals(3,fields.size());
                fields.get(0).setText("Synthetic UI packing");fields.get(1).setText("UI items");
                CheckBox note=checkbox(template.getWindow().getDecorView());assertNotNull(note);assertFalse(note.isChecked());note.performClick();
                fields.get(2).setText("Synthetic UI note");template.getButton(AlertDialog.BUTTON_POSITIVE).performClick();
            });
            await(()->button(a,"Approve this version")!=null && button(a,"Approve this version").isEnabled());
            assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            click(a,"Approve this version");confirm(a,true);click(a,"Run with my input");
            await(()->field(a,"inputDialog")!=null && ((AlertDialog)field(a,"inputDialog")).isShowing());
            AlertDialog input=(AlertDialog)field(a,"inputDialog");
            ui(()->{ArrayList<EditText> fields=new ArrayList<>();edits(input.getWindow().getDecorView(),fields);assertEquals(1,fields.size());fields.get(0).setText("Tea\nCharger");input.getButton(AlertDialog.BUTTON_POSITIVE).performClick();});
            confirm(a,false);assertEquals(0,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            assertNull(call(field(a,"runs"),"load",new Class<?>[]{}));
            ui(()->input.getButton(AlertDialog.BUTTON_POSITIVE).performClick());confirm(a,true);
            await(()->button(a,"Start another run")!=null && button(a,"Start another run").isEnabled());
            JSONArray notes=request("GET","/api/notes",null,token,null,200).getJSONArray("notes");assertEquals(1,notes.length());assertEquals("Synthetic UI note",notes.getJSONObject(0).getString("title"));
            ui(a::finish);i.waitForIdleSync();
            final Activity resumed=i.startActivitySync(new Intent().setClassName(c,"com.miru.companion.PhoneSkillsActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
            current.set(resumed);ui(()->resumed.getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON));
            click(resumed,"Review saved run");click(resumed,"Start another run");confirm(resumed,true);await(()->button(resumed,"New checklist skill")!=null && button(resumed,"New checklist skill").isEnabled());
            assertEquals(1,request("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            JSONObject report=new JSONObject(new String(Files.readAllBytes(new File(c.getFilesDir(),"skills-review-report.json").toPath()),StandardCharsets.UTF_8));
            report.remove("no_skill_execution");report.put("review_did_not_execute_skill",true).put("foreground_template_created_pending",true)
                .put("foreground_input_cancel_no_effect",true).put("foreground_reviewed_run_saved_note",true)
                .put("foreground_saved_run_reopened",true).put("foreground_local_forget_keeps_note",true);
            Files.write(new File(c.getFilesDir(),"skills-review-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
        }finally{ui(current.get()::finish);}
    }
}
