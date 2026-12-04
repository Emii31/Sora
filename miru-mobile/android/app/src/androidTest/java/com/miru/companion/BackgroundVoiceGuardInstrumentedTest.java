package com.miru.companion;

import android.Manifest;
import android.content.*;
import android.content.pm.*;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.io.*;
import java.lang.reflect.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

/** Fresh disposable package only: never starts a microphone or native voice worker. */
@RunWith(AndroidJUnit4.class)
public final class BackgroundVoiceGuardInstrumentedTest {
    private Context disposable() {
        Context c = InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion", c.getPackageName());
        assertEquals("1", InstrumentationRegistry.getArguments().getString("sora_disposable_background_voice"));
        assertTrue(new File(c.getFilesDir(), "sora-background-voice-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED, c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        assertFalse(new File(c.getFilesDir(), "debug-voice/qwen.gguf").exists());
        return c;
    }
    private Method method(Class<?> type, String name, Class<?>... args) throws Exception {
        Method method = type.getDeclaredMethod(name, args); method.setAccessible(true); return method;
    }
    @Test public void busyAndClosedRuntimeCannotDeleteAnotherOwnersFiles() throws Exception {
        Context c = disposable();
        Class<?> lease = c.getClassLoader().loadClass("com.miru.companion.VoiceRuntimeLease");
        Class<?> runtime = c.getClassLoader().loadClass("com.miru.companion.DebugVoiceRuntime");
        Method acquire = method(lease, "tryAcquire"), release = method(lease, "close");
        Method start = method(runtime, "start", String.class, boolean.class), close = method(runtime, "close");
        Constructor<?> constructor = runtime.getDeclaredConstructor(Context.class); constructor.setAccessible(true);
        Object held = acquire.invoke(null); assertNotNull(held);
        File work = new File(c.getFilesDir(), "debug-voice"); assertTrue(work.mkdir() || work.isDirectory());
        File pcm = new File(work, "utterance.pcm"), nonce = new File(c.getCacheDir(), "debug-voice-session");
        byte[] sentinel = "synthetic-owner-sentinel".getBytes(StandardCharsets.US_ASCII);
        Files.write(pcm.toPath(), sentinel); Files.write(nonce.toPath(), sentinel);
        Object rejected = constructor.newInstance(c), replacement = null;
        try {
            try { start.invoke(rejected, "synthetic-unused-token", false); fail("Concurrent owner accepted"); }
            catch (InvocationTargetException e) { assertTrue(e.getCause() instanceof IOException); }
            close.invoke(rejected); close.invoke(rejected);
            assertArrayEquals(sentinel, Files.readAllBytes(pcm.toPath()));
            assertArrayEquals(sentinel, Files.readAllBytes(nonce.toPath()));
            assertNull(acquire.invoke(null));
            release.invoke(held); replacement = acquire.invoke(null); assertNotNull(replacement);
            close.invoke(rejected); assertNull(acquire.invoke(null));
            try { start.invoke(rejected, "synthetic-unused-token", false); fail("Closed runtime reopened"); }
            catch (InvocationTargetException e) { assertTrue(e.getCause() instanceof IOException); }
        } finally {
            release.invoke(held); if (replacement != null) release.invoke(replacement);
            assertTrue(pcm.delete()); assertTrue(nonce.delete());
        }
        Object missingModels = constructor.newInstance(c);
        try { start.invoke(missingModels, "synthetic-unused-token", false); fail("Missing models accepted"); }
        catch (InvocationTargetException e) { assertTrue(e.getCause() instanceof IOException); }
        Object next = acquire.invoke(null); assertNotNull(next); release.invoke(next);
        assertFalse(new File(work, "sopro-runtime.json").exists());
    }
    @Test public void serviceIsPrivateAndUnissuedStartCannotCapture() throws Exception {
        Context c = disposable();
        ComponentName component = new ComponentName(c, "com.miru.companion.BackgroundVoiceService");
        ServiceInfo info = c.getPackageManager().getServiceInfo(component, 0);
        assertFalse(info.exported); assertTrue(info.enabled);
        assertEquals(ServiceInfo.FOREGROUND_SERVICE_TYPE_MICROPHONE, info.getForegroundServiceType());
        Class<?> service = c.getClassLoader().loadClass(component.getClassName());
        try {
            c.startService(new Intent().setComponent(component).setAction("com.miru.companion.voice.START").putExtra("ticket", "unissued"));
            Thread.sleep(1000);
        } catch (IllegalStateException deniedByAndroid) {
            // Android may refuse any background service launch; no permission is granted to bypass it.
        }
        assertFalse((Boolean) method(service, "engaged").invoke(null));
        assertNotEquals(PackageManager.PERMISSION_GRANTED, c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        assertFalse(new File(c.getFilesDir(), "custom-wake").exists());
        assertFalse(new File(c.getFilesDir(), "debug-voice/sopro-runtime.json").exists());
        c.stopService(new Intent().setComponent(component));
    }
}
