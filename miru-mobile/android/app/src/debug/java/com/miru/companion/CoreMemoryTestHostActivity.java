package com.miru.companion;
import android.app.Activity;
import android.os.Bundle;
import android.widget.TextView;
import java.io.File;

/** Guarded disposable-test host only, never a launcher or release component. */
public final class CoreMemoryTestHostActivity extends Activity {
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        if(!"com.miru.companion".equals(getPackageName()) || !getIntent().getBooleanExtra("disposable_memory_test",false)
                || !new File(getFilesDir(),"sora-core-memory-test-only").isFile()){finish();return;}
        TextView text=new TextView(this);text.setText("Synthetic memory correction test");setContentView(text);
    }
}
