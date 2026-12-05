package com.miru.companion;
import org.junit.Test;
import static org.junit.Assert.*;

public class SpeechInputLevelerTest {
    private byte[] tone(int amplitude) {
        byte[] pcm=new byte[32000*3];
        for(int i=16000;i<32000;i++) {
            int v=(int)Math.round(amplitude*Math.sin(i*2*Math.PI*180/16000));
            pcm[i*2]=(byte)v;pcm[i*2+1]=(byte)(v>>8);
        }
        return pcm;
    }
    @Test public void quietSustainedSignalGetsBoundedGainAndSilencePaddingIsKept() {
        byte[] raw=tone(80); SpeechInputLeveler.Result r=SpeechInputLeveler.prepare(raw);
        assertEquals(0,r.originalVoiced); assertTrue(r.preparedVoiced>=6);
        assertTrue(r.gain>1 && r.gain<=4); assertTrue(r.pcm.length<raw.length);
        assertTrue(r.pcm.length>=32000+12800); // full tone plus at least 400 ms padding
        assertEquals(0,r.pcm[0]); assertEquals(0,r.pcm[r.pcm.length-1]);
    }
    @Test public void silenceHumAndIsolatedClickAreNotAmplified() {
        byte[][] cases={new byte[96000],new byte[96000],new byte[96000]};
        for(int j=0;j<cases[1].length;j+=2)cases[1][j]=100;
        cases[2][20000]=(byte)255;cases[2][20001]=127;
        for(byte[] raw:cases){SpeechInputLeveler.Result r=SpeechInputLeveler.prepare(raw);assertSame(raw,r.pcm);assertEquals(1,r.gain,0);}
    }
    @Test public void normalLevelSignalIsNotAmplifiedAndPeakHeadroomIsPreserved() {
        SpeechInputLeveler.Result r=SpeechInputLeveler.prepare(tone(1000));assertEquals(1,r.gain,0);
        byte[] raw=tone(80);raw[33000]=(byte)255;raw[33001]=127;
        r=SpeechInputLeveler.prepare(raw);assertEquals(1,r.gain,0);
        for(int j=0;j<r.pcm.length;j+=2){int x=(short)((r.pcm[j]&255)|(r.pcm[j+1]<<8));assertTrue(Math.abs(x)<=32767);}
    }
    @Test public void rejectsOddOversizedAndShortInputs() {
        for(byte[] v:new byte[][]{new byte[0],new byte[4801],new byte[320002]})try{SpeechInputLeveler.prepare(v);fail();}catch(IllegalArgumentException expected){}
    }
    @Test public void trailingHandlingClickDoesNotKeepSecondsOfSilence() {
        byte[] raw=tone(1000);raw[94000]=(byte)255;raw[94001]=127;
        SpeechInputLeveler.Result r=SpeechInputLeveler.prepare(raw);
        assertTrue(r.pcm.length<raw.length-6400);assertEquals(1,r.gain,0);
    }
}
