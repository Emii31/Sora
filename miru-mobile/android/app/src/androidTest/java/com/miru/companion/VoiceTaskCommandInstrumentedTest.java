package com.miru.companion;

import android.content.Context;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

/** Real embedded routes with synthetic data on a separate loopback port. */
@RunWith(AndroidJUnit4.class)
public class VoiceTaskCommandInstrumentedTest {
    private static final String BASE="http://127.0.0.1:15047";
    private JSONObject request(String path,JSONObject body,String token,String secret)throws Exception{
        String raw=read(path,body,token,secret);return new JSONObject(raw);
    }
    private String read(String path,JSONObject body,String token,String secret)throws Exception{
        HttpURLConnection c=(HttpURLConnection)new URL(BASE+path).openConnection(Proxy.NO_PROXY);
        try{
            c.setRequestMethod(body==null?"GET":"POST");c.setConnectTimeout(5000);c.setReadTimeout(15000);c.setInstanceFollowRedirects(false);
            if(token!=null)c.setRequestProperty("Authorization","Bearer "+token);
            if(secret!=null)c.setRequestProperty("X-Miru-Client-Secret",secret);
            if(body!=null){c.setDoOutput(true);c.setRequestProperty("Content-Type","application/json");try(OutputStream o=c.getOutputStream()){o.write(body.toString().getBytes(StandardCharsets.UTF_8));}}
            assertEquals(200,c.getResponseCode());
            try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] b=new byte[2048];int n;while((n=in.read(b))!=-1){assertTrue(out.size()+n<1024*1024);out.write(b,0,n);}return out.toString("UTF-8");}
        }finally{c.disconnect();}
    }
    private JSONObject voice(String text,String token)throws Exception{
        JSONObject r=request("/api/chat",new JSONObject().put("text",text).put("turn_complete",true).put("voice_reply",true),token,null);
        assertTrue(r.getBoolean("voice_task"));String id=r.getString("msg_id")+"_reply";
        JSONArray history=new JSONArray(read("/api/chat/history",null,token,null));int found=0;
        for(int i=0;i<history.length();i++){JSONObject m=history.getJSONObject(i);if(id.equals(m.getString("id"))){
            assertEquals("assistant",m.getString("role"));assertEquals(r.getString("reply"),m.getString("text"));found++;}}
        assertEquals(1,found);return r;
    }
    @Test public void realEmbeddedTaskResultsMatchVoiceBridge()throws Exception{
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_voice_tasks"));
        assertTrue(new File(c.getFilesDir(),"sora-voice-tasks-test-only").isFile());
        if(!Python.isStarted())Python.start(new AndroidPlatform(c));
        String secret=UUID.randomUUID().toString();
        Python.getInstance().getModule("miru_android_runtime").callAttr("start",c.getFilesDir().getAbsolutePath(),15047,secret);
        JSONObject account=request("/api/client/local/start",new JSONObject(),null,secret);String token=account.getString("token");
        JSONObject note=voice("/note add Synthetic tea\nRemember green tea.",token);assertEquals(200,note.getInt("task_status"));
        JSONObject read=voice("/note read "+note.getJSONObject("note").getString("id"),token);
        assertTrue(read.getString("reply").contains("Remember green tea."));
        JSONObject invalid=voice("/note add Missing body",token);assertEquals(400,invalid.getInt("task_status"));
        assertEquals(invalid.getString("error"),invalid.getString("task_reply"));assertTrue(invalid.getBoolean("spoken_preview"));
        assertTrue(invalid.getString("reply").startsWith("I couldn't complete that task."));
        assertEquals(200,voice("/reminder timezone Asia/Dhaka",token).getInt("task_status"));
        JSONObject reminder=voice("Remind me tomorrow at 9 AM to drink tea",token);
        assertEquals(200,reminder.getInt("task_status"));assertEquals("drink tea",reminder.getJSONObject("reminder").getString("title"));
        assertEquals(1,request("/api/reminders",null,token,null).getJSONArray("reminders").length());
        JSONObject spoken=voice("Save a note titled Shopping saying Buy green tea.",token);
        assertEquals(200,spoken.getInt("task_status"));
        assertEquals("Shopping: Buy green tea.",voice("Read my note titled shopping.",token).getString("reply"));
        assertTrue(voice("Show my notes.",token).getString("reply").contains("Shopping"));
        assertEquals(200,voice("Set my reminder timezone to asia dhaka.",token).getInt("task_status"));
        assertEquals(200,voice("Remind me in two minutes to drink tea",token).getInt("task_status"));
        int before=request("/api/notes",null,token,null).getJSONArray("notes").length();
        JSONObject unclear=voice("say we note title t time say by green t",token);
        assertEquals(400,unclear.getInt("task_status"));assertTrue(unclear.getString("reply").contains("haven't saved anything"));
        assertEquals(400,voice("7.Out title shopping saying buy guarantee",token).getInt("task_status"));
        assertEquals(before,request("/api/notes",null,token,null).getJSONArray("notes").length());
        assertEquals(200,voice("Read my note, title shopping",token).getInt("task_status"));
        JSONObject duplicate=voice("Cancel my reminder titled drink tea",token);
        assertEquals(409,duplicate.getInt("task_status"));
        JSONArray schedules=request("/api/reminders",null,token,null).getJSONArray("reminders");
        for(int n=0;n<schedules.length();n++)assertEquals("scheduled",schedules.getJSONObject(n).getString("state"));
        assertEquals(200,voice("Remind me tomorrow at 10 AM to synthetic packing.",token).getInt("task_status"));
        JSONObject listed=voice("Show my reminders",token);
        assertTrue(listed.getString("reply").contains("pending reminders"));
        assertEquals(3,listed.getJSONArray("reminders").length());
        assertTrue(listed.getJSONArray("reminders").toString().contains("synthetic packing"));
        JSONObject byTitle=voice("Read my reminder titled synthetic packing",token);assertEquals(200,byTitle.getInt("task_status"));
        JSONObject cancelled=voice("Cancel my reminder titled synthetic packing",token);
        assertEquals(200,cancelled.getInt("task_status"));assertEquals("cancelled",cancelled.getJSONObject("reminder").getString("state"));
        JSONObject repeat=voice("Cancel my reminder titled synthetic packing",token);
        assertEquals(cancelled.getJSONObject("reminder").getLong("revision"),repeat.getJSONObject("reminder").getLong("revision"));
        JSONObject report=new JSONObject().put("real_android_embedded_routes",true).put("exact_bridge_reply_ids",true)
            .put("note_saved_and_read",true).put("task_validation_error_preserved",true).put("natural_reminder_saved",true)
            .put("spoken_note_phrases",true).put("spoken_timezone_and_relative_reminder",true)
            .put("ambiguous_note_dictation_not_executed",true)
            .put("note_field_punctuation_supported",true)
            .put("spoken_reminder_list_read_cancel",true).put("duplicate_reminder_cancellation_refused",true)
            .put("repeated_title_cancel_idempotent",true).put("saved_title_asr_punctuation_supported",true)
            .put("separate_loopback_port",15047).put("microphone_or_voice_model_used",false).put("real_owner_data_accessed",false);
        try(FileOutputStream out=new FileOutputStream(new File(c.getFilesDir(),"voice-task-report.json"))){out.write(report.toString().getBytes(StandardCharsets.UTF_8));}
    }
}
