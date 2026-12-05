package com.miru.companion;

import android.content.Context;

/** Optional foreground-only microphone owner, absent from ordinary builds. */
interface ForegroundWakeInput extends AutoCloseable {
    interface Listener {
        boolean active();
        void state(String value);
        void wake();
        void clip(byte[] pcm);
        void noSpeech();
        void failed();
    }
    boolean active();
    void resume();
    void close();
    static ForegroundWakeInput create(Context context,Listener listener)throws Exception {
        return (ForegroundWakeInput)Class.forName("com.miru.companion.VoskForegroundWake")
                .getConstructor(Context.class,Listener.class).newInstance(context,listener);
    }
}
