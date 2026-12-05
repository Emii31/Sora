package com.miru.companion;

import java.util.Arrays;

/** Input-only preparation after the endpoint recognizer has found speech. */
public final class SpeechInputLeveler {
    static final int FRAME_SAMPLES = 320;
    static final double GATE_RMS = 32768 * .006;
    public static final class Result {
        public final byte[] pcm;
        public final double gain;
        public final int originalVoiced, preparedVoiced;
        public final boolean contrastingActivity;
        Result(byte[] pcm, double gain, int before, int after, boolean activity) {
            this.pcm=pcm; this.gain=gain; originalVoiced=before; preparedVoiced=after;
            contrastingActivity=activity;
        }
    }
    static double[] rms(byte[] pcm) {
        double[] frames=new double[pcm.length / (FRAME_SAMPLES*2)];
        for(int f=0;f<frames.length;f++) {
            double sum=0;
            for(int j=f*640;j<(f+1)*640;j+=2) { int x=(short)((pcm[j]&255)|(pcm[j+1]<<8)); sum+=(double)x*x; }
            frames[f]=Math.sqrt(sum/FRAME_SAMPLES);
        }
        return frames;
    }
    static int voiced(double[] frames) { int n=0; for(double v:frames) if(v>GATE_RMS)n++; return n; }
    public static Result prepare(byte[] raw) {
        if(raw==null || raw.length<4800 || raw.length>320000 || raw.length%2!=0)throw new IllegalArgumentException("Bounded PCM16 required");
        double[] frames=rms(raw), sorted=frames.clone(); Arrays.sort(sorted);
        int before=voiced(frames);
        if(sorted.length<6)return new Result(raw,1,before,before,false);
        double floor=sorted[sorted.length/5], signal=sorted[sorted.length-6];
        // No gain or trimming for silence, brief impulses, hum or poor contrast.
        if(signal<40 || signal<=floor*2.5)return new Result(raw,1,before,before,false);
        double threshold=Math.max(40,Math.max(floor*2.5,signal*.15));
        int first=0,last=frames.length-1;
        while(first<frames.length && !sustained(frames,first,threshold))first++;
        while(last>=first && !sustained(frames,last-4,threshold))last--;
        int start=Math.max(0,first-12)*640;
        int end=Math.min(raw.length,(last+1+16)*640);
        if(end-start<4800)return new Result(raw,1,before,before,false);
        int peak=0;
        for(int j=start;j<end;j+=2)peak=Math.max(peak,Math.abs((int)(short)((raw[j]&255)|(raw[j+1]<<8))));
        double gain=signal<GATE_RMS ? Math.max(1,Math.min(4,Math.min(240/signal,32000.0/Math.max(1,peak)))) : 1;
        byte[] pcm=Arrays.copyOfRange(raw,start,end);
        if(gain>1) for(int j=0;j<pcm.length;j+=2) {
            int x=(short)((pcm[j]&255)|(pcm[j+1]<<8)); int y=(int)Math.round(x*gain);
            pcm[j]=(byte)y; pcm[j+1]=(byte)(y>>8);
        }
        return new Result(pcm,gain,before,voiced(rms(pcm)),true);
    }
    private static boolean sustained(double[] frames,int start,double threshold) {
        int count=0;
        for(int i=Math.max(0,start);i<Math.min(frames.length,start+5);i++)if(frames[i]>threshold)count++;
        return count>=3;
    }
}
