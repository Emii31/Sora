package com.miru.companion;

import android.Manifest;
import android.content.Context;
import android.content.pm.PackageManager;
import android.os.Debug;
import android.os.SystemClock;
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
import org.vosk.Model;
import org.vosk.Recognizer;
import org.vosk.LibVosk;
import static org.junit.Assert.*;

/** No capture/utterance inference: restricted synthetic-stream wake evaluation. */
@RunWith(AndroidJUnit4.class)
public final class OfflineWakeInstrumentedTest {
    private static final Set<String> MATCHES=new HashSet<>(Arrays.asList("hey sore uh","hey saw ra","hey so ra"));
    private static final String GRAMMAR=new JSONArray(Arrays.asList("hey sore uh","hey saw ra","hey so ra","hey sarah","hey sorry","hey sore","hey sir","hey there","hello there","[unk]")).toString();
    private String hash(File f)throws Exception{
        MessageDigest h=MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(f)){byte[] b=new byte[32768];int n;while((n=in.read(b))!=-1)h.update(b,0,n);}
        StringBuilder s=new StringBuilder();for(byte b:h.digest())s.append(String.format(java.util.Locale.ROOT,"%02x",b&255));return s.toString();
    }
    private boolean wake(String json)throws Exception{
        String text=new JSONObject(json).optString("text","").trim().toLowerCase(java.util.Locale.ROOT).replaceAll("\\s+"," ");
        return MATCHES.contains(text);
    }
    @Test public void syntheticWakeAndNegativesWithoutMicrophone()throws Exception{
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_wake_component"));
        assertTrue(new File(c.getFilesDir(),"sora-wake-component-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        assertFalse(new File(c.getFilesDir(),"debug-voice").exists());
        File root=new File(c.getFilesDir(),"wake-probe");
        JSONObject manifest=new JSONObject(new String(Files.readAllBytes(new File(root,"manifest.json").toPath()),StandardCharsets.UTF_8));
        assertEquals(GRAMMAR,manifest.getJSONArray("grammar").toString());
        Set<String> declared=new HashSet<>();JSONArray matches=manifest.getJSONArray("wake_matches");
        for(int n=0;n<matches.length();n++)declared.add(matches.getString(n));assertEquals(MATCHES,declared);
        JSONObject files=manifest.getJSONObject("files");
        for(Iterator<String> keys=files.keys();keys.hasNext();){
            String name=keys.next();assertTrue(name.matches("[A-Za-z0-9_./-]+"));assertFalse(name.contains(".."));
            File path=new File(root,name);assertTrue(path.isFile());assertEquals(files.getString(name),hash(path));
        }
        LibVosk.vosk_set_log_level(-1);
        long before=Debug.getPss();long loadStart=SystemClock.elapsedRealtime();
        JSONArray results=new JSONArray();double audioSeconds=0;long wallMs=0,cpuMs=0;
        long withModel,loadMs;
        try(Model model=new Model(new File(root,"model").getAbsolutePath());Recognizer decoder=new Recognizer(model,16000,GRAMMAR)){
            loadMs=SystemClock.elapsedRealtime()-loadStart;withModel=Debug.getPss();
            JSONArray cases=manifest.getJSONArray("cases");
            for(int n=0;n<cases.length();n++){
                JSONObject value=cases.getJSONObject(n);String name=value.getString("file");
                assertTrue(name.matches("cases/[a-z0-9_-]+\\.pcm"));
                byte[] pcm=Files.readAllBytes(new File(root,name).toPath());assertEquals(0,pcm.length%2);assertTrue(pcm.length<=32000*60);
                decoder.reset();int detected=0;long start=SystemClock.elapsedRealtime(),cpu=android.os.Process.getElapsedCpuTime();
                // Natural endpoint decisions, no finalResult flush between chunks.
                for(int offset=0;offset<pcm.length;offset+=5120){
                    byte[] chunk=Arrays.copyOfRange(pcm,offset,Math.min(offset+5120,pcm.length));
                    if(decoder.acceptWaveForm(chunk,chunk.length) && wake(decoder.getResult()))detected++;
                }
                if(wake(decoder.getFinalResult()))detected++;
                long elapsed=SystemClock.elapsedRealtime()-start,used=android.os.Process.getElapsedCpuTime()-cpu;
                results.put(new JSONObject().put("case",value.getString("id")).put("expected",value.getInt("expected"))
                    .put("detected",detected).put("wall_ms",elapsed).put("cpu_ms",used).put("audio_seconds",pcm.length/32000.0));
                wallMs+=elapsed;cpuMs+=used;audioSeconds+=pcm.length/32000.0;
            }
        }
        JSONObject report=new JSONObject().put("model_load_ms",loadMs).put("pss_before_kib",before).put("pss_with_model_kib",withModel)
            .put("pss_delta_kib",withModel-before).put("decode_wall_ms",wallMs).put("decode_cpu_ms",cpuMs).put("audio_seconds",audioSeconds)
            .put("wall_realtime_factor",wallMs/(audioSeconds*1000)).put("cases",results)
            .put("microphone_permission_granted",false).put("real_audio_recorded",false).put("voice_or_owner_data_accessed",false)
            .put("continuous_real_wake_or_battery_proven",false);
        boolean matched=true;for(int n=0;n<results.length();n++){JSONObject r=results.getJSONObject(n);matched&=r.getInt("expected")==r.getInt("detected");}
        report.put("all_expected_results_matched",matched);
        try(FileOutputStream out=new FileOutputStream(new File(c.getFilesDir(),"wake-component-report.json"))){out.write(report.toString().getBytes(StandardCharsets.UTF_8));}
        assertTrue("Synthetic wake results differ; inspect bounded report",matched);
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
    }
}
