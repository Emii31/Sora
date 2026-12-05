package com.miru.companion;

import android.Manifest;
import android.content.Context;
import android.content.pm.PackageManager;
import android.media.*;
import org.json.*;
import org.vosk.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;

/** Opt-in foreground capture only. Never logs wake or command transcripts. */
public final class VoskForegroundWake implements ForegroundWakeInput {
    private final Context context;
    private final Listener listener;
    private final LocalPhoneActionClient owner;
    private volatile boolean closed,paused;
    private volatile AudioRecord microphone;
    private final Object lock=new Object();
    private final android.content.SharedPreferences.OnSharedPreferenceChangeListener accountListener;
    public VoskForegroundWake(Context c,Listener l){
        context=c.getApplicationContext();listener=l;
        owner=LocalPhoneActionClient.current(context,MiruProfileStore.activeProfileKey(context));
        accountListener=(p,k)->{if(!owner.active()){close();listener.failed();}};
        MiruProfileStore.globals(context).registerOnSharedPreferenceChangeListener(accountListener);
        new Thread(this::run,"SoraForegroundWake").start();
    }
    @Override public boolean active(){return !closed && owner.active() && listener.active();}
    @Override public void resume(){synchronized(lock){paused=false;lock.notifyAll();}}
    @Override public void close(){
        synchronized(lock){
            if(closed)return;closed=true;
            AudioRecord mic=microphone;if(mic!=null)try{mic.stop();}catch(RuntimeException ignored){}
            lock.notifyAll();
        }
        owner.close();MiruProfileStore.globals(context).unregisterOnSharedPreferenceChangeListener(accountListener);
    }
    private void check()throws IOException{
        if(!active() || context.checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED
                || context.getSystemService(AudioManager.class).getMode()!=AudioManager.MODE_NORMAL)throw new IOException("Foreground capture unavailable");
    }
    private static String digest(byte[] bytes)throws Exception{
        StringBuilder out=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(bytes))out.append(String.format(java.util.Locale.ROOT,"%02x",b&255));return out.toString();
    }
    private static String fileDigest(File file)throws Exception{
        MessageDigest h=MessageDigest.getInstance("SHA-256");
        try(InputStream in=new FileInputStream(file)){byte[] b=new byte[32768];int n;while((n=in.read(b))!=-1)h.update(b,0,n);}
        StringBuilder out=new StringBuilder();for(byte b:h.digest())out.append(String.format(java.util.Locale.ROOT,"%02x",b&255));return out.toString();
    }
    public static File prepareModel(Context context,java.util.function.BooleanSupplier allowed)throws Exception{
        if(!allowed.getAsBoolean())throw new IOException("Not enabled");
        byte[] metadata;try(InputStream in=context.getAssets().open("foreground-wake/manifest.json")){metadata=read(in);}
        JSONObject files=new JSONObject(new String(metadata,StandardCharsets.UTF_8)).getJSONObject("files");
        File root=new File(context.getFilesDir(),"foreground-wake/"+digest(metadata).substring(0,16));
        if(Files.isSymbolicLink(new File(context.getFilesDir(),"foreground-wake").toPath()) || Files.isSymbolicLink(root.toPath()))throw new IOException("Invalid model storage");
        for(Iterator<String> names=files.keys();names.hasNext();){
            if(!allowed.getAsBoolean())throw new IOException("Stopped");String name=names.next();
            if(!name.matches("[A-Za-z0-9_./-]+")||name.contains("..")||name.startsWith("/"))throw new IOException("Invalid model path");
            File target=new File(root,name);JSONObject expected=files.getJSONObject(name);
            if(!target.getCanonicalPath().startsWith(root.getCanonicalPath()+File.separator))throw new IOException("Invalid model storage");
            if(target.isFile() && target.length()==expected.getLong("size") && fileDigest(target).equals(expected.getString("sha256")))continue;
            if(!target.getParentFile().isDirectory()&&!target.getParentFile().mkdirs())throw new IOException("Model storage unavailable");
            File temp=new File(target.getParentFile(),target.getName()+"."+UUID.randomUUID()+".part");
            try(InputStream in=context.getAssets().open("foreground-wake/model/"+name);FileOutputStream out=new FileOutputStream(temp)){
                byte[] b=new byte[32768];int n;while((n=in.read(b))!=-1){if(!allowed.getAsBoolean())throw new IOException("Stopped");out.write(b,0,n);}out.getFD().sync();
            }catch(Exception error){temp.delete();throw error;}
            if(temp.length()!=expected.getLong("size") || !fileDigest(temp).equals(expected.getString("sha256"))){temp.delete();throw new IOException("Model checksum failed");}
            Files.move(temp.toPath(),target.toPath(),StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);
        }
        return root;
    }
    private static byte[] read(InputStream in)throws IOException{ByteArrayOutputStream out=new ByteArrayOutputStream();byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1)out.write(b,0,n);return out.toByteArray();}
    private void run(){
        try{
            check();listener.state("Preparing foreground hands-free…");
            try(Engine engine=new Engine(prepareModel(context,this::active));
                ForegroundKeywordDecoder custom=BuildConfig.SORA_CUSTOM_WAKE?ForegroundKeywordDecoder.create(context,this::active):null){
                while(active()){
                    synchronized(lock){while(paused && active())lock.wait();}check();engine.resetWake();
                    if(custom!=null)custom.reset();
                    listener.state("Opening foreground microphone…");
                    byte[] command=capture(engine,custom);
                    if(active()){
                        synchronized(lock){paused=true;}
                        if(command!=null)listener.clip(command);else listener.noSpeech();
                    }
                }
            }
        }catch(Exception|LinkageError error){
            android.util.Log.w("SoraForegroundWake","Stopped: "+error.getClass().getSimpleName());
            if(!closed)listener.failed();
        }
        finally{close();}
    }
    private byte[] capture(Engine engine,ForegroundKeywordDecoder custom)throws Exception{
        int minimum=AudioRecord.getMinBufferSize(16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT);
        if(minimum<=0)throw new IOException("Microphone unavailable");
        AudioRecord mic=new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION,16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT,Math.max(minimum,10240));
        microphone=mic;ByteArrayOutputStream command=new ByteArrayOutputStream();boolean woke=false;int commandBytes=0;
        try{
            if(mic.getState()!=AudioRecord.STATE_INITIALIZED)throw new IOException("Microphone unavailable");
            synchronized(lock){check();mic.startRecording();}
            if(mic.getRecordingState()!=AudioRecord.RECORDSTATE_RECORDING)throw new IOException("Microphone did not start");
            android.util.Log.i("SoraForegroundWake","microphone_started");
            listener.state("Say Hey Sora, pause for the vibration, then speak.");
            byte[] frame=new byte[5120];
            while(active()){
                check();int n=mic.read(frame,0,woke?Math.min(frame.length,320000-commandBytes):frame.length);if(n<=0)throw new IOException("Microphone stopped");
                if(!woke){if(custom!=null?custom.accept(frame,n):engine.wake(frame,n)){
                    android.util.Log.i("SoraForegroundWake","wake_matched");
                    woke=true;engine.resetCommand();listener.wake();
                }continue;}
                command.write(frame,0,n);commandBytes+=n;
                engine.command(frame,n);
                if(engine.endpointReached() || commandBytes>=192000) {
                    SpeechCaptureDecision decision=SpeechCaptureDecision.evaluate(command.toByteArray(),engine.endpointReached(),engine.heardSpeech());
                    if(decision.state==SpeechCaptureDecision.State.ACCEPT) {
                        android.util.Log.i("SoraForegroundWake","prepared_capture input_bytes="+commandBytes+" output_bytes="+decision.prepared.pcm.length+" gain_milli="+(int)(decision.prepared.gain*1000));
                        return decision.prepared.pcm;
                    }
                    if(decision.state==SpeechCaptureDecision.State.NO_SPEECH)return null;
                }
            }
            return null;
        }finally{
            microphone=null;try{if(mic.getRecordingState()==AudioRecord.RECORDSTATE_RECORDING)mic.stop();}finally{mic.release();}
        }
    }
    /** Shared real decoder for microphone use and synthetic integration tests. */
    public static final class Engine implements AutoCloseable {
        private final Model model;private final Recognizer wake,command;private boolean speech,closed,endpoint;
        private static final Set<String> MATCHES=new HashSet<>(Arrays.asList("hey sore uh","hey saw ra","hey so ra","hey sore ra"));
        public Engine(File root)throws IOException{
            LibVosk.vosk_set_log_level(-1);Model m=null;Recognizer w=null,c=null;
            try{
                m=new Model(root.getAbsolutePath());
                w=new Recognizer(m,16000,new JSONArray(Arrays.asList("hey sore uh","hey saw ra","hey so ra","hey sore ra","hey sarah","hey sorry","hey sore","hey sir","hey there","hello there","[unk]")).toString());
                c=new Recognizer(m,16000);c.setEndpointerMode(Recognizer.EndpointerMode.SHORT);
            }catch(IOException|RuntimeException|LinkageError error){if(c!=null)c.close();if(w!=null)w.close();if(m!=null)m.close();throw error;}
            model=m;wake=w;command=c;
        }
        private void valid(byte[] pcm,int n){if(closed)throw new IllegalStateException("Decoder closed");if(pcm==null||n<0||n>pcm.length||n%2!=0)throw new IllegalArgumentException("PCM16 required");}
        public synchronized void resetWake(){valid(new byte[0],0);wake.reset();}
        public synchronized boolean wake(byte[] pcm,int n)throws JSONException{
            valid(pcm,n);
            return wake.acceptWaveForm(pcm,n)&&MATCHES.contains(new JSONObject(wake.getResult()).optString("text","").trim());
        }
        public synchronized void resetCommand(){valid(new byte[0],0);command.reset();speech=false;endpoint=false;}
        public synchronized boolean command(byte[] pcm,int n)throws JSONException{
            valid(pcm,n);
            boolean ended=command.acceptWaveForm(pcm,n);endpoint=ended;String value=new JSONObject(ended?command.getResult():command.getPartialResult()).optString(ended?"text":"partial","");
            speech|=!value.trim().isEmpty();return ended && speech;
        }
        public boolean heardSpeech(){return speech;}
        public boolean endpointReached(){return endpoint;}
        @Override public synchronized void close(){if(closed)return;closed=true;command.close();wake.close();model.close();}
    }
}
