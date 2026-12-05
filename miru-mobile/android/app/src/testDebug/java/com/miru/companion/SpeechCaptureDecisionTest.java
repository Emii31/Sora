package com.miru.companion;
import org.junit.Test;
import static org.junit.Assert.*;
public class SpeechCaptureDecisionTest {
    private byte[] active(int size) {
        byte[] pcm=new byte[size];
        for(int i=1600;i<Math.min(size/2,17600);i++) {
            int x=(int)(800*Math.sin(i*2*Math.PI*180/16000));pcm[i*2]=(byte)x;pcm[i*2+1]=(byte)(x>>8);
        }return pcm;
    }
    @Test public void earlyEndpointWordsCannotSendAnEmptyWakeTail() {
        assertEquals(SpeechCaptureDecision.State.WAIT,SpeechCaptureDecision.evaluate(new byte[12800],true,true).state);
        assertEquals(SpeechCaptureDecision.State.NO_SPEECH,SpeechCaptureDecision.evaluate(new byte[192000],true,true).state);
    }
    @Test public void mainRecognizerCanReceiveStrongActivityWithoutEndpointWords() {
        SpeechCaptureDecision d=SpeechCaptureDecision.evaluate(active(64000),true,false);
        assertEquals(SpeechCaptureDecision.State.ACCEPT,d.state);assertTrue(d.prepared.preparedVoiced>=10);
        assertEquals(SpeechCaptureDecision.State.WAIT,SpeechCaptureDecision.evaluate(active(64000),false,true).state);
        assertEquals(SpeechCaptureDecision.State.ACCEPT,SpeechCaptureDecision.evaluate(active(320000),false,true).state);
    }
    @Test public void constantHumAndSingleImpulseDoNotBecomeQuestions() {
        byte[] hum=new byte[192000],click=new byte[192000];
        for(int j=0;j<hum.length;j+=2){hum[j]=(byte)144;hum[j+1]=1;}
        click[30000]=(byte)255;click[30001]=127;
        assertEquals(SpeechCaptureDecision.State.NO_SPEECH,SpeechCaptureDecision.evaluate(hum,true,false).state);
        assertEquals(SpeechCaptureDecision.State.NO_SPEECH,SpeechCaptureDecision.evaluate(click,true,false).state);
    }
}
