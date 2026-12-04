package com.miru.companion;

import android.Manifest;
import android.content.Context;
import android.content.pm.PackageManager;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.*;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.vosk.*;
import static org.junit.Assert.*;

/** Explicit temporary local replay only; never captures, plays or logs speech. */
@RunWith(AndroidJUnit4.class)
public final class PrivateWakeComparisonInstrumentedTest {
    @Test public void compareConsentedPrivateClip() throws Exception {
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_private_wake_comparison"));
        assertTrue(new File(c.getFilesDir(),"sora-private-wake-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        File clip=new File(c.getFilesDir(),"wake-private.pcm");
        byte[] raw=Files.readAllBytes(clip.toPath());assertTrue(raw.length>=4800 && raw.length<=320000);assertEquals(0,raw.length%2);
        File root=VoskForegroundWake.prepareModel(c,()->true);
        JSONArray report=new JSONArray();
        String grammar=new JSONArray(Arrays.asList("hey sore uh","hey saw ra","hey so ra","hey sarah","hey sorry","hey sore","hey sir","hey there","hello there","[unk]")).toString();
        Set<String> matches=new HashSet<>(Arrays.asList("hey sore uh","hey saw ra","hey so ra"));
        LibVosk.vosk_set_log_level(-1);
        try(Model model=new Model(root.getAbsolutePath())){
            for(boolean padded:new boolean[]{false,true}){
                byte[] pcm=padded?Arrays.copyOf(raw,raw.length+64000):raw;
                int production=0,accepted=0,rejected=0,partialTargets=0;
                try(VoskForegroundWake.Engine engine=new VoskForegroundWake.Engine(root);Recognizer decoder=new Recognizer(model,16000,grammar)){
                    for(int pos=0;pos<pcm.length;pos+=5120){
                        byte[] frame=Arrays.copyOfRange(pcm,pos,Math.min(pos+5120,pcm.length));
                        if(engine.wake(frame,frame.length))production++;
                        if(decoder.acceptWaveForm(frame,frame.length)){
                            String text=new JSONObject(decoder.getResult()).optString("text","");
                            if(matches.contains(text))accepted++;else if(!text.isEmpty())rejected++;
                        }else if(matches.contains(new JSONObject(decoder.getPartialResult()).optString("partial","")))partialTargets++;
                    }
                }
                report.put(new JSONObject().put("added_silence",padded).put("production_wakes",production)
                    .put("accepted_endpoints",accepted).put("rejected_endpoints",rejected).put("matching_partial_frames",partialTargets));
            }
        }finally{assertTrue(clip.delete());}
        JSONObject result=new JSONObject().put("variants",report).put("audio_seconds",raw.length/32000.0)
            .put("real_microphone_opened",false).put("private_phone_clip_deleted",true).put("transcripts_or_audio_in_report",false);
        try(FileOutputStream out=new FileOutputStream(new File(c.getFilesDir(),"private-wake-report.json"))){out.write(result.toString().getBytes(StandardCharsets.UTF_8));}
    }
}
