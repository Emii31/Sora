package com.miru.companion;

import java.util.LinkedHashMap;
import java.util.Map;

/** Monotonic limits and non-content evidence. No Android, account or microphone access. */
final class BackgroundVoiceSession {
    static final class Power {
        final Integer percent, chargeUah;
        final boolean known, plugged;
        Power(Integer percent, Integer chargeUah, boolean known, boolean plugged) {
            this.percent = percent != null && percent >= 0 && percent <= 100 ? percent : null;
            this.chargeUah = chargeUah != null && chargeUah >= 0 ? chargeUah : null;
            this.known = known; this.plugged = plugged;
        }
    }
    final int minutes;
    final long started, deadline;
    private final Power initial;
    private boolean powerContaminated, finished;
    private int wakes, replies, noSpeech, captureNoSpeech;

    static long durationMillis(int minutes) {
        if (minutes != 15 && minutes != 60) throw new IllegalArgumentException("Choose 15 or 60 minutes");
        return minutes * 60_000L;
    }
    BackgroundVoiceSession(int minutes, long now, Power initial) {
        long duration = durationMillis(minutes);
        if (now < 0 || now > Long.MAX_VALUE - duration || initial == null) throw new IllegalArgumentException("Invalid session clock/sample");
        this.minutes = minutes; this.started = now; this.deadline = now + duration; this.initial = initial;
        observe(initial);
    }
    boolean expired(long now) { return now < started || now >= deadline; }
    synchronized void observe(Power power) {
        if (!finished) powerContaminated |= !power.known || power.plugged;
    }
    synchronized void wake() { if (!finished) wakes++; }
    synchronized void captureNoSpeech() { if (!finished) captureNoSpeech++; }
    synchronized void reply(int code) {
        if (!finished) { if (code == 200) replies++; else if (code == 422) noSpeech++; }
    }
    synchronized Map<String, Object> finish(long now, String reason, Power end) {
        if (finished) throw new IllegalStateException("Session evidence already finalized");
        if (!java.util.Arrays.asList("owner_stop", "time_limit", "account_changed", "permission_or_notifications",
                "audio_interruption", "startup_failed", "microphone_unavailable", "turn_failed", "service_stopped").contains(reason)) {
            throw new IllegalArgumentException("Invalid stop reason");
        }
        observe(end); finished = true;
        Map<String, Object> result = new LinkedHashMap<>();
        result.put("version", 2); result.put("requested_minutes", minutes);
        result.put("elapsed_ms", Math.max(0, now - started));
        result.put("stop_reason", expired(now) ? "time_limit" : reason);
        result.put("wake_count", wakes); result.put("reply_count", replies); result.put("no_speech_count", noSpeech);
        result.put("capture_no_speech_count", captureNoSpeech);
        result.put("start_battery_percent", initial.percent); result.put("end_battery_percent", end.percent);
        result.put("start_device_charge_uah", initial.chargeUah); result.put("end_device_charge_uah", end.chargeUah);
        result.put("charging_or_unknown_during_session", powerContaminated);
        result.put("device_charge_drop_uah", !powerContaminated && initial.chargeUah != null && end.chargeUah != null
                && initial.chargeUah >= end.chargeUah ? initial.chargeUah - end.chargeUah : null);
        result.put("device_battery_percent_drop", !powerContaminated && initial.percent != null && end.percent != null
                && initial.percent >= end.percent ? initial.percent - end.percent : null);
        result.put("whole_device_battery_measurement", true);
        return java.util.Collections.unmodifiableMap(result);
    }
}
