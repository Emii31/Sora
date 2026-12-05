package com.miru.companion;

import android.Manifest;
import android.app.Activity;
import android.os.Bundle;
import android.content.pm.PackageManager;
import android.media.*;
import android.view.HapticFeedbackConstants;
import android.widget.*;
import java.io.*;
import java.util.concurrent.*;

/** One owner-consented clip, fresh offline package only. No backend or model startup. */
public final class SpeechLevelProbeActivity extends Activity {
    private volatile boolean foreground, recording, cancelled;
    private volatile AudioRecord microphone;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private TextView state;
    private Button record, erase;
    private File target;
    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        if(!getPackageName().equals("com.miru.companion") || !new File(getFilesDir(),"sora-voice-level-test-only").isFile()
                || checkSelfPermission(Manifest.permission.INTERNET)==PackageManager.PERMISSION_GRANTED) { finish(); return; }
        target=new File(getFilesDir(),"consented-question.pcm");
        LinearLayout layout=new LinearLayout(this);layout.setOrientation(LinearLayout.VERTICAL);layout.setPadding(36,80,36,20);
        state=new TextView(this);state.setText("One private question, maximum 8 seconds. No uploads. Tap Record, wait for Recording, speak, then tap Stop.");
        record=new Button(this);record.setText("Record one question");
        erase=new Button(this);erase.setText("Delete diagnostic recording");erase.setEnabled(target.exists());
        record.setEnabled(!target.exists() && !getPreferences(0).getBoolean("clip_consumed",false));
        record.setOnClickListener(v->{
            if(recording){recording=false;return;}
            if(!foreground || target.exists() || getPreferences(0).getBoolean("clip_consumed",false))return;
            if(checkSelfPermission(Manifest.permission.RECORD_AUDIO)!=PackageManager.PERMISSION_GRANTED){
                requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO},55);return;
            }
            cancelled=false;recording=true;record.setEnabled(false);state.setText("Opening microphone…");
            worker.execute(this::capture);
        });
        erase.setOnClickListener(v->{if(!recording && (!target.exists() || target.delete())){state.setText("Diagnostic recording deleted.");erase.setEnabled(false);record.setEnabled(false);}});
        layout.addView(state);layout.addView(record);layout.addView(erase);setContentView(layout);
    }
    private void capture() {
        boolean saved=false;AudioRecord mic=null;
        try {
            int min=AudioRecord.getMinBufferSize(16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT);
            if(min<=0)throw new IOException("Microphone unavailable");
            mic=new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION,16000,AudioFormat.CHANNEL_IN_MONO,AudioFormat.ENCODING_PCM_16BIT,Math.max(min,10240));
            microphone=mic;if(!foreground || cancelled)throw new IOException("Cancelled");
            mic.startRecording();if(mic.getRecordingState()!=AudioRecord.RECORDSTATE_RECORDING)throw new IOException("Microphone not recording");
            runOnUiThread(()->{if(recording && foreground){record.setText("Stop recording");record.setEnabled(true);state.setText("Recording — say your question now.");record.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS);}});
            ByteArrayOutputStream audio=new ByteArrayOutputStream();byte[] frame=new byte[5120];
            while(recording && foreground && !cancelled && audio.size()<256000) {
                int n=mic.read(frame,0,Math.min(frame.length,256000-audio.size()));
                if(n<=0 || n%2!=0)throw new IOException("Recording interrupted");audio.write(frame,0,n);
            }
            if(!cancelled && audio.size()>=4800) {
                try(FileOutputStream out=new FileOutputStream(target,false)){audio.writeTo(out);out.getFD().sync();}
                getPreferences(0).edit().putBoolean("clip_consumed",true).apply();
                saved=true;
            }
        } catch(Exception error) { if(target.exists())target.delete(); }
        finally {
            recording=false;microphone=null;
            if(mic!=null){try{mic.stop();}catch(RuntimeException ignored){}mic.release();}
            final boolean completed=saved;
            runOnUiThread(()->{if(isDestroyed())return;record.setEnabled(false);erase.setEnabled(completed);state.setText(completed?"Question saved privately. Ready for local checks; no second recording needed.":"No complete recording saved.");});
        }
    }
    @Override public void onRequestPermissionsResult(int code,String[] p,int[] results) {
        super.onRequestPermissionsResult(code,p,results);
        if(code==55)state.setText("If microphone access is allowed, tap Record one question again. Recording has not started.");
    }
    @Override protected void onResume(){super.onResume();foreground=true;}
    @Override protected void onPause(){foreground=false;if(recording){cancelled=true;recording=false;AudioRecord m=microphone;if(m!=null)try{m.stop();}catch(RuntimeException ignored){}}super.onPause();}
    @Override protected void onDestroy(){worker.shutdown();super.onDestroy();}
}
