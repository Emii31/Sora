package com.miru.companion;

import android.content.Context;
import android.content.pm.PackageManager;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import com.chaquo.python.Python;
import com.chaquo.python.PyObject;
import com.chaquo.python.android.AndroidPlatform;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.UUID;
import org.json.*;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public final class PhoneCodingInstrumentedTest {
    private static final String BASE="http://127.0.0.1:15062";
    private PyObject scope;
    private Context context() {
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_coding"));
        assertTrue(new File(c.getFilesDir(),"sora-code-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission("android.permission.RECORD_AUDIO"));
        PhoneCodeSandbox.initialize(c);PhoneCodingModel.initialize(c);return c;
    }
    private String bootstrap(Context c)throws Exception {
        if(!Python.isStarted())Python.start(new AndroidPlatform(c));
        Python.getInstance().getModule("java").callAttr("jclass","com.miru.companion.PhoneCodeSandbox").callAttr("initialize",c);
        Python.getInstance().getModule("java").callAttr("jclass","com.miru.companion.PhoneCodingModel").callAttr("initialize",c);
        String secret=UUID.randomUUID().toString();
        Python.getInstance().getModule("miru_android_runtime").callAttr("start",c.getFilesDir().getAbsolutePath(),15062,secret);
        HttpURLConnection connection=(HttpURLConnection)new URL(BASE+"/api/client/local/start").openConnection(Proxy.NO_PROXY);
        try {
            connection.setRequestMethod("POST");connection.setDoOutput(true);connection.setReadTimeout(20000);
            connection.setRequestProperty("Content-Type","application/json");connection.setRequestProperty("X-Miru-Client-Secret",secret);
            try(OutputStream out=connection.getOutputStream()){out.write("{}".getBytes(StandardCharsets.UTF_8));}
            assertEquals(200,connection.getResponseCode());
            try(InputStream in=connection.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                byte[] bytes=new byte[2048];int n;while((n=in.read(bytes))!=-1){assertTrue(out.size()+n<16384);out.write(bytes,0,n);}
                return new JSONObject(out.toString("UTF-8")).getString("token");
            }
        } finally {connection.disconnect();}
    }
    private void fixture()throws Exception {
        try(InputStream in=InstrumentationRegistry.getInstrumentation().getContext().getAssets().open("coding_checks.py");ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] bytes=new byte[4096];int n;while((n=in.read(bytes))!=-1)out.write(bytes,0,n);
            scope=Python.getInstance().getBuiltins().callAttr("dict");
            Python.getInstance().getModule("builtins").callAttr("exec",out.toString("UTF-8"),scope);
        }
    }
    @Test public void generateTestRepairAndRollback()throws Exception {
        Context c=context();JSONObject report;
        try {
            assertEquals("42",PhoneCodeSandbox.evaluate("JSON.stringify(6*7)"));
            assertEquals("[\"undefined\",\"undefined\",\"undefined\",\"undefined\",\"undefined\"]",
                PhoneCodeSandbox.evaluate("JSON.stringify([typeof fetch,typeof require,typeof process,typeof Java,typeof XMLHttpRequest])"));
            PhoneCodeSandbox.evaluate("globalThis.probeSecret=123; 'done'");
            assertEquals("undefined",PhoneCodeSandbox.evaluate("typeof probeSecret"));
            long started=android.os.SystemClock.elapsedRealtime();
            try {PhoneCodeSandbox.evaluate("while(true){}");fail("Unbounded code completed");}catch(java.util.concurrent.TimeoutException expected){}
            assertTrue(android.os.SystemClock.elapsedRealtime()-started<8000);
            assertEquals("42",PhoneCodeSandbox.evaluate("JSON.stringify(21*2)"));
            String token=bootstrap(c);fixture();
            report=new JSONObject(scope.callAttr("get","qualify").callAttr("__call__",BASE,token).toString());
            report.put("isolated_js_execution",true).put("no_network_or_host_api_bridge",true)
                .put("fresh_global_state_per_run",true).put("runaway_code_terminated_and_recovered",true)
                .put("process_id_before_restart",android.os.Process.myPid())
                .put("real_owner_data_accessed",false).put("microphone_used",false).put("speaker_used",false);
            Files.write(new File(c.getFilesDir(),"coding-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
        } finally {PhoneCodingModel.stop();}
    }
    @Test public void activeCodeSurvivesProcessRestart()throws Exception {
        Context c=context();JSONObject report=new JSONObject(new String(Files.readAllBytes(new File(c.getFilesDir(),"coding-report.json").toPath()),StandardCharsets.UTF_8));
        assertNotEquals(report.getInt("process_id_before_restart"),android.os.Process.myPid());
        try {
            String token=bootstrap(c);fixture();
            assertEquals(true,scope.callAttr("get","restarted").callAttr("__call__",BASE,token,report.getString("active_digest")).toBoolean());
            report.put("actual_process_restart_persistence",true);report.remove("process_id_before_restart");
            Files.write(new File(c.getFilesDir(),"coding-report.json").toPath(),report.toString().getBytes(StandardCharsets.UTF_8));
        } finally {PhoneCodingModel.stop();}
    }
}
