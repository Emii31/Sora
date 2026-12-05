package com.miru.companion;

import java.net.*;
import java.io.IOException;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;

/** Same local authenticated no-history-write warmup used by the foreground screen. */
final class VoiceChatWarmup {
    interface Factory { HttpURLConnection open() throws IOException; }
    static int run(String token, String secret, BooleanSupplier active, Consumer<HttpURLConnection> track) {
        return run(token,secret,active,track,() -> (HttpURLConnection)new URL("http://127.0.0.1:5001/api/client/voice/warmup").openConnection(Proxy.NO_PROXY));
    }
    static int run(String token, String secret, BooleanSupplier active, Consumer<HttpURLConnection> track, Factory factory) {
        if(token==null || token.isEmpty() || secret==null || secret.isEmpty() || !active.getAsBoolean())return -1;
        HttpURLConnection c=null;
        try {
            c=factory.open();track.accept(c);
            c.setInstanceFollowRedirects(false);c.setConnectTimeout(1500);c.setReadTimeout(20000);
            c.setRequestMethod("POST");c.setRequestProperty("Authorization","Bearer "+token);
            c.setRequestProperty("X-Miru-Client-Secret",secret);
            if(!active.getAsBoolean())return -1;
            return c.getResponseCode();
        } catch(IOException | RuntimeException ignored) { return -1; }
        finally { if(c!=null)c.disconnect();track.accept(null); }
    }
}
