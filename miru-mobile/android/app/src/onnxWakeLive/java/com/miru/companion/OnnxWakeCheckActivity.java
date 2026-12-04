package com.miru.companion;

import android.Manifest;
import android.app.Activity;
import android.content.pm.PackageManager;
import android.media.*;
import android.os.*;
import android.view.*;
import android.widget.*;
import ai.onnxruntime.*;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.*;
import org.json.*;

/** Disposable foreground-only check. Owner starts capture; no audio is saved or sent. */
public final class OnnxWakeCheckActivity extends Activity {
    private Button start;
    private TextView status;
    private volatile boolean running,foreground,busy;
    private volatile AudioRecord microphone;
    private final Object captureLock=new Object();
    private long session;
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        LinearLayout layout=new LinearLayout(this);layout.setOrientation(LinearLayout.VERTICAL);layout.setGravity(Gravity.CENTER);layout.setPadding(36,20,36,20);
        status=new TextView(this);status.setGravity(Gravity.CENTER);status.setText("Wake check only. No audio recording is saved. Tap Start, then say Hey Sora once and wait for the counter.");
        start=new Button(this);start.setText("Start wake check");
        start.setOnClickListener(v->{if(running){stop();return;}if(busy)return;
            if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO},91);return;}
            running=true;busy=true;long id=++session;start.setText("Stop wake check");status.setText("Loading your wake model…");getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            new Thread(()->listen(id),"SoraWakeCheck").start();
        });
        layout.addView(status,new LinearLayout.LayoutParams(-1,-2));layout.addView(start,new LinearLayout.LayoutParams(-1,-2));setContentView(layout);
    }
    @Override protected void onResume(){super.onResume();foreground=true;}
    @Override protected void onPause(){foreground=false;stop();super.onPause();}
    private void stop(){
        synchronized(captureLock){
            running=false;session++;
            AudioRecord mic=microphone;if(mic!=null)try{mic.stop();}catch(RuntimeException ignored){}
        }
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        start.setText("Start wake check");start.setEnabled(!busy);status.setText("Paused. Microphone stopped.");
    }
    private boolean active(long id){return running&&foreground&&session==id&&!isDestroyed();}
    private void show(long id,String text){runOnUiThread(()->{if(active(id))status.setText(text);});}
    private static String hash(byte[] data)throws Exception{
        StringBuilder out=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(data))out.append(String.format(Locale.ROOT,"%02x",b&255));return out.toString();
    }
    private byte[] asset(String name)throws Exception{
        try(InputStream in=getAssets().open("onnx-wake-check/"+name);ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] b=new byte[32768];int n;while((n=in.read(b))!=-1){if(out.size()+n>4*1024*1024)throw new IOException("Asset too large");out.write(b,0,n);}return out.toByteArray();
        }
    }
    private JSONObject prepare()throws Exception{
        JSONObject manifest=new JSONObject(new String(asset("manifest.json"),StandardCharsets.UTF_8));
        JSONObject files=manifest.getJSONObject("files");
        Set<String> expected=new HashSet<>(Arrays.asList("models/hey_sora.onnx","models/melspectrogram.onnx","models/embedding_model.onnx","warm_features.f32"));
        Set<String> actual=new HashSet<>();for(Iterator<String> it=files.keys();it.hasNext();)actual.add(it.next());
        if(!actual.equals(expected)||Math.abs(manifest.getDouble("threshold")-.3)>1e-9)throw new IOException("Unexpected check configuration");
        if(!files.getJSONObject("models/hey_sora.onnx").getString("sha256").equals("abc15b8515dfd4f0ccfac88631f99e8c7e894653d0e6fc13f59a47c47cbc7adc"))throw new IOException("Different owner model");
        File root=new File(getFilesDir(),"onnx-wake-check");
        for(String name:expected){
            byte[] data=asset(name);JSONObject spec=files.getJSONObject(name);
            if(data.length!=spec.getLong("size")||!hash(data).equals(spec.getString("sha256")))throw new IOException("Model checksum failed");
            File path=new File(root,name);if(!path.getParentFile().isDirectory()&&!path.getParentFile().mkdirs())throw new IOException("Model storage unavailable");
            try(FileOutputStream out=new FileOutputStream(path)){out.write(data);out.getFD().sync();}
        }
        return manifest;
    }
    private void check(long id)throws IOException{
        if(!active(id)||checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED
                ||getSystemService(AudioManager.class).getMode()!=AudioManager.MODE_NORMAL)throw new IOException("Capture unavailable");
    }
    private void listen(long id){
        AudioRecord mic=null;int detections=0,frames=0;float peak=0;double maxRms=0;boolean failed=false;
        try{
            check(id);JSONObject manifest=prepare();float threshold=(float)manifest.getDouble("threshold");
            File root=new File(getFilesDir(),"onnx-wake-check");
            System.loadLibrary("onnxruntime");OrtEnvironment env=OrtEnvironment.getEnvironment();env.setTelemetry(false);
            try(OrtSession.SessionOptions options=new OrtSession.SessionOptions()){
                options.setIntraOpNumThreads(1);options.setInterOpNumThreads(1);
                try(OrtSession mel=env.createSession(new File(root,"models/melspectrogram.onnx").getPath(),options);
                    OrtSession embedding=env.createSession(new File(root,"models/embedding_model.onnx").getPath(),options);
                    OrtSession head=env.createSession(new File(root,"models/hey_sora.onnx").getPath(),options)){
                    OnnxWakePipeline pipeline=new OnnxWakePipeline(env,mel,embedding,head,OnnxWakePipeline.floats(Files.readAllBytes(new File(root,"warm_features.f32").toPath())));
                    int minimum=AudioRecord.getMinBufferSize(16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT);
                    if(minimum<=0)throw new IOException("Microphone unavailable");
                    mic=new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION,16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT,Math.max(minimum,10240));microphone=mic;
                    if(mic.getState()!=AudioRecord.STATE_INITIALIZED)throw new IOException("Microphone unavailable");
                    synchronized(captureLock){check(id);mic.startRecording();}
                    if(mic.getRecordingState()!=AudioRecord.RECORDSTATE_RECORDING)throw new IOException("Microphone did not start");
                    show(id,"Listening — say Hey Sora once, then wait. Detected: 0");
                    byte[] bytes=new byte[2560];int used=0,streak=0;long holdUntil=0;boolean armed=true;
                    long deadline=SystemClock.elapsedRealtime()+90000;
                    while(active(id)&&SystemClock.elapsedRealtime()<deadline){
                        check(id);int n=mic.read(bytes,used,bytes.length-used);if(n<=0)throw new IOException("Microphone stopped");used+=n;if(used<bytes.length)continue;used=0;
                        ShortBuffer samples=ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer();float[] input=new float[1280];for(int i=0;i<input.length;i++)input[i]=samples.get();
                        double squares=0;for(float x:input)squares+=x*x;maxRms=Math.max(maxRms,Math.sqrt(squares/input.length));
                        float score=pipeline.accept(input);frames++;peak=Math.max(peak,score);streak=score>=threshold?streak+1:0;long now=SystemClock.elapsedRealtime();
                        if(score<threshold&&now>=holdUntil)armed=true;
                        if(armed&&streak>=1&&now>=holdUntil){
                            detections++;armed=false;holdUntil=now+2000;int count=detections;
                            runOnUiThread(()->{if(active(id)){boolean cue=start.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS);status.setText("Heard Hey Sora! Detected: "+count+(cue?"":" (vibration unavailable)"));}});
                        }else if(now>=holdUntil&&frames%5==0)show(id,String.format(Locale.ROOT,"Listening — Detected: %d · score %.2f (threshold %.2f)",detections,score,threshold));
                    }
                    if(active(id))show(id,"Check finished. Detected: "+detections);
                }
            }
        }catch(Exception|LinkageError error){failed=active(id);if(failed)show(id,"Check stopped. Close other microphone apps and tap Start again.");}
        finally{
            microphone=null;if(mic!=null){try{if(mic.getRecordingState()==AudioRecord.RECORDSTATE_RECORDING)mic.stop();}catch(RuntimeException ignored){}finally{mic.release();}}
            try{
                JSONObject result=new JSONObject().put("detections",detections).put("frames",frames).put("peak_score",peak).put("max_frame_rms",maxRms).put("threshold",.3)
                    .put("audio_saved",false).put("audio_sent",false).put("failed",failed);
                try(FileOutputStream out=new FileOutputStream(new File(getFilesDir(),"wake-check-result.json"))){out.write(result.toString().getBytes(StandardCharsets.UTF_8));}
            }catch(Exception ignored){}
            runOnUiThread(()->{busy=false;if(!isDestroyed()){if(session==id)running=false;start.setEnabled(true);start.setText("Start wake check");getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);}});
        }
    }
}
