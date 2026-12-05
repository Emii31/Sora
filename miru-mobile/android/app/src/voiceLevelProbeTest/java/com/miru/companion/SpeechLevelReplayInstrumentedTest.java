package com.miru.companion;

import android.content.Context;
import android.content.pm.PackageManager;
import androidx.test.platform.app.InstrumentationRegistry;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.*;
import java.util.concurrent.TimeUnit;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public final class SpeechLevelReplayInstrumentedTest {
    private String words(String text){return text.toLowerCase(Locale.ROOT).replaceAll("[^a-z0-9]+"," ").trim();}
    private int errors(String expected,String actual) {
        String[] a=words(expected).split(" "),b=words(actual).split(" ");int[][] d=new int[a.length+1][b.length+1];
        for(int i=0;i<=a.length;i++)d[i][0]=i;for(int j=0;j<=b.length;j++)d[0][j]=j;
        for(int i=1;i<=a.length;i++)for(int j=1;j<=b.length;j++)d[i][j]=Math.min(d[i-1][j]+1,Math.min(d[i][j-1]+1,d[i-1][j-1]+(a[i-1].equals(b[j-1])?0:1)));
        return d[a.length][b.length];
    }
    @Test public void compareSameConsentedClipWithoutChatOrUploads()throws Exception {
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_consented_voice_level"));
        assertTrue(new File(c.getFilesDir(),"sora-voice-level-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission("android.permission.INTERNET"));
        File input=new File(c.getFilesDir(),"consented-question.pcm");byte[] raw=Files.readAllBytes(input.toPath());
        SpeechInputLeveler.Result prepared=SpeechInputLeveler.prepare(raw);
        File normalized=new File(c.getFilesDir(),"normalized-question.pcm");Files.write(normalized.toPath(),prepared.pcm);
        File libs=new File(c.getApplicationInfo().nativeLibraryDir);Process process=null;
        try {
            ProcessBuilder builder=new ProcessBuilder(new File(libs,"libvoice_exec.so").getPath(),new File(libs,"libvoice_asr_experiment.so").getPath(),"whisper.bin").directory(c.getFilesDir());
            builder.environment().put("LD_LIBRARY_PATH",libs.getPath());
            builder.redirectError(new File(c.getFilesDir(),"private-asr-check.log"));
            process=builder.start();final Process child=process;
            java.util.concurrent.ScheduledExecutorService timer=java.util.concurrent.Executors.newSingleThreadScheduledExecutor();
            timer.schedule(()->child.destroyForcibly(),150,TimeUnit.SECONDS);
            try(BufferedReader reader=new BufferedReader(new InputStreamReader(process.getInputStream(),StandardCharsets.UTF_8));
                BufferedWriter writer=new BufferedWriter(new OutputStreamWriter(process.getOutputStream(),StandardCharsets.UTF_8))) {
                assertTrue(new JSONObject(reader.readLine()).getBoolean("ready"));
                // Same public synthetic warmup as the approved bridge, outside measured calls.
                File warm=new File(c.getFilesDir(),"favorite-color.pcm");
                boolean warmMatches=true;
                for(int floor:new int[]{512,256}) {
                    writer.write(new JSONObject().put("file",warm.getName()).put("count",warm.length()/2).put("context_floor",floor).toString());writer.newLine();writer.flush();
                    warmMatches &= words(new JSONObject(reader.readLine()).optString("transcript","")).equals("my favorite color is blue");
                }
                String[] outputs=new String[6];double[] timing=new double[6];int[] contexts=new int[6];
                String[] names={input.getName(),normalized.getName(),normalized.getName(),normalized.getName(),normalized.getName(),input.getName()};
                int[] sizes={raw.length,prepared.pcm.length,prepared.pcm.length,prepared.pcm.length,prepared.pcm.length,raw.length};
                int[] floors={512,512,256,256,512,512};
                for(int i=0;i<6;i++) {
                    long began=System.nanoTime();writer.write(new JSONObject().put("file",names[i]).put("count",sizes[i]/2).put("context_floor",floors[i]).toString());writer.newLine();writer.flush();
                    JSONObject response=new JSONObject(reader.readLine());outputs[i]=response.optString("transcript","");contexts[i]=response.getInt("audio_context");timing[i]=(System.nanoTime()-began)/1e9;
                }
                JSONObject report=new JSONObject().put("input_seconds",raw.length/32000.0).put("prepared_seconds",prepared.pcm.length/32000.0)
                    .put("gain",prepared.gain).put("original_gate_voiced_frames",prepared.originalVoiced).put("prepared_gate_voiced_frames",prepared.preparedVoiced)
                    .put("original_passes_fixed_gate",prepared.originalVoiced>=6).put("prepared_passes_fixed_gate",prepared.preparedVoiced>=6)
                    .put("original_asr_nonempty",!outputs[0].trim().isEmpty()).put("prepared_asr_nonempty",!outputs[1].trim().isEmpty())
                    .put("same_recognized_words",Arrays.stream(outputs).allMatch(v->words(v).equals(words(outputs[0]))))
                    .put("original_matches_requested_line",words(outputs[0]).equals("what should we do tomorrow"))
                    .put("prepared_matches_requested_line",words(outputs[2]).equals("what should we do tomorrow"))
                    .put("original_asr_seconds",new JSONArray(Arrays.asList(timing[0],timing[5])))
                    .put("prepared_baseline_context_seconds",new JSONArray(Arrays.asList(timing[1],timing[4])))
                    .put("prepared_short_context_seconds",new JSONArray(Arrays.asList(timing[2],timing[3])))
                    .put("actual_audio_contexts",new JSONArray(contexts)).put("synthetic_warmup_words_match",warmMatches)
                    .put("matched_order","raw512_prepared512_prepared256_prepared256_prepared512_raw512").put("synthetic_warmup_excluded",true)
                    .put("raw_text_or_audio_in_report",false);
                JSONObject corpus=new JSONObject(new String(Files.readAllBytes(new File(c.getFilesDir(),"public-asr-fixtures.json").toPath()),StandardCharsets.UTF_8));
                assertTrue(corpus.getBoolean("synthetic_only"));JSONArray corpusResults=new JSONArray();
                for(int i=0;i<corpus.getJSONArray("cases").length();i++) {
                    JSONObject row=corpus.getJSONArray("cases").getJSONObject(i);String name=row.getString("file");assertTrue(name.matches("asr-public-[0-9]+\\.pcm"));
                    File fixture=new File(c.getFilesDir(),name);JSONObject entry=new JSONObject().put("id",row.getString("id"));
                    for(int floor:(i%2==0?new int[]{512,256}:new int[]{256,512})) {
                        long began=System.nanoTime();writer.write(new JSONObject().put("file",name).put("count",fixture.length()/2).put("context_floor",floor).toString());writer.newLine();writer.flush();
                        JSONObject response=new JSONObject(reader.readLine());
                        entry.put("word_errors_"+floor,errors(row.getString("text"),response.optString("transcript","")))
                             .put("seconds_"+floor,(System.nanoTime()-began)/1e9).put("actual_context_"+floor,response.getInt("audio_context"));
                    }
                    corpusResults.put(entry);
                }
                report.put("public_synthetic_comparison",corpusResults);
                Files.write(new File(c.getFilesDir(),"speech-level-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
            } finally {timer.shutdownNow();}
        } finally {
            if(process!=null){process.destroy();if(!process.waitFor(2,TimeUnit.SECONDS))process.destroyForcibly();}
            normalized.delete();new File(c.getFilesDir(),"private-asr-check.log").delete();
        }
    }
}
