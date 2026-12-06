package com.miru.companion;

import android.content.Context;
import android.content.pm.PackageManager;
import androidx.test.platform.app.InstrumentationRegistry;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.*;
import java.util.concurrent.*;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

/** Generated fixtures only. No microphone, playback, account, task or chat access. */
@RunWith(AndroidJUnit4.class)
public final class PublicSpeechWindowInstrumentedTest {
    private String words(String text) { return text.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]+"," ").trim(); }
    private int errors(String expected,String actual) {
        String a=words(expected),b=words(actual);
        String[] left=a.isEmpty()?new String[0]:a.split(" "),right=b.isEmpty()?new String[0]:b.split(" ");
        int[][] d=new int[left.length+1][right.length+1];
        for(int i=0;i<=left.length;i++)d[i][0]=i;
        for(int j=0;j<=right.length;j++)d[0][j]=j;
        for(int i=1;i<=left.length;i++)for(int j=1;j<=right.length;j++)
            d[i][j]=Math.min(d[i-1][j]+1,Math.min(d[i][j-1]+1,d[i-1][j-1]+(left[i-1].equals(right[j-1])?0:1)));
        return d[left.length][right.length];
    }
    @Test public void compareGeneratedQuestionsAndNegationsWithoutRecording() throws Exception {
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_public_asr_only"));
        boolean productionCandidate="1".equals(InstrumentationRegistry.getArguments().getString("sora_production_asr_candidate"));
        assertTrue(new File(c.getFilesDir(),"sora-voice-level-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission("android.permission.INTERNET"));
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission("android.permission.RECORD_AUDIO"));
        assertFalse(new File(c.getFilesDir(),"consented-question.pcm").exists());
        JSONObject corpus=new JSONObject(new String(Files.readAllBytes(new File(c.getFilesDir(),"public-window-fixtures.json").toPath()),StandardCharsets.UTF_8));
        assertTrue(corpus.getBoolean("synthetic_only"));
        JSONArray cases=corpus.getJSONArray("cases");assertTrue(cases.length()>=20 && cases.length()<=40);
        File libs=new File(c.getApplicationInfo().nativeLibraryDir),preparedFile=new File(c.getFilesDir(),"public-prepared.pcm");
        Process process=null;ScheduledExecutorService timer=Executors.newSingleThreadScheduledExecutor();
        try {
            ProcessBuilder builder=new ProcessBuilder(new File(libs,"libvoice_exec.so").getPath(),new File(libs,productionCandidate?"libvoice_asr.so":"libvoice_asr_experiment.so").getPath(),"whisper.bin").directory(c.getFilesDir());
            builder.environment().put("LD_LIBRARY_PATH",libs.getPath());
            builder.redirectError(new File(c.getFilesDir(),"public-asr-worker.log"));
            process=builder.start();final Process child=process;timer.schedule(()->child.destroyForcibly(),360,TimeUnit.SECONDS);
            try(BufferedReader reader=new BufferedReader(new InputStreamReader(process.getInputStream(),StandardCharsets.UTF_8));
                BufferedWriter writer=new BufferedWriter(new OutputStreamWriter(process.getOutputStream(),StandardCharsets.UTF_8))) {
                assertTrue(new JSONObject(reader.readLine()).getBoolean("ready"));
                File warm=new File(c.getFilesDir(),"favorite-color.pcm");
                for(int floor:(productionCandidate?new int[]{256}:new int[]{512,256})) {
                    writer.write(new JSONObject().put("file",warm.getName()).put("start",0).put("count",warm.length()/2).put("context_floor",floor).toString());writer.newLine();writer.flush();
                    assertEquals("my favorite color is blue",words(new JSONObject(reader.readLine()).getString("transcript")));
                }
                JSONArray results=new JSONArray();
                for(int i=0;i<cases.length();i++) {
                    JSONObject row=cases.getJSONObject(i);String name=row.getString("file");assertTrue(name.matches("window-public-[0-9]+\\.pcm"));
                    byte[] raw=Files.readAllBytes(new File(c.getFilesDir(),name).toPath());
                    SpeechInputLeveler.Result prepared=SpeechInputLeveler.prepare(raw);Files.write(preparedFile.toPath(),prepared.pcm);
                    JSONObject result=new JSONObject().put("id",row.getString("id")).put("input_seconds",raw.length/32000.0)
                        .put("prepared_seconds",prepared.pcm.length/32000.0).put("gain",prepared.gain)
                        .put("original_voiced_frames",prepared.originalVoiced).put("prepared_voiced_frames",prepared.preparedVoiced);
                    for(int floor:(productionCandidate?new int[]{256}:(i%2==0?new int[]{512,256}:new int[]{256,512}))) {
                        long began=System.nanoTime();writer.write(new JSONObject().put("file",preparedFile.getName()).put("start",0).put("count",prepared.pcm.length/2).put("context_floor",floor).toString());writer.newLine();writer.flush();
                        JSONObject response=new JSONObject(reader.readLine());String transcript=response.getString("transcript");
                        result.put("word_errors_"+floor,errors(row.getString("text"),transcript))
                            .put("seconds_"+floor,(System.nanoTime()-began)/1e9);
                        if(!productionCandidate)result.put("actual_context_"+floor,response.getInt("audio_context"));
                    }
                    results.put(result);
                }
                JSONObject report=new JSONObject().put("synthetic_only",true).put("alternating_mode_order",!productionCandidate)
                    .put("production_worker_protocol",productionCandidate)
                    .put("microphone_used",false).put("speaker_used",false).put("raw_transcripts_in_report",false).put("cases",results);
                Files.write(new File(c.getFilesDir(),productionCandidate?"production-asr-report.json":"public-window-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
            }
        } finally {
            timer.shutdownNow();if(process!=null){process.destroy();if(!process.waitFor(2,TimeUnit.SECONDS))process.destroyForcibly();}
            preparedFile.delete();new File(c.getFilesDir(),"public-asr-worker.log").delete();
        }
    }
}
