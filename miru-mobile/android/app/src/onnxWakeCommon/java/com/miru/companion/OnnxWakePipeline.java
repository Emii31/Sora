package com.miru.companion;

import ai.onnxruntime.*;
import java.nio.*;
import java.util.*;

/** State for exactly 80ms mono PCM frames; contains no microphone or file writes. */
public final class OnnxWakePipeline {
    private final OrtEnvironment env;
    private final OrtSession mel,embedding,head;
    private final float[] features,melRing=new float[76*32];
    private float[] tail=new float[0];
    private int frames;
    public OnnxWakePipeline(OrtEnvironment env,OrtSession mel,OrtSession embedding,OrtSession head,float[] warm){
        if(warm.length!=16*96)throw new IllegalArgumentException("Invalid initial features");
        this.env=env;this.mel=mel;this.embedding=embedding;this.head=head;features=warm.clone();Arrays.fill(melRing,1f);
    }
    public static float[] floats(byte[] bytes){
        if(bytes.length%4!=0)throw new IllegalArgumentException("Float32 required");
        FloatBuffer b=ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN).asFloatBuffer();
        float[] out=new float[b.remaining()];b.get(out);return out;
    }
    private float[] infer(OrtSession session,String name,float[] values,long...shape)throws OrtException{
        try(OnnxTensor input=OnnxTensor.createTensor(env,FloatBuffer.wrap(values),shape);
                OrtSession.Result result=session.run(Collections.singletonMap(name,input))){
            FloatBuffer buffer=((OnnxTensor)result.get(0)).getFloatBuffer();
            float[] output=new float[buffer.remaining()];buffer.get(output);return output;
        }
    }
    private static void append(float[] ring,float[] next){
        if(next.length>ring.length)throw new IllegalArgumentException("Invalid feature output");
        System.arraycopy(ring,next.length,ring,0,ring.length-next.length);
        System.arraycopy(next,0,ring,ring.length-next.length,next.length);
    }
    public float accept(float[] frame)throws OrtException{
        if(frame.length!=1280)throw new IllegalArgumentException("Exactly 80ms required");
        for(float x:frame)if(!Float.isFinite(x)||x<Short.MIN_VALUE||x>Short.MAX_VALUE)throw new IllegalArgumentException("PCM16 range required");
        float[] joined=new float[tail.length+1280];System.arraycopy(tail,0,joined,0,tail.length);System.arraycopy(frame,0,joined,tail.length,1280);
        tail=Arrays.copyOfRange(frame,800,1280);
        float[] spectrum=infer(mel,"input",joined,1,joined.length);
        if(spectrum.length%32!=0)throw new IllegalStateException("Invalid mel shape");
        for(int i=0;i<spectrum.length;i++)spectrum[i]=spectrum[i]/10f+2f;
        append(melRing,spectrum);
        float[] vector=infer(embedding,"input_1",melRing,1,76,32,1);
        if(vector.length!=96)throw new IllegalStateException("Invalid embedding shape");append(features,vector);
        float[] prediction=infer(head,"input",features,1,16,96);
        if(prediction.length!=1)throw new IllegalStateException("Invalid wake output");
        float score=frames++<5?0f:prediction[0];
        if(!Float.isFinite(score)||score<0||score>1)throw new IllegalStateException("Invalid wake score");
        return score;
    }
}
