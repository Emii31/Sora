package com.miru.companion;

import android.Manifest;
import android.content.Context;
import android.content.pm.PackageManager;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.*;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

/** Exercises the actual foreground decoder without granting or opening a microphone. */
@RunWith(AndroidJUnit4.class)
public final class ForegroundWakeRuntimeInstrumentedTest {
    @Test public void syntheticProductionDecoderAndModelGuard() throws Exception {
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_wake_runtime"));
        assertTrue(new File(c.getFilesDir(),"sora-wake-runtime-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        assertFalse(new File(c.getFilesDir(),"debug-voice").exists());
        File installed=new File(c.getFilesDir(),"foreground-wake");
        assertFalse(installed.exists());
        try {VoskForegroundWake.prepareModel(c,()->false);fail("Disabled extraction allowed");}
        catch(IOException expected){}
        assertFalse(installed.exists());
        // A real driver with an otherwise valid synthetic account must refuse
        // before model extraction when Android has not granted the microphone.
        Class<?> profiles=Class.forName("com.miru.companion.MiruProfileStore");
        java.lang.reflect.Method activate=profiles.getDeclaredMethod("activateProfile",Context.class,String.class,String.class,String.class,String.class,String.class);
        activate.setAccessible(true);activate.invoke(null,c,"local","http://127.0.0.1:15053","synthetic-wake-owner","synthetic-wake-token","");
        Class<?> listenerType=Class.forName("com.miru.companion.ForegroundWakeInput$Listener");
        java.util.concurrent.CountDownLatch refused=new java.util.concurrent.CountDownLatch(1);
        Object listener=java.lang.reflect.Proxy.newProxyInstance(listenerType.getClassLoader(),new Class<?>[]{listenerType},(proxy,method,args)->{
            if(method.getName().equals("active"))return true;
            if(method.getName().equals("failed"))refused.countDown();
            if(method.getName().equals("wake")||method.getName().equals("clip"))fail("Denied microphone produced audio");
            return null;
        });
        VoskForegroundWake driver=VoskForegroundWake.class.getConstructor(Context.class,listenerType).newInstance(c,listener);
        assertTrue("Microphone refusal callback missing",refused.await(10,java.util.concurrent.TimeUnit.SECONDS));
        driver.close();driver.resume();assertFalse(driver.active());assertFalse(installed.exists());
        File model=VoskForegroundWake.prepareModel(c,()->true);
        assertEquals(model,VoskForegroundWake.prepareModel(c,()->true));
        File root=new File(c.getFilesDir(),"wake-probe");
        JSONObject manifest=new JSONObject(new String(Files.readAllBytes(new File(root,"manifest.json").toPath()),StandardCharsets.UTF_8));
        JSONArray results=new JSONArray();
        VoskForegroundWake.Engine engine=new VoskForegroundWake.Engine(model);
        try {
            JSONArray cases=manifest.getJSONArray("cases");
            for(int i=0;i<cases.length();i++){
                JSONObject value=cases.getJSONObject(i);String name=value.getString("file");
                assertTrue(name.matches("cases/[a-z0-9_-]+\\.pcm"));
                byte[] pcm=Files.readAllBytes(new File(root,name).toPath());
                byte[] hash=MessageDigest.getInstance("SHA-256").digest(pcm);StringBuilder hex=new StringBuilder();
                for(byte b:hash)hex.append(String.format(Locale.ROOT,"%02x",b&255));
                assertEquals(manifest.getJSONObject("files").getString(name),hex.toString());
                engine.resetWake();int count=0;
                for(int offset=0;offset<pcm.length;offset+=5120){
                    byte[] frame=Arrays.copyOfRange(pcm,offset,Math.min(offset+5120,pcm.length));
                    if(engine.wake(frame,frame.length))count++;
                }
                results.put(new JSONObject().put("case",value.getString("id")).put("detected",count).put("expected",value.getInt("expected")));
                assertEquals(value.getString("id"),value.getInt("expected"),count);
            }
            engine.resetCommand();byte[] silence=new byte[5120];
            for(int i=0;i<40;i++)assertFalse(engine.command(silence,silence.length));
            assertFalse(engine.heardSpeech());
            engine.resetCommand();boolean endpoint=false;
            JSONObject spoken=cases.getJSONObject(0);
            byte[] pcm=Files.readAllBytes(new File(root,spoken.getString("file")).toPath());
            for(int offset=0;offset<pcm.length;offset+=5120){
                byte[] frame=Arrays.copyOfRange(pcm,offset,Math.min(offset+5120,pcm.length));
                endpoint|=engine.command(frame,frame.length);
            }
            assertTrue("Speech endpoint required",endpoint);assertTrue(engine.heardSpeech());
            try {engine.wake(new byte[3],3);fail("Odd PCM accepted");}catch(IllegalArgumentException expected){}
        } finally {engine.close();engine.close();}
        try {engine.resetWake();fail("Closed decoder reused");}catch(IllegalStateException expected){}
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        JSONObject report=new JSONObject().put("cases",results).put("all_expected_results_matched",true)
            .put("microphone_permission_granted",false).put("real_audio_recorded",false)
            .put("command_endpoint_and_silence_verified",true).put("disabled_extraction_refused",true)
            .put("denied_microphone_driver_refused",true);
        try(FileOutputStream out=new FileOutputStream(new File(c.getFilesDir(),"wake-runtime-report.json"))){out.write(report.toString().getBytes(StandardCharsets.UTF_8));}
    }
}
