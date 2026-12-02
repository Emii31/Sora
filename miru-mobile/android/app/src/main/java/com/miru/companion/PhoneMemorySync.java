package com.miru.companion;

import android.content.Context;
import android.os.Looper;
import com.chaquo.python.Python;
import org.json.JSONObject;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

/** Internal foreground adapter. Never expose this object to a WebView. */
public final class PhoneMemorySync implements AutoCloseable {
    private final LocalPhoneActionClient client;
    private final PrivatePairingStore store;
    private static final int MAX_STATE=256*1024;

    public PhoneMemorySync(Context context,String expectedProfile) throws Exception {
        client=LocalPhoneActionClient.current(context,expectedProfile);
        String suffix=namespace(expectedProfile);
        store=new PrivatePairingStore(context,"sora.memory.sync."+suffix,"sora-memory-sync-"+suffix+".bin");
    }
    static String namespace(String profile) throws Exception {
        if (profile==null || profile.isEmpty() || profile.length()>1024) throw new IOException("Invalid local profile");
        byte[] hash=MessageDigest.getInstance("SHA-256").digest(profile.getBytes(StandardCharsets.UTF_8));
        StringBuilder hex=new StringBuilder();for(byte value:hash) hex.append(String.format("%02x",value&255));
        return hex.toString();
    }
    public void check() throws Exception {
        if (!client.active()) throw new IOException("Phone-local sync account changed");
    }
    public String load() throws Exception {
        check();JSONObject value=store.load();check();
        if (value==null) return null;
        String text=value.toString();
        if (text.getBytes(StandardCharsets.UTF_8).length>MAX_STATE) throw new IOException("Encrypted sync state too large");
        return text;
    }
    public void save(String text) throws Exception {
        check();
        if (text==null || text.getBytes(StandardCharsets.UTF_8).length>MAX_STATE) throw new IOException("Invalid sync state size");
        store.save(new JSONObject(text));check();
    }
    public void erase() throws Exception { check();store.clear();check(); }
    public String request(String method,String route,String payload) throws Exception {
        check();return client.memorySyncRequest(method,route,"null".equals(payload)?null:new JSONObject(payload)).toString();
    }
    private JSONObject run(String operation,Object... args) throws Exception {
        if (Looper.myLooper()==Looper.getMainLooper()) throw new IOException("Run memory sync off the UI thread");
        synchronized (PhoneMemorySync.class) {
            check();
            if (!MiruPythonRuntime.isReady() || !Python.isStarted()) throw new IOException("Start Sora's local backend first");
            // Verify the live full-owner bearer before decrypting a scoped credential.
            client.memorySyncRequest("GET","identity",null);
            Object[] bound=new Object[args.length+1];bound[0]=this;System.arraycopy(args,0,bound,1,args.length);
            JSONObject result=new JSONObject(Python.getInstance().getModule("android_memory_sync")
                    .callAttr(operation,bound).toString());
            check();return result;
        }
    }
    public JSONObject enroll(String invitation,String origin,String pem,String fingerprint,String name) throws Exception {
        return run("enroll_json",invitation,origin,pem,fingerprint,name);
    }
    public JSONObject resume() throws Exception { return run("resume_json"); }
    public JSONObject status() throws Exception { return run("status_json"); }
    public JSONObject previewEnrollment(String bundle,String fingerprint,String name) throws Exception {
        return run("preview_enrollment_json",bundle,fingerprint,name);
    }
    public JSONObject syncOnce(String datasets) throws Exception { return run("sync_once_json",datasets); }
    public JSONObject forgetLocalProfile() throws Exception { return run("forget_local_profile_json"); }
    @Override public void close() { client.close(); }
}
