package com.miru.companion;

import android.content.Context;
import android.util.AtomicFile;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import org.json.JSONObject;

/** Replaces only the last non-content report in private, OS-clearable cache. */
final class BackgroundVoiceSessionEvidence {
    static final String NAME = "background-voice-last-session.json";
    static boolean save(Context context, Map<String, Object> report) {
        AtomicFile file = new AtomicFile(new File(context.getCacheDir(), NAME));
        FileOutputStream out = null;
        try {
            out = file.startWrite();
            out.write(new JSONObject(report).toString().getBytes(StandardCharsets.UTF_8));
            file.finishWrite(out);
            return true;
        } catch (IOException | RuntimeException error) {
            if (out != null) file.failWrite(out);
            return false;
        }
    }
}
