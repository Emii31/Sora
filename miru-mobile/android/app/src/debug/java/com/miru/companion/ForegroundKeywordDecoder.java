package com.miru.companion;

import android.content.Context;
import java.util.function.BooleanSupplier;

/** Optional owner-accepted wake detector; utterance recognition remains unchanged. */
public interface ForegroundKeywordDecoder extends AutoCloseable {
    boolean accept(byte[] pcm,int length)throws Exception;
    void reset()throws Exception;
    void close()throws Exception;
    static ForegroundKeywordDecoder create(Context context,BooleanSupplier active)throws Exception{
        return (ForegroundKeywordDecoder)Class.forName("com.miru.companion.CustomWakeDecoder")
            .getConstructor(Context.class,BooleanSupplier.class).newInstance(context,active);
    }
}
