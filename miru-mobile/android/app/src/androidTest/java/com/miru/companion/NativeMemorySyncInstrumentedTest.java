package com.miru.companion;

import android.content.Context;
import android.os.SystemClock;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;
import java.io.*;
import java.lang.reflect.*;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicReference;
import static org.junit.Assert.*;

/** Actual native adapter with synthetic peer only. No Activity or voice work. */
@RunWith(AndroidJUnit4.class)
public class NativeMemorySyncInstrumentedTest {
    private static final String BASE="http://127.0.0.1:5001";
    private Context context() {
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_native_sync_test"));
        assertTrue(new File(c.getFilesDir(),"sora-native-sync-test-only").isFile());return c;
    }
    private Class<?> type(String name)throws Exception{return context().getClassLoader().loadClass("com.miru.companion."+name);}
    private Object stat(String owner,String method,Class<?>[] types,Object...args)throws Exception {
        Method m=type(owner).getDeclaredMethod(method,types);m.setAccessible(true);return m.invoke(null,args);
    }
    private Object call(Object object,String name,Class<?>[] types,Object...args)throws Exception {
        return object.getClass().getMethod(name,types).invoke(object,args);
    }
    private String profile(String method)throws Exception {
        return (String)stat("MiruProfileStore",method,new Class<?>[]{Context.class},context());
    }
    private JSONObject local(String method,String path,JSONObject data,String token,String secret,int expected)throws Exception {
        HttpURLConnection c=(HttpURLConnection)new URL(BASE+path).openConnection();
        try {
            c.setRequestMethod(method);c.setConnectTimeout(5000);c.setReadTimeout(15000);c.setInstanceFollowRedirects(false);
            if(token!=null)c.setRequestProperty("Authorization","Bearer "+token);
            if(secret!=null)c.setRequestProperty("X-Miru-Client-Secret",secret);
            if(data!=null){c.setRequestProperty("Content-Type","application/json");c.setDoOutput(true);
                try(OutputStream out=c.getOutputStream()){out.write(data.toString().getBytes(StandardCharsets.UTF_8));}}
            assertEquals("Unexpected local response: "+path,expected,c.getResponseCode());
            if(expected==204)return new JSONObject();
            try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] buffer=new byte[4096];int n;while((n=in.read(buffer))!=-1){assertTrue(out.size()+n<2*1024*1024);out.write(buffer,0,n);}
                return new JSONObject(out.toString("UTF-8"));}
        }finally{c.disconnect();}
    }
    private String start()throws Exception {
        Class<?> callback=type("MiruPythonRuntime$StartCallback");AtomicBoolean ready=new AtomicBoolean();AtomicReference<String> error=new AtomicReference<>();
        Object handler=Proxy.newProxyInstance(callback.getClassLoader(),new Class<?>[]{callback},(proxy,method,args)->{
            if("onReady".equals(method.getName()))ready.set(true);
            if("onError".equals(method.getName()))error.set("Embedded runtime startup failed");
            return null;
        });
        stat("MiruPythonRuntime","start",new Class<?>[]{Context.class,callback},context(),handler);
        long end=SystemClock.elapsedRealtime()+75000;
        while(!ready.get() && error.get()==null && SystemClock.elapsedRealtime()<end)SystemClock.sleep(150);
        assertNull(error.get());assertTrue("Embedded runtime unavailable",ready.get());
        JSONObject account=local("POST","/api/client/local/start",new JSONObject(),null,profile("getOrCreateClientSecret"),200);
        stat("MiruProfileStore","activateProfile",new Class<?>[]{Context.class,String.class,String.class,String.class,String.class,String.class},
            context(),"local",BASE,account.getString("user_id"),account.getString("token"),"");
        return account.getString("token");
    }
    private JSONObject read(String name)throws Exception {
        return new JSONObject(new String(Files.readAllBytes(new File(context().getFilesDir(),name).toPath()),StandardCharsets.UTF_8));
    }
    private void write(String name,JSONObject data)throws Exception {
        try(FileOutputStream out=new FileOutputStream(new File(context().getFilesDir(),name))){out.write(data.toString().getBytes(StandardCharsets.UTF_8));out.getFD().sync();}
    }
    private Object adapter()throws Exception {
        return type("PhoneMemorySync").getConstructor(Context.class,String.class).newInstance(context(),profile("activeProfileKey"));
    }
    private JSONObject sync(Object a,String datasets)throws Exception {return (JSONObject)call(a,"syncOnce",new Class<?>[]{String.class},datasets);}
    private void rejected(Object a,String method,Class<?>[] types,Object...args)throws Exception {
        try{call(a,method,types,args);fail("Operation should have been refused: "+method);}
        catch(InvocationTargetException expected){assertNotNull(expected.getCause());}
    }
    @Test public void initializeIndependentReplica()throws Exception {
        String token=start();JSONObject identity=local("GET","/api/memory-sync/identity",null,token,null,200);
        assertEquals(0,identity.getJSONArray("peers").length());
        write("native-sync-identity.json",new JSONObject().put("replica_id",identity.getString("replica_id")));
    }
    @Test public void enrollAndSynchronizeFourDatasets()throws Exception {
        String token=start();JSONObject fixture=read("native-sync-fixture.json");Object a=adapter();
        try {
            Class<?>[] types={String.class,String.class,String.class,String.class,String.class};
            Object[] args={fixture.getJSONObject("invitation").toString(),fixture.getString("origin"),fixture.getString("ca_pem"),
                fixture.getString("ca_sha256"),"Synthetic native Motorola"};
            args[3]=new String(new char[64]).replace('\0','0');rejected(a,"enroll",types,args);
            assertNull(call(a,"load",new Class<?>[0]));args[3]=fixture.getString("ca_sha256");
            JSONObject result=(JSONObject)call(a,"enroll",types,args);
            assertTrue(result.getBoolean("ok"));assertEquals(4,result.getJSONArray("datasets").length());
            JSONObject stored=new JSONObject((String)call(a,"load",new Class<?>[0]));assertEquals("ready",stored.getString("phase"));
            JSONObject block=local("GET","/api/core-memory",null,token,null,200).getJSONObject("blocks").getJSONObject("human");
            local("PATCH","/api/core-memory/human",new JSONObject().put("content","Synthetic native phone preference")
                    .put("expected_revision",block.getLong("revision")),token,null,200);
            local("POST","/api/notes",new JSONObject().put("title","Synthetic phone note").put("content","Synthetic phone note"),token,null,201);
            result=sync(a,"[\"core\",\"notes\",\"archive\",\"journals\"]");
            assertTrue(result.getBoolean("ok"));assertEquals(4,result.getJSONObject("datasets").length());
            assertEquals(7,local("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            assertEquals("Synthetic archival project",local("GET","/api/memory/read?path=projects/qualify/main.md",null,token,null,200).getString("content"));
            assertEquals("Synthetic journal",local("GET","/api/journal/2026-11-29",null,token,null,200).getString("title"));
            rejected(a,"syncOnce",new Class<?>[]{String.class},"[\"contacts\"]");
            String originalProfile=profile("activeProfileKey");
            context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).edit().putString("active_profile_key","synthetic-other").commit();
            try{rejected(a,"syncOnce",new Class<?>[]{String.class},"[\"notes\"]");}
            finally{context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).edit().putString("active_profile_key",originalProfile).commit();}
            context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).edit().putString("miru_auth_token","synthetic-replaced-token").commit();
            try{rejected(a,"resume",new Class<?>[0]);}
            finally{context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).edit().putString("miru_auth_token",token).commit();}
            AtomicBoolean uiRefused=new AtomicBoolean();
            InstrumentationRegistry.getInstrumentation().runOnMainSync(()->{
                try{call(a,"syncOnce",new Class<?>[]{String.class},"[\"notes\"]");}
                catch(Exception expected){uiRefused.set(true);}});
            assertTrue(uiRefused.get());
            write("native-sync-state.json",new JSONObject().put("pid",android.os.Process.myPid()).put("remote_replica_id",stored.getJSONObject("profile").getString("remote_replica_id")));
            write("native-sync-qualification.json",new JSONObject().put("wrong_fingerprint_refused",true).put("actual_native_enrollment",true)
                .put("four_dataset_transfer",true).put("archive_and_journal_read_back",true).put("profile_and_token_change_refused",true)
                .put("ui_thread_refused",true).put("ungranted_dataset_refused",true));
        }finally{call(a,"close",new Class<?>[0]);}
    }
    @Test public void resumeAndReconnectAfterProcessRestart()throws Exception {
        JSONObject state=read("native-sync-state.json");assertNotEquals(state.getInt("pid"),android.os.Process.myPid());
        String token=start();Object a=adapter();
        try {
            assertTrue(((JSONObject)call(a,"resume",new Class<?>[0])).getBoolean("ok"));
            assertEquals(7,local("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            local("POST","/api/notes",new JSONObject().put("title","Synthetic phone reconnect").put("content","Synthetic reconnect note"),token,null,201);
            assertTrue(sync(a,"[\"notes\"]").getBoolean("ok"));
            assertEquals(8,local("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            JSONObject report=read("native-sync-qualification.json");report.put("encrypted_profile_resume_after_restart",true).put("explicit_reconnect_transfers_new_note",true);
            write("native-sync-qualification.json",report);
        }finally{call(a,"close",new Class<?>[0]);}
    }
    @Test public void revokedPeerAndRemovedTrustRefused()throws Exception {
        String token=start();Object a=adapter();
        try {
            try{sync(a,"[\"notes\"]");fail("Revoked remote credential accepted");}
            catch(InvocationTargetException expected){
                String message=expected.getCause().getMessage();
                assertTrue(message.contains("HTTP 401") || message.contains("HTTP 403"));
            }
            String peer=read("native-sync-state.json").getString("remote_replica_id");
            local("DELETE","/api/memory-sync/peers/"+peer,null,token,null,204);
            try{sync(a,"[\"notes\"]");fail("Removed trust accepted");}
            catch(InvocationTargetException expected){assertTrue(expected.getCause().getMessage().contains("Peer approval was removed"));}
            JSONObject forgotten=(JSONObject)call(a,"forgetLocalProfile",new Class<?>[0]);
            assertTrue(forgotten.getBoolean("ok"));assertFalse(forgotten.getBoolean("remote_credential_revoked"));
            assertNull(call(a,"load",new Class<?>[0]));
            assertEquals(8,local("GET","/api/notes",null,token,null,200).getJSONArray("notes").length());
            JSONObject report=read("native-sync-qualification.json");report.put("revoked_remote_credential_refused",true)
                .put("removed_local_trust_refused",true).put("explicit_local_profile_forget",true).put("real_memory_accessed",false);
            write("native-sync-qualification.json",report);
        }finally{call(a,"close",new Class<?>[0]);}
    }
}
