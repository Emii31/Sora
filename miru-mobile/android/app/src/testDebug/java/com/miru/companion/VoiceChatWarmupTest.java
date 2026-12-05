package com.miru.companion;
import org.junit.Test;
import static org.junit.Assert.*;
import java.net.*;
import java.io.IOException;
import java.util.concurrent.atomic.*;

public class VoiceChatWarmupTest {
    private static final class Fake extends HttpURLConnection {
        boolean disconnected,requested;
        Fake()throws Exception{super(new URL("http://127.0.0.1:5001/api/client/voice/warmup"));}
        public void connect(){} public boolean usingProxy(){return false;}
        public void disconnect(){disconnected=true;}
        public int getResponseCode(){requested=true;return 200;}
    }
    @Test public void usesAuthenticatedBoundedPostAndClosesConnection()throws Exception {
        Fake c=new Fake();AtomicReference<HttpURLConnection> tracked=new AtomicReference<>();
        assertEquals(200,VoiceChatWarmup.run("synthetic-token","synthetic-secret",()->true,tracked::set,()->c));
        assertEquals("POST",c.getRequestMethod());assertFalse(c.getInstanceFollowRedirects());
        assertEquals("Bearer synthetic-token",c.getRequestProperty("Authorization"));
        assertEquals("synthetic-secret",c.getRequestProperty("X-Miru-Client-Secret"));
        assertEquals(20000,c.getReadTimeout());assertTrue(c.requested);assertTrue(c.disconnected);assertNull(tracked.get());
    }
    @Test public void inactiveOrRevokedOwnerNeverSendsWarmup()throws Exception {
        AtomicBoolean active=new AtomicBoolean(false);AtomicInteger opened=new AtomicInteger();Fake c=new Fake();
        assertEquals(-1,VoiceChatWarmup.run("token","secret",active::get,x->{},()->{opened.incrementAndGet();return c;}));
        assertEquals(0,opened.get());active.set(true);
        assertEquals(-1,VoiceChatWarmup.run("token","secret",active::get,x->{if(x!=null)active.set(false);},()->c));
        assertFalse(c.requested);assertTrue(c.disconnected);
    }
}
