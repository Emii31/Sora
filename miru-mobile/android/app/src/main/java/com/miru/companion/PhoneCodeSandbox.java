package com.miru.companion;

import android.content.Context;
import android.os.Looper;
import androidx.javascriptengine.IsolateStartupParameters;
import androidx.javascriptengine.JavaScriptIsolate;
import androidx.javascriptengine.JavaScriptSandbox;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import com.google.common.util.concurrent.ListenableFuture;

/** Generated programs execute in an OS-separated JS sandbox, never the app interpreter. */
public final class PhoneCodeSandbox {
    private static volatile Context application;
    private static final Semaphore gate = new Semaphore(1);
    private PhoneCodeSandbox() {}
    public static void initialize(Context context) { application = context.getApplicationContext(); }

    public static String evaluate(String script) throws Exception {
        if (Looper.myLooper() == Looper.getMainLooper()) throw new IllegalStateException("Use a coding worker");
        if (script == null || script.getBytes(StandardCharsets.UTF_8).length > 49152)
            throw new IllegalArgumentException("Code input exceeds the execution limit");
        Context context = application;
        if (context == null || !JavaScriptSandbox.isSupported())
            throw new IllegalStateException("Phone code sandbox unavailable");
        if (!gate.tryAcquire(3, TimeUnit.SECONDS)) throw new IllegalStateException("Code sandbox busy");
        try {
            // No app bridges, named owner data, filesystem handles or permissions are supplied.
            ListenableFuture<JavaScriptSandbox> connection = JavaScriptSandbox.createConnectedInstanceAsync(context);
            JavaScriptSandbox connected;
            try { connected = connection.get(10, TimeUnit.SECONDS); }
            catch (TimeoutException | InterruptedException error) {
                connection.addListener(() -> {
                    try { connection.get().close(); } catch (Exception ignored) { }
                }, Runnable::run);
                if (error instanceof InterruptedException) Thread.currentThread().interrupt();
                throw error;
            }
            try (JavaScriptSandbox sandbox = connected) {
                if (!sandbox.isFeatureSupported(JavaScriptSandbox.JS_FEATURE_ISOLATE_MAX_HEAP_SIZE)
                        || !sandbox.isFeatureSupported(JavaScriptSandbox.JS_FEATURE_EVALUATE_WITHOUT_TRANSACTION_LIMIT))
                    throw new IllegalStateException("Bounded code isolation is unsupported");
                IsolateStartupParameters limits = new IsolateStartupParameters();
                limits.setMaxHeapSizeBytes(16L * 1024 * 1024);
                limits.setMaxEvaluationReturnSizeBytes(16384);
                try (JavaScriptIsolate isolate = sandbox.createIsolate(limits)) {
                    String result = isolate.evaluateJavaScriptAsync(script).get(2, TimeUnit.SECONDS);
                    if (result.getBytes(StandardCharsets.UTF_8).length > 16384)
                        throw new IllegalStateException("Code output exceeds the execution limit");
                    return result;
                }
            }
        } finally { gate.release(); }
    }
}
