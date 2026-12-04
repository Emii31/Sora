package com.miru.companion;

import android.content.Context;
import ai.onnxruntime.*;
import java.io.*;
import java.nio.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.*;
import java.util.function.BooleanSupplier;
import org.json.*;

/** Only keyword spotting. Never records, recognizes a command, or calls a service. */
public final class CustomWakeDecoder implements ForegroundKeywordDecoder {
    private final BooleanSupplier active;
    private final OrtEnvironment env;
    private final OrtSession mel,embedding,head;
    private final float[] warm;
    private final byte[] frame=new byte[2560];
    private int used;
    private boolean closed,latched;
    private OnnxWakePipeline pipeline;
    private static final Map<String,String> PINNED=new LinkedHashMap<>();
    static{
        PINNED.put("models/hey_sora.onnx","abc15b8515dfd4f0ccfac88631f99e8c7e894653d0e6fc13f59a47c47cbc7adc");
        PINNED.put("models/melspectrogram.onnx","ba2b0e0f8b7b875369a2c89cb13360ff53bac436f2895cced9f479fa65eb176f");
        PINNED.put("models/embedding_model.onnx","ba754db3cd768a524c655ea90655ee5e6055a43b8dfd29366a11e93716ae9e51");
    }
    private static String sha(byte[] bytes)throws Exception{
        StringBuilder s=new StringBuilder();for(byte b:MessageDigest.getInstance("SHA-256").digest(bytes))s.append(String.format(Locale.ROOT,"%02x",b&255));return s.toString();
    }
    private static byte[] asset(Context c,String name,int limit)throws Exception{
        try(InputStream in=c.getAssets().open("custom-wake/"+name);ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] b=new byte[32768];int n;while((n=in.read(b))!=-1){if(out.size()+n>limit)throw new IOException("Invalid asset size");out.write(b,0,n);}return out.toByteArray();
        }
    }
    public static File prepareModel(Context c,BooleanSupplier active)throws Exception{
        if(!active.getAsBoolean())throw new IOException("Not enabled");
        byte[] data=asset(c,"manifest.json",16384);JSONObject metadata=new JSONObject(new String(data,StandardCharsets.UTF_8));
        if(metadata.getInt("version")!=1||!metadata.getString("model").equals("hey_sora")||Math.abs(metadata.getDouble("threshold")-.3)>1e-9)throw new IOException("Invalid custom wake configuration");
        JSONObject files=metadata.getJSONObject("files");Set<String> expected=new HashSet<>(PINNED.keySet());expected.add("warm_features.f32");
        Set<String> actual=new HashSet<>();for(Iterator<String> it=files.keys();it.hasNext();)actual.add(it.next());if(!expected.equals(actual))throw new IOException("Invalid custom wake inventory");
        File base=new File(c.getFilesDir(),"custom-wake"),root=new File(base,sha(data).substring(0,16));
        if(Files.isSymbolicLink(base.toPath())||Files.isSymbolicLink(root.toPath()))throw new IOException("Invalid model storage");
        for(String name:expected){
            if(!active.getAsBoolean())throw new IOException("Stopped");JSONObject spec=files.getJSONObject(name);
            if(spec.getLong("size")<=0||spec.getLong("size")>4*1024*1024)throw new IOException("Invalid model size");
            if(PINNED.containsKey(name)&&!PINNED.get(name).equals(spec.getString("sha256")))throw new IOException("Different model");
            if(name.equals("warm_features.f32")&&spec.getLong("size")!=6144)throw new IOException("Invalid initial features");
            File target=new File(root,name);
            if(!target.getCanonicalPath().startsWith(root.getCanonicalPath()+File.separator))throw new IOException("Invalid storage path");
            if(target.isFile()&&target.length()==spec.getLong("size")&&sha(Files.readAllBytes(target.toPath())).equals(spec.getString("sha256")))continue;
            byte[] bytes=asset(c,name,4*1024*1024);
            if(bytes.length!=spec.getLong("size")||!sha(bytes).equals(spec.getString("sha256")))throw new IOException("Model checksum failed");
            if(!target.getParentFile().isDirectory()&&!target.getParentFile().mkdirs())throw new IOException("Storage unavailable");
            File pending=new File(target.getParentFile(),target.getName()+"."+UUID.randomUUID()+".part");
            try{
                try(FileOutputStream out=new FileOutputStream(pending)){out.write(bytes);out.getFD().sync();}
                if(!active.getAsBoolean())throw new IOException("Stopped");
                Files.move(pending.toPath(),target.toPath(),StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);
            }finally{pending.delete();}
        }
        return root;
    }
    public CustomWakeDecoder(Context c,BooleanSupplier active)throws Exception{
        this.active=active;File root=prepareModel(c,active);
        if(!active.getAsBoolean())throw new IOException("Stopped");System.loadLibrary("onnxruntime");
        env=OrtEnvironment.getEnvironment();env.setTelemetry(false);OrtSession m=null,e=null,h=null;
        try(OrtSession.SessionOptions options=new OrtSession.SessionOptions()){
            options.setInterOpNumThreads(1);options.setIntraOpNumThreads(1);
            try{
                m=env.createSession(new File(root,"models/melspectrogram.onnx").getPath(),options);
                e=env.createSession(new File(root,"models/embedding_model.onnx").getPath(),options);
                h=env.createSession(new File(root,"models/hey_sora.onnx").getPath(),options);
                warm=OnnxWakePipeline.floats(Files.readAllBytes(new File(root,"warm_features.f32").toPath()));
            }catch(Exception|LinkageError error){if(h!=null)h.close();if(e!=null)e.close();if(m!=null)m.close();throw error;}
        }
        mel=m;embedding=e;head=h;
        try{reset();}catch(Exception|LinkageError error){close();throw error;}
    }
    private void check()throws IOException{if(closed)throw new IllegalStateException("Decoder closed");if(!active.getAsBoolean())throw new IOException("Session inactive");}
    @Override public synchronized void reset()throws Exception{check();used=0;latched=false;pipeline=new OnnxWakePipeline(env,mel,embedding,head,warm);}
    @Override public synchronized boolean accept(byte[] pcm,int length)throws Exception{
        check();if(pcm==null||length<0||length>pcm.length||length%2!=0)throw new IllegalArgumentException("PCM16 required");
        if(latched)return false;
        for(int pos=0;pos<length;){
            int n=Math.min(frame.length-used,length-pos);System.arraycopy(pcm,pos,frame,used,n);pos+=n;used+=n;
            if(used==frame.length){
                used=0;ShortBuffer samples=ByteBuffer.wrap(frame).order(ByteOrder.LITTLE_ENDIAN).asShortBuffer();float[] input=new float[1280];for(int i=0;i<input.length;i++)input[i]=samples.get();
                if(pipeline.accept(input)>=.3f){latched=true;return true;}
            }
        }
        return false;
    }
    @Override public synchronized void close()throws Exception{
        if(closed)return;closed=true;
        try{head.close();}finally{try{embedding.close();}finally{mel.close();}}
    }
}
