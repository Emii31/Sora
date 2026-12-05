package com.miru.companion;

/** Endpoint words are hints, not the authoritative transcript from the main recognizer. */
final class SpeechCaptureDecision {
    enum State { WAIT, ACCEPT, NO_SPEECH }
    final State state;
    final SpeechInputLeveler.Result prepared;
    private SpeechCaptureDecision(State state, SpeechInputLeveler.Result prepared) {this.state=state;this.prepared=prepared;}
    static SpeechCaptureDecision evaluate(byte[] pcm, boolean endpoint, boolean endpointWords) {
        if(pcm.length<4800)return new SpeechCaptureDecision(State.WAIT,null);
        SpeechInputLeveler.Result prepared=SpeechInputLeveler.prepare(pcm);
        boolean activity=prepared.preparedVoiced>=6 && (endpointWords || (prepared.contrastingActivity && prepared.preparedVoiced>=10));
        if(activity && (endpoint || pcm.length==320000))return new SpeechCaptureDecision(State.ACCEPT,prepared);
        if(!activity && pcm.length>=192000)return new SpeechCaptureDecision(State.NO_SPEECH,prepared);
        return new SpeechCaptureDecision(State.WAIT,prepared);
    }
}
