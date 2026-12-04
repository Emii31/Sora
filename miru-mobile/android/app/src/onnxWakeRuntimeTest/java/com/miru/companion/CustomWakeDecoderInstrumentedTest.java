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
import java.util.concurrent.atomic.AtomicBoolean;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public final class CustomWakeDecoderInstrumentedTest {
    private static String sha(byte[] bytes)throws Exception{
        StringBuilder out=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(bytes))out.append(String.format(Locale.ROOT,"%02x",b&255));return out.toString();
    }
    private static int replay(CustomWakeDecoder decoder,byte[] pcm)throws Exception{
        int wakes=0;for(int offset=0;offset<pcm.length;offset+=5120){byte[] frame=Arrays.copyOfRange(pcm,offset,Math.min(offset+5120,pcm.length));if(decoder.accept(frame,frame.length))wakes++;}return wakes;
    }
    @Test public void acceptedClassifierAdapterIsBoundedAndInvalidates()throws Exception{
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_custom_wake"));
        assertTrue(new File(c.getFilesDir(),"sora-custom-wake-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        assertFalse(new File(c.getFilesDir(),"debug-voice").exists());
        assertFalse(new File(c.getFilesDir(),"custom-wake").exists());
        try{CustomWakeDecoder.prepareModel(c,()->false);fail("Disabled installer ran");}catch(IOException expected){}
        assertFalse(new File(c.getFilesDir(),"custom-wake").exists());
        AtomicBoolean active=new AtomicBoolean(true);JSONArray results=new JSONArray();
        File fixtures=new File(c.getFilesDir(),"onnx-wake-probe");
        JSONObject manifest=new JSONObject(new String(Files.readAllBytes(new File(fixtures,"manifest.json").toPath()),StandardCharsets.UTF_8));
        assertTrue(manifest.getBoolean("synthetic_only"));
        CustomWakeDecoder decoder=new CustomWakeDecoder(c,active::get);
        try{
            JSONArray cases=manifest.getJSONArray("cases");
            for(int i=0;i<cases.length();i++){
                JSONObject value=cases.getJSONObject(i);String id=value.getString("id");assertTrue(id.matches("[a-z0-9_]+"));
                String name=value.getString("file");assertTrue(name.matches("cases/[a-z0-9_]+\\.pcm"));
                byte[] pcm=Files.readAllBytes(new File(fixtures,name).toPath());assertEquals(0,pcm.length%2);assertTrue(pcm.length<=32000*60);
                assertEquals(manifest.getJSONObject("files").getJSONObject(name).getString("sha256"),sha(pcm));
                byte[] golden=Files.readAllBytes(new File(fixtures,"golden/"+id+".f32").toPath());
                assertEquals(manifest.getJSONObject("files").getJSONObject("golden/"+id+".f32").getString("sha256"),sha(golden));
                boolean expected=false;for(float score:OnnxWakePipeline.floats(golden))expected|=score>=.3f;
                decoder.reset();int count=replay(decoder,pcm);assertEquals(id,expected?1:0,count);
                if(expected)assertEquals("Latch must prevent duplicate turn",0,replay(decoder,pcm));
                results.put(new JSONObject().put("case",id).put("expected_latched_wakes",expected?1:0).put("actual_latched_wakes",count));
            }
            decoder.reset();assertFalse(decoder.accept(new byte[4],4));decoder.reset();
            byte[] positive=Files.readAllBytes(new File(fixtures,"cases/wake_us.pcm").toPath());assertEquals(1,replay(decoder,positive));
            try{decoder.accept(new byte[3],3);fail("Odd PCM accepted");}catch(IllegalArgumentException expected){}
            active.set(false);try{decoder.accept(new byte[2560],2560);fail("Revoked scope accepted");}catch(IOException expected){}
        }finally{decoder.close();decoder.close();}
        active.set(true);try{decoder.reset();fail("Closed decoder reopened");}catch(IllegalStateException expected){}
        File model=CustomWakeDecoder.prepareModel(c,()->true);File warm=new File(model,"warm_features.f32");
        byte[] original=Files.readAllBytes(warm.toPath()),broken=original.clone();broken[0]^=1;Files.write(warm.toPath(),broken);
        assertEquals(model,CustomWakeDecoder.prepareModel(c,()->true));assertArrayEquals(original,Files.readAllBytes(warm.toPath()));
        JSONObject report=new JSONObject().put("cases",results).put("golden_threshold_adapter_matched",true)
            .put("duplicate_turn_latch_verified",true).put("reset_and_scope_invalidation_verified",true)
            .put("disabled_install_and_checksum_repair_verified",true).put("microphone_opened",false)
            .put("personal_audio_used",false).put("model_threshold",.3).put("near_phrase_activation_limitation_preserved",true);
        try(FileOutputStream out=new FileOutputStream(new File(c.getFilesDir(),"custom-wake-adapter-report.json"))){out.write(report.toString().getBytes(StandardCharsets.UTF_8));}
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
    }
}
