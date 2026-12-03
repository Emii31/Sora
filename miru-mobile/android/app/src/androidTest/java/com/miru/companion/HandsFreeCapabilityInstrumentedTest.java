package com.miru.companion;

import android.Manifest;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.speech.*;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

/** Capability metadata only: no audio capture, recognition start or download. */
@RunWith(AndroidJUnit4.class)
public final class HandsFreeCapabilityInstrumentedTest {
    private boolean english(List<String> langs){for(String s:langs)if(s.equalsIgnoreCase("en")||s.toLowerCase(java.util.Locale.ROOT).startsWith("en-"))return true;return false;}
    @Test public void probeWithoutMicrophone()throws Exception{
        Context c=InstrumentationRegistry.getInstrumentation().getTargetContext();
        assertEquals("com.miru.companion",c.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_speech_capability"));
        assertTrue(new File(c.getFilesDir(),"sora-speech-capability-test-only").isFile());
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        assertFalse(new File(c.getFilesDir(),"debug-voice").exists());
        JSONObject report=new JSONObject().put("sdk",Build.VERSION.SDK_INT).put("microphone_permission_granted",false)
            .put("audio_recorded",false).put("recognition_started",false).put("model_download_requested",false)
            .put("generic_recognizer_created",false).put("daily_app_or_data_accessed",false)
            .put("continuous_wake_support_proven",false);
        boolean available=Build.VERSION.SDK_INT>=31 && SpeechRecognizer.isOnDeviceRecognitionAvailable(c);
        report.put("recognition_service_available",SpeechRecognizer.isRecognitionAvailable(c))
            .put("on_device_service_available",available).put("support_query_completed",false);
        if(available && Build.VERSION.SDK_INT>=33){
            CountDownLatch done=new CountDownLatch(1);AtomicReference<SpeechRecognizer> recognizer=new AtomicReference<>();
            AtomicReference<RecognitionSupport> support=new AtomicReference<>();AtomicReference<Integer> error=new AtomicReference<>();
            AtomicReference<String> refused=new AtomicReference<>();
            try{
                InstrumentationRegistry.getInstrumentation().runOnMainSync(()->{
                    try{
                        SpeechRecognizer r=SpeechRecognizer.createOnDeviceSpeechRecognizer(c);recognizer.set(r);
                        r.setRecognitionListener(new RecognitionListener(){
                            public void onReadyForSpeech(Bundle p){} public void onBeginningOfSpeech(){} public void onRmsChanged(float v){}
                            public void onBufferReceived(byte[] b){} public void onEndOfSpeech(){} public void onError(int e){}
                            public void onResults(Bundle b){} public void onPartialResults(Bundle b){} public void onEvent(int t,Bundle b){}
                        });
                        Intent request=new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                            .putExtra(RecognizerIntent.EXTRA_LANGUAGE,"en-US")
                            .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                            .putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE,true);
                        r.checkRecognitionSupport(request,c.getMainExecutor(),new RecognitionSupportCallback(){
                            public void onSupportResult(RecognitionSupport value){support.set(value);done.countDown();}
                            public void onError(int value){error.set(value);done.countDown();}
                        });
                    }catch(RuntimeException value){refused.set(value.getClass().getSimpleName());done.countDown();}
                });
                boolean completed=done.await(15,TimeUnit.SECONDS);report.put("support_query_completed",completed);
                if(support.get()!=null){
                    RecognitionSupport value=support.get();report.put("english_offline_installed",english(value.getInstalledOnDeviceLanguages()))
                        .put("english_offline_pending",english(value.getPendingOnDeviceLanguages()))
                        .put("english_offline_supported",english(value.getSupportedOnDeviceLanguages()));
                }
                if(error.get()!=null)report.put("support_error_code",error.get());
                if(refused.get()!=null)report.put("support_query_refused",refused.get());
            }finally{
                InstrumentationRegistry.getInstrumentation().runOnMainSync(()->{if(recognizer.get()!=null)recognizer.get().destroy();});
            }
        }
        assertNotEquals(PackageManager.PERMISSION_GRANTED,c.checkSelfPermission(Manifest.permission.RECORD_AUDIO));
        try(FileOutputStream out=new FileOutputStream(new File(c.getFilesDir(),"speech-capability-report.json"))){out.write(report.toString().getBytes(StandardCharsets.UTF_8));}
    }
}
