package com.miru.companion;

import android.Manifest;
import android.content.Context;
import android.content.pm.PackageManager;
import android.os.Debug;
import android.os.SystemClock;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import ai.onnxruntime.*;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.*;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

/** Actual CPU mel -> embedding -> custom wake head, synthetic-only and no capture. */
@RunWith(AndroidJUnit4.class)
public final class OnnxWakeProbeInstrumentedTest {
    static float[] floats(byte[] bytes){
        assertEquals(0,bytes.length%4);FloatBuffer b=ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN).asFloatBuffer();
        float[] out=new float[b.remaining()];b.get(out);return out;
    }
    static String sha(File file)throws Exception{
        MessageDigest h=MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(file)){byte[] b=new byte[32768];int n;while((n=in.read(b))!=-1)h.update(b,0,n);}
        StringBuilder s=new StringBuilder();for(byte b:h.digest())s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();
    }
    static float[] infer(OrtEnvironment env,OrtSession session,String name,float[] values,long...shape)throws Exception{
        try(OnnxTensor input=OnnxTensor.createTensor(env,FloatBuffer.wrap(values),shape);
                OrtSession.Result result=session.run(Collections.singletonMap(name,input))){
            FloatBuffer buffer=((OnnxTensor)result.get(0)).getFloatBuffer();
            float[] output=new float[buffer.remaining()];buffer.get(output);return output;
        }
    }
    static void append(float[] ring,float[] next){
        assertTrue(next.length<=ring.length);
        System.arraycopy(ring,next.length,ring,0,ring.length-next.length);
        System.arraycopy(next,0,ring,ring.length-next.length,next.length);
    }
    @Test public void syntheticFullPipelineMatchesHostAndRunsRealtime()throws Exception{
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_onnx_wake"));
        assertTrue(new File(c.getFilesDir(),"sora-onnx-wake-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        assertFalse(new File(c.getFilesDir(),"debug-voice").exists());
        File root=new File(c.getFilesDir(),"onnx-wake-probe");
        JSONObject manifest=new JSONObject(new String(Files.readAllBytes(new File(root,"manifest.json").toPath()),StandardCharsets.UTF_8));
        assertTrue(manifest.getBoolean("synthetic_only"));JSONObject files=manifest.getJSONObject("files");
        for(Iterator<String> it=files.keys();it.hasNext();){
            String name=it.next();assertTrue(name.matches("[a-zA-Z0-9_./-]+"));assertFalse(name.contains(".."));assertFalse(name.startsWith("/"));
            File f=new File(root,name);assertTrue(f.getCanonicalPath().startsWith(root.getCanonicalPath()+File.separator));
            assertEquals(files.getJSONObject(name).getLong("size"),f.length());assertEquals(files.getJSONObject(name).getString("sha256"),sha(f));
        }
        assertEquals("abc15b8515dfd4f0ccfac88631f99e8c7e894653d0e6fc13f59a47c47cbc7adc",sha(new File(root,"models/hey_sora.onnx")));
        assertEquals("ba2b0e0f8b7b875369a2c89cb13360ff53bac436f2895cced9f479fa65eb176f",sha(new File(root,"models/melspectrogram.onnx")));
        assertEquals("ba754db3cd768a524c655ea90655ee5e6055a43b8dfd29366a11e93716ae9e51",sha(new File(root,"models/embedding_model.onnx")));
        long before=Debug.getPss(),startLoad=SystemClock.elapsedRealtime();
        // Instrumentation keeps both libraries in the test APK namespace.
        // Load the JNI dependency there before ORT initializes its binding.
        System.loadLibrary("onnxruntime");
        OrtEnvironment env=OrtEnvironment.getEnvironment();env.setTelemetry(false);
        JSONArray results=new JSONArray();double seconds=0,maxError=0;long decodeMs=0,loaded,loadMs;
        try(OrtSession.SessionOptions options=new OrtSession.SessionOptions()){
            options.setInterOpNumThreads(1);options.setIntraOpNumThreads(1);
            try(OrtSession mel=env.createSession(new File(root,"models/melspectrogram.onnx").getPath(),options);
                OrtSession embedding=env.createSession(new File(root,"models/embedding_model.onnx").getPath(),options);
                OrtSession head=env.createSession(new File(root,"models/hey_sora.onnx").getPath(),options)){
                loaded=Debug.getPss();loadMs=SystemClock.elapsedRealtime()-startLoad;
                JSONArray cases=manifest.getJSONArray("cases");
                for(int k=0;k<cases.length();k++){
                    JSONObject item=cases.getJSONObject(k);String id=item.getString("id");assertTrue(id.matches("[a-z0-9_]+"));
                    byte[] pcm=Files.readAllBytes(new File(root,item.getString("file")).toPath());assertEquals(0,pcm.length%2);assertTrue(pcm.length<=32000*60);
                    float[] golden=floats(Files.readAllBytes(new File(root,"golden/"+id+".f32").toPath()));
                    float[] features=floats(Files.readAllBytes(new File(root,"warm_features.f32").toPath()));assertEquals(16*96,features.length);
                    OnnxWakePipeline pipeline=new OnnxWakePipeline(env,mel,embedding,head,features);
                    int frames=0,aboveHalf=0,aboveEight=0;float peak=0;double error=0;long start=SystemClock.elapsedRealtime();
                    ShortBuffer samples=ByteBuffer.wrap(pcm).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer();
                    while(samples.hasRemaining()){
                        float[] frame=new float[1280];for(int i=0;i<frame.length && samples.hasRemaining();i++)frame[i]=samples.get();
                        float score=pipeline.accept(frame);assertTrue(Float.isFinite(score) && score>=0 && score<=1);
                        assertTrue(frames<golden.length);error=Math.max(error,Math.abs(score-golden[frames]));frames++;
                        peak=Math.max(peak,score);if(score>=.5f)aboveHalf++;if(score>=.8f)aboveEight++;
                    }
                    long elapsed=SystemClock.elapsedRealtime()-start;assertEquals(golden.length,frames);
                    double audio=pcm.length/32000.0;seconds+=audio;decodeMs+=elapsed;maxError=Math.max(maxError,error);
                    results.put(new JSONObject().put("case",id).put("peak_score",peak).put("frames_above_0_5",aboveHalf)
                        .put("frames_above_0_8",aboveEight).put("host_max_abs_error",error).put("decode_ms",elapsed).put("audio_seconds",audio));
                }
            }
        }
        JSONObject report=new JSONObject().put("cases",results).put("max_host_abs_error",maxError).put("decode_ms",decodeMs)
            .put("audio_seconds",seconds).put("wall_realtime_factor",decodeMs/(seconds*1000)).put("model_load_ms",loadMs)
            .put("pss_delta_kib",loaded-before).put("microphone_opened",false).put("personal_audio_used",false)
            .put("daily_app_changed",false).put("thresholds_are_provisional",true).put("owner_voice_or_battery_proven",false);
        try(FileOutputStream out=new FileOutputStream(new File(c.getFilesDir(),"onnx-wake-report.json"))){out.write(report.toString().getBytes(StandardCharsets.UTF_8));}
        assertTrue("Frontend differs from host golden",maxError<.01);
        assertTrue("CPU pipeline slower than realtime",decodeMs<seconds*1000);
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
    }
}
