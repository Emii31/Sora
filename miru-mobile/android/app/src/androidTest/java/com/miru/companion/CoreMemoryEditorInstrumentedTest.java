package com.miru.companion;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.Intent;
import android.os.SystemClock;
import android.widget.Button;
import android.widget.EditText;
import android.widget.TextView;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;
import java.io.*;
import java.lang.reflect.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import static org.junit.Assert.*;

/** Synthetic phone-local memory only; no voice/model/peer/network setup. */
@RunWith(AndroidJUnit4.class)
public class CoreMemoryEditorInstrumentedTest {
    private static final String BASE="http://127.0.0.1:5001";
    private final ExecutorService executor=Executors.newSingleThreadExecutor();
    private Context context(){
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_memory_test"));
        assertTrue(new File(c.getFilesDir(),"sora-core-memory-test-only").isFile());return c;
    }
    private Class<?> type(String name)throws Exception{return context().getClassLoader().loadClass("com.miru.companion."+name);}
    private Object stat(String owner,String name,Class<?>[] types,Object...args)throws Exception{
        Method m=type(owner).getDeclaredMethod(name,types);m.setAccessible(true);return m.invoke(null,args);
    }
    private Object field(Object o,String name)throws Exception{Field f=o.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(o);}
    private String profile(String name)throws Exception{return (String)stat("MiruProfileStore",name,new Class<?>[]{Context.class},context());}
    private void activate(String origin,String user,String token)throws Exception{
        stat("MiruProfileStore","activateProfile",new Class<?>[]{Context.class,String.class,String.class,String.class,String.class,String.class},context(),"local",origin,user,token,"");
    }
    private JSONObject request(String method,String path,JSONObject body,String token,String secret,int expected)throws Exception{
        HttpURLConnection c=(HttpURLConnection)new URL(BASE+path).openConnection(java.net.Proxy.NO_PROXY);
        try{
            c.setRequestMethod(method);c.setConnectTimeout(5000);c.setReadTimeout(10000);c.setInstanceFollowRedirects(false);
            if(token!=null)c.setRequestProperty("Authorization","Bearer "+token);if(secret!=null)c.setRequestProperty("X-Miru-Client-Secret",secret);
            if(body!=null){c.setDoOutput(true);c.setRequestProperty("Content-Type","application/json");try(OutputStream out=c.getOutputStream()){out.write(body.toString().getBytes(StandardCharsets.UTF_8));}}
            assertEquals(expected,c.getResponseCode());
            try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] b=new byte[2048];int n;while((n=in.read(b))!=-1){assertTrue(out.size()+n<2*1024*1024);out.write(b,0,n);}return new JSONObject(out.toString("UTF-8"));}
        }finally{c.disconnect();}
    }
    private String history(String token)throws Exception{
        HttpURLConnection c=(HttpURLConnection)new URL(BASE+"/api/chat/history").openConnection(java.net.Proxy.NO_PROXY);
        try{c.setRequestProperty("Authorization","Bearer "+token);c.setReadTimeout(5000);assertEquals(200,c.getResponseCode());
            try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] b=new byte[2048];int n;while((n=in.read(b))!=-1)out.write(b,0,n);return out.toString("UTF-8");}}
        finally{c.disconnect();}
    }
    interface Check{boolean ready()throws Exception;}
    private void await(Check check)throws Exception{long end=SystemClock.elapsedRealtime()+20000;while(SystemClock.elapsedRealtime()<end){if(check.ready())return;SystemClock.sleep(100);}fail("Memory editor timed out");}
    private void ui(Runnable action){InstrumentationRegistry.getInstrumentation().runOnMainSync(action);}
    private JSONObject start()throws Exception{
        Class<?> callback=type("MiruPythonRuntime$StartCallback");AtomicBoolean ready=new AtomicBoolean();AtomicBoolean failed=new AtomicBoolean();
        Object handler=java.lang.reflect.Proxy.newProxyInstance(callback.getClassLoader(),new Class<?>[]{callback},(p,m,args)->{if("onReady".equals(m.getName()))ready.set(true);if("onError".equals(m.getName()))failed.set(true);return null;});
        stat("MiruPythonRuntime","start",new Class<?>[]{Context.class,callback},context(),handler);
        long end=SystemClock.elapsedRealtime()+75000;while(!ready.get()&&!failed.get()&&SystemClock.elapsedRealtime()<end)SystemClock.sleep(100);
        assertFalse(failed.get());assertTrue(ready.get());
        JSONObject a=request("POST","/api/client/local/start",new JSONObject(),null,profile("getOrCreateClientSecret"),200);
        activate(BASE,a.getString("user_id"),a.getString("token"));return a;
    }
    private Activity host(){return InstrumentationRegistry.getInstrumentation().startActivitySync(new Intent().setClassName(context(),"com.miru.companion.CoreMemoryTestHostActivity")
            .putExtra("disposable_memory_test",true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));}
    private Object open(Activity a)throws Exception{
        AtomicReference<Object> value=new AtomicReference<>();AtomicReference<Exception> error=new AtomicReference<>();
        ui(()->{try{value.set(stat("SavedCompanionView","showMemory",new Class<?>[]{Activity.class,ExecutorService.class},a,executor));}catch(Exception e){error.set(e);}});
        assertNull(error.get());Object editor=value.get();await(()->field(editor,"human")!=null && ((Button)field(editor,"editHuman")).isEnabled());return editor;
    }
    private AlertDialog dialog(Object e,String name)throws Exception{return (AlertDialog)field(e,name);}
    private void click(Button b){ui(b::performClick);}
    private void edit(Object e,String button)throws Exception{click((Button)field(e,button));await(()->dialog(e,"editDialog").isShowing());}
    private void draft(Object e,String value)throws Exception{EditText input=(EditText)field(e,"draftInput");ui(()->input.setText(value));}
    private void save(Object e)throws Exception{click(dialog(e,"editDialog").getButton(AlertDialog.BUTTON_POSITIVE));}
    private void saved(Object e)throws Exception{await(()->!dialog(e,"editDialog").isShowing() && ((Button)field(e,"editHuman")).isEnabled());}
    private JSONObject blocks(String token)throws Exception{return request("GET","/api/core-memory",null,token,null,200).getJSONObject("blocks");}
    private void patch(String token,String label,String text)throws Exception{
        long revision=blocks(token).getJSONObject(label).getLong("revision");
        request("PATCH","/api/core-memory/"+label,new JSONObject().put("content",text).put("expected_revision",revision),token,null,200);
    }
    private void write(String name,JSONObject value)throws Exception{try(FileOutputStream out=new FileOutputStream(new File(context().getFilesDir(),name))){out.write(value.toString().getBytes(StandardCharsets.UTF_8));out.getFD().sync();}}
    private JSONObject read(String name)throws Exception{return new JSONObject(new String(Files.readAllBytes(new File(context().getFilesDir(),name).toPath()),StandardCharsets.UTF_8));}
    private void seedChat(String token)throws Exception{
        Python py=Python.getInstance();PyObject scope=py.getModule("builtins").callAttr("dict");
        String code="def seed_history(token):\n    import app, auth, storage\n    with app.app.test_request_context('/api/core-memory', headers={'Authorization':'Bearer '+token}):\n        assert auth.check_request() is None\n        storage.write_json(storage.chat_history_path(), [{'role':'user','text':'Synthetic retained conversation','id':'fixture'}])\n";
        py.getModule("builtins").callAttr("exec",code,scope);
        scope.callAttr("get","seed_history").callAttr("__call__",token);
    }
    @Test public void editsConflictsAndExplicitBlockClear()throws Exception{
        JSONObject account=start();String token=account.getString("token");seedChat(token);String before=history(token);
        patch(token,"human","  Original 🌸\n");patch(token,"persona","Keep relationship");
        request("POST","/api/memory/write",new JSONObject().put("path","self/editor-fixture.md").put("content","Keep archive"),token,null,200);
        Activity a=host();Object e=open(a);
        try{
            edit(e,"editHuman");assertEquals("  Original 🌸\n",((EditText)field(e,"draftInput")).getText().toString());
            String exact="  Corrected blue\n🌸  ";draft(e,exact);save(e);saved(e);assertEquals(exact,blocks(token).getJSONObject("human").getString("content"));
            edit(e,"editHuman");String mine="Keep this draft 🌙";draft(e,mine);patch(token,"human","Concurrent save");save(e);
            await(()->((TextView)field(e,"status")).getText().toString().contains("changed"));
            assertEquals(mine,((EditText)field(e,"draftInput")).getText().toString());assertEquals("Concurrent save",blocks(token).getJSONObject("human").getString("content"));
            for(boolean keep:new boolean[]{false,true}){
                click((Button)field(e,"reload"));await(()->dialog(e,"confirmDialog")!=null&&dialog(e,"confirmDialog").isShowing());
                AlertDialog review=dialog(e,"confirmDialog");assertTrue(((TextView)review.findViewById(android.R.id.message)).getText().toString().contains("Concurrent save"));
                click(review.getButton(keep?AlertDialog.BUTTON_POSITIVE:AlertDialog.BUTTON_NEGATIVE));
                assertEquals(mine,((EditText)field(e,"draftInput")).getText().toString());
            }
            save(e);saved(e);assertEquals(mine,blocks(token).getJSONObject("human").getString("content"));
            edit(e,"editPersona");draft(e,"");save(e);await(()->dialog(e,"confirmDialog").isShowing());
            click(dialog(e,"confirmDialog").getButton(AlertDialog.BUTTON_NEGATIVE));assertEquals("Keep relationship",blocks(token).getJSONObject("persona").getString("content"));
            click(dialog(e,"editDialog").getButton(AlertDialog.BUTTON_NEUTRAL));await(()->dialog(e,"confirmDialog").isShowing());
            click(dialog(e,"confirmDialog").getButton(AlertDialog.BUTTON_POSITIVE));saved(e);
            JSONObject expected=blocks(token);assertEquals("",expected.getJSONObject("persona").getString("content"));assertEquals(mine,expected.getJSONObject("human").getString("content"));
            assertEquals("Keep archive",request("GET","/api/memory/read?path=self/editor-fixture.md",null,token,null,200).getString("content"));assertEquals(before,history(token));
            write("memory-editor-state.json",new JSONObject().put("blocks",expected).put("history",before).put("pid",android.os.Process.myPid()));
            write("memory-editor-report.json",new JSONObject().put("exact_unicode_edit_saved",true).put("stale_save_refused_draft_kept",true)
                .put("latest_review_cancel_keeps_draft",true).put("explicit_rebase_then_save",true).put("empty_save_requires_clear_confirmation",true)
                .put("clear_cancel_preserves_memory",true).put("clear_only_selected_block",true).put("conversation_and_archive_unchanged",true));
        }finally{ui(()->closeEditor(e));ui(a::finish);executor.shutdownNow();}
    }
    private void closeEditor(Object e){try{e.getClass().getMethod("close").invoke(e);}catch(Exception ignored){}}
    @Test public void failedSaveRetainsDraftAndAccountChangeClosesView()throws Exception{
        JSONObject account=start();String token=account.getString("token");Activity a=host();
        ServerSocket server=new ServerSocket();server.bind(new InetSocketAddress("127.0.0.1",0));server.setSoTimeout(1000);AtomicBoolean stop=new AtomicBoolean();
        Thread responder=new Thread(()->{while(!stop.get()){
            try(Socket socket=server.accept()){
                InputStream in=socket.getInputStream();ByteArrayOutputStream header=new ByteArrayOutputStream();int value;
                while((value=in.read())!=-1&&header.size()<16384){header.write(value);String s=header.toString("US-ASCII");if(s.endsWith("\r\n\r\n"))break;}
                String request=header.toString("US-ASCII");boolean get=request.startsWith("GET /api/core-memory ");
                String body=get?"{\"ok\":true,\"blocks\":{\"human\":{\"content\":\"Server copy\",\"revision\":0,\"limit\":5000},\"persona\":{\"content\":\"Relationship\",\"revision\":0,\"limit\":5000}}}":"{\"ok\":false}";
                byte[] bytes=body.getBytes(StandardCharsets.UTF_8);OutputStream out=socket.getOutputStream();
                out.write(("HTTP/1.1 "+(get?"200 OK":"500 Error")+"\r\nContent-Type: application/json\r\nContent-Length: "+bytes.length+"\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));out.write(bytes);out.flush();
            }catch(Exception ignored){}
        }});responder.start();Object e=null;
        try{
            activate("http://127.0.0.1:"+server.getLocalPort(),"synthetic-error-account","synthetic-memory-token");e=open(a);Object editor=e;
            edit(editor,"editHuman");String draft="Keep failed draft 🌸";draft(editor,draft);save(editor);
            await(()->((TextView)field(editor,"status")).getText().toString().contains("could not be confirmed"));
            assertEquals(draft,((EditText)field(editor,"draftInput")).getText().toString());
            activate(BASE,account.getString("user_id"),token);await(()->!dialog(editor,"viewDialog").isShowing());
            JSONObject report=read("memory-editor-report.json");report.put("failed_request_keeps_draft",true).put("account_change_closes_private_view",true);write("memory-editor-report.json",report);
        }finally{
            activate(BASE,account.getString("user_id"),token);if(e!=null){Object editor=e;ui(()->closeEditor(editor));}
            stop.set(true);server.close();responder.join(2000);ui(a::finish);executor.shutdownNow();
        }
    }
    @Test public void correctedMemorySurvivesProcessRestart()throws Exception{
        JSONObject expected=read("memory-editor-state.json");assertNotEquals(expected.getInt("pid"),android.os.Process.myPid());
        JSONObject account=start();String token=account.getString("token");assertEquals(expected.getJSONObject("blocks").toString(),blocks(token).toString());assertEquals(expected.getString("history"),history(token));
        Activity a=host();Object e=open(a);
        try{
            assertEquals(expected.getJSONObject("blocks").getJSONObject("human").getString("content"),field(field(e,"human"),"content"));
            assertEquals("",field(field(e,"persona"),"content"));
            JSONObject report=read("memory-editor-report.json");report.put("corrected_and_cleared_memory_survives_restart",true).put("real_owner_data_accessed",false);write("memory-editor-report.json",report);
        }finally{ui(()->closeEditor(e));ui(a::finish);executor.shutdownNow();}
    }
}
