package com.miru.companion;

import android.content.Context;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;
import java.io.File;
import java.lang.reflect.Constructor;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.KeyStore;
import javax.crypto.SecretKey;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;
import static org.junit.Assert.*;

/** Synthetic encrypted-state storage only; no Activity, contacts, mic or sync. */
@RunWith(AndroidJUnit4.class)
public class MemorySyncStoreInstrumentedTest {
    private static final String NAME="sora-memory-sync-qualification.bin";
    private static final String ALIAS="sora.memory.sync.qualification";
    private static final String SECRET="synthetic-memory-sync-secret-not-a-real-credential";
    public static final class FixtureBridge {
        public boolean erased;
        public void check() { }
        public String request(String method,String route,String payload) {
            assertEquals("GET",method);assertEquals("identity",route);assertEquals("null",payload);
            return "{\"replica_id\":\"synthetic-not-used-for-forget\",\"peers\":[]}";
        }
        public void erase() { erased=true; }
    }
    private Context context() {
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_sync_store_test"));
        assertTrue(new File(c.getFilesDir(),"sora-sync-store-test-only").isFile());return c;
    }
    private Object store(String alias,String filename)throws Exception {
        Class<?> type=context().getClassLoader().loadClass("com.miru.companion.PrivatePairingStore");
        Constructor<?> ctor=type.getDeclaredConstructor(Context.class,String.class,String.class);
        ctor.setAccessible(true);return ctor.newInstance(context(),alias,filename);
    }
    private Object call(Object object,String name,Class<?>[] types,Object...args)throws Exception {
        Method method=object.getClass().getDeclaredMethod(name,types);method.setAccessible(true);return method.invoke(object,args);
    }
    private JSONObject payload()throws Exception {
        return new JSONObject().put("token",SECRET).put("phase","pending").put("ca_pem","SYNTHETIC CA TEXT");
    }
    @Test public void encryptedStoreIntegrityAndAccountSeparation()throws Exception {
        Object store=store(ALIAS,NAME);JSONObject original=payload();
        call(store,"save",new Class<?>[]{JSONObject.class},original);
        File file=new File(context().getNoBackupFilesDir(),NAME);assertTrue(file.isFile());
        byte[] encrypted=Files.readAllBytes(file.toPath());
        String bytes=new String(encrypted,StandardCharsets.ISO_8859_1);
        assertFalse(bytes.contains(SECRET));assertFalse(bytes.contains("SYNTHETIC CA TEXT"));
        assertEquals(original.toString(),call(store,"load",new Class<?>[0]).toString());
        KeyStore keys=KeyStore.getInstance("AndroidKeyStore");keys.load(null);
        SecretKey key=(SecretKey)keys.getKey(ALIAS,null);assertNotNull(key);assertNull(key.getEncoded());
        byte[] corrupt=encrypted.clone();corrupt[corrupt.length-1]^=1;Files.write(file.toPath(),corrupt);
        try { call(store,"load",new Class<?>[0]);fail("Tampered state accepted"); }
        catch(java.lang.reflect.InvocationTargetException expected) { assertNotNull(expected.getCause()); }
        Files.write(file.toPath(),encrypted);
        Object other=store(ALIAS+".other","sora-memory-sync-other.bin");
        assertNull(call(other,"load",new Class<?>[0]));
        call(other,"save",new Class<?>[]{JSONObject.class},new JSONObject().put("synthetic","other-account"));
        Files.copy(file.toPath(),new File(context().getNoBackupFilesDir(),"sora-memory-sync-other.bin").toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        try { call(other,"load",new Class<?>[0]);fail("Other account key decrypted copied state"); }
        catch(java.lang.reflect.InvocationTargetException expected) { assertNotNull(expected.getCause()); }
        Files.write(new File(context().getFilesDir(),"sora-sync-store-pid").toPath(),Integer.toString(android.os.Process.myPid()).getBytes(StandardCharsets.UTF_8));
    }
    @Test public void encryptedPendingStateSurvivesProcessRestart()throws Exception {
        String prior=new String(Files.readAllBytes(new File(context().getFilesDir(),"sora-sync-store-pid").toPath()),StandardCharsets.UTF_8);
        assertNotEquals(Integer.parseInt(prior),android.os.Process.myPid());
        Object store=store(ALIAS,NAME);
        assertEquals(payload().toString(),call(store,"load",new Class<?>[0]).toString());
        call(store,"clear",new Class<?>[0]);assertNull(call(store,"load",new Class<?>[0]));
        assertFalse(new File(context().getNoBackupFilesDir(),NAME).exists());
    }
    @Test public void pythonAdapterLoadsAndCallsNativeBridge()throws Exception {
        Context c=context();if (!Python.isStarted()) Python.start(new AndroidPlatform(c));
        FixtureBridge bridge=new FixtureBridge();
        String summary=Python.getInstance().getModule("android_memory_sync")
                .callAttr("forget_local_profile_json",bridge).toString();
        JSONObject result=new JSONObject(summary);
        assertTrue(bridge.erased);assertTrue(result.getBoolean("ok"));
        assertFalse(result.getBoolean("remote_credential_revoked"));
        assertFalse(result.getBoolean("peer_trust_removed"));
        assertFalse(summary.contains(SECRET));
    }
}
