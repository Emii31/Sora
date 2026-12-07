package com.miru.companion;

import android.content.Context;
import android.util.Log;

import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicBoolean;

final class MiruPythonRuntime {
    private static final String TAG = "MiruPythonRuntime";
    private static final ExecutorService EXECUTOR = Executors.newSingleThreadExecutor();
    private static final AtomicBoolean STARTING = new AtomicBoolean(false);
    private static volatile boolean ready = false;
    private static volatile String launchUrl = "";
    private static volatile String lastError = "";

    interface StartCallback {
        void onReady(String url);
        void onError(String message);
    }

    private MiruPythonRuntime() {}

    static void start(Context context, StartCallback callback) {
        Context appContext = context.getApplicationContext();
        PhoneCodeSandbox.initialize(appContext);
        PhoneCodingModel.initialize(appContext);
        if (ready && !launchUrl.isEmpty()) {
            // The embedded backend survives Activity recreation (for example
            // while granting MediaProjection). Its active account may have
            // changed since the initial /login URL was cached, so always ask
            // the live Python runtime for the current destination.
            callback.onReady(getLaunchUrl());
            return;
        }
        if (!STARTING.compareAndSet(false, true)) {
            EXECUTOR.execute(() -> waitForStart(callback));
            return;
        }
        EXECUTOR.execute(() -> {
            try {
                if (!Python.isStarted()) {
                    Python.start(new AndroidPlatform(appContext));
                }
                PyObject module = Python.getInstance().getModule("miru_android_runtime");
                String clientSecret = MiruProfileStore.getOrCreateClientSecret(appContext);
                PyObject result = module.callAttr(
                    "start", appContext.getFilesDir().getAbsolutePath(), BuildConfig.SORA_EMBEDDED_PORT, clientSecret);
                org.json.JSONObject state = new org.json.JSONObject(result.toString());
                launchUrl = state.optString("launch_url", "http://127.0.0.1:"+BuildConfig.SORA_EMBEDDED_PORT+"/login?android=1");
                if (PhoneCodingModel.hasModel()) {
                    try {
                        String connection = PhoneCodingModel.connection();
                        module.callAttr("configure_phone_local_provider", connection);
                        Log.i(TAG, "Phone-local Qwen provider restored");
                    } catch (Throwable modelError) {
                        Log.e(TAG, "Phone-local Qwen provider could not start", modelError);
                    }
                }
                lastError = "";
                ready = true;
                Log.i(TAG, "Embedded backend ready at " + state.optString("base_url"));
                callback.onReady(launchUrl);
            } catch (Throwable error) {
                ready = false;
                lastError = error.getMessage() == null ? error.toString() : error.getMessage();
                Log.e(TAG, "Embedded Python backend failed", error);
                callback.onError(lastError);
            } finally {
                STARTING.set(false);
            }
        });
    }

    private static void waitForStart(StartCallback callback) {
        for (int i = 0; i < 300; i++) {
            if (ready && !launchUrl.isEmpty()) {
                callback.onReady(getLaunchUrl());
                return;
            }
            if (!STARTING.get()) break;
            try { Thread.sleep(50); } catch (InterruptedException ignored) {
                Thread.currentThread().interrupt();
                break;
            }
        }
        callback.onError(lastError.isEmpty() ? "Sora local backend did not start" : lastError);
    }

    static boolean isReady() {
        return ready;
    }

    static String getLaunchUrl() {
        if (!ready || !Python.isStarted()) return launchUrl;
        try {
            PyObject module = Python.getInstance().getModule("miru_android_runtime");
            org.json.JSONObject state = new org.json.JSONObject(
                module.callAttr("get_state").toString());
            launchUrl = state.optString("launch_url", launchUrl);
        } catch (Throwable error) {
            Log.w(TAG, "Unable to refresh embedded launch URL", error);
        }
        return launchUrl;
    }

    static String configurePhoneLocalModel() throws Exception {
        String connection = PhoneCodingModel.connection();
        if (!Python.isStarted()) throw new IllegalStateException("Embedded Python backend is not ready");
        PyObject module = Python.getInstance().getModule("miru_android_runtime");
        module.callAttr("configure_phone_local_provider", connection);
        return connection;
    }

    static void clearClientSession() {
        if (!Python.isStarted()) return;
        try {
            PyObject module = Python.getInstance().getModule("miru_android_runtime");
            module.callAttr("clear_client_session");
            launchUrl = "http://127.0.0.1:"+BuildConfig.SORA_EMBEDDED_PORT+"/login?android=1";
            Log.i(TAG, "Embedded client session cleared");
        } catch (Throwable error) {
            Log.e(TAG, "Unable to clear embedded client session", error);
        }
    }
}
