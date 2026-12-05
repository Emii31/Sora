package com.miru.companion;

import org.junit.Test;
import static org.junit.Assert.*;
import java.util.Map;

public class BackgroundVoiceSessionTest {
    private BackgroundVoiceSession.Power battery(int percent, int charge) {
        return new BackgroundVoiceSession.Power(percent, charge, true, false);
    }
    @Test public void acceptsOnlyBoundedOwnerChoicesAndExpiresAtExactDeadline() {
        for (int minutes : new int[]{15, 60}) {
            BackgroundVoiceSession s = new BackgroundVoiceSession(minutes, 100, battery(80, 4000000));
            assertFalse(s.expired(100 + minutes * 60000L - 1));
            assertTrue(s.expired(100 + minutes * 60000L));
            assertTrue(s.expired(99));
        }
        for (int minutes : new int[]{0, -1, 1, 30, 61, Integer.MAX_VALUE}) {
            try { BackgroundVoiceSession.durationMillis(minutes); fail(); } catch (IllegalArgumentException expected) {}
        }
        try { new BackgroundVoiceSession(60, Long.MAX_VALUE, battery(80, 4000000)); fail(); }
        catch (IllegalArgumentException expected) {}
    }
    @Test public void recordsOnlySupportedCountersAndWholeDeviceDrain() {
        BackgroundVoiceSession s = new BackgroundVoiceSession(60, 100, battery(80, 4000000));
        s.wake(); s.wake(); s.reply(200); s.reply(422); s.reply(500); s.captureNoSpeech();
        Map<String,Object> r = s.finish(60100, "owner_stop", battery(79, 3990000));
        assertEquals(60000L, r.get("elapsed_ms")); assertEquals(2, r.get("wake_count"));
        assertEquals(1, r.get("reply_count")); assertEquals(1, r.get("no_speech_count"));
        assertEquals(10000, r.get("device_charge_drop_uah")); assertEquals(1, r.get("device_battery_percent_drop"));
        assertEquals(true, r.get("whole_device_battery_measurement"));
        assertEquals(16, r.size()); assertEquals(2, r.get("version")); assertEquals(1, r.get("capture_no_speech_count"));
        s.reply(200); s.wake(); assertEquals(1, r.get("reply_count"));
        try { s.finish(60101, "owner_stop", battery(79, 3990000)); fail(); } catch (IllegalStateException expected) {}
    }
    @Test public void chargingAndUnknownSamplesCannotClaimDrain() {
        for (BackgroundVoiceSession.Power middle : new BackgroundVoiceSession.Power[]{
                new BackgroundVoiceSession.Power(80, 4000000, true, true),
                new BackgroundVoiceSession.Power(null, null, false, false)}) {
            BackgroundVoiceSession s = new BackgroundVoiceSession(15, 0, battery(80, 4000000));
            s.observe(middle);
            Map<String,Object> r = s.finish(1000, "owner_stop", battery(79, 3990000));
            assertEquals(true, r.get("charging_or_unknown_during_session"));
            assertNull(r.get("device_charge_drop_uah")); assertNull(r.get("device_battery_percent_drop"));
        }
    }
    @Test public void unsupportedOrIncreasingGaugeIsUnknownAndTimeoutIsDistinct() {
        BackgroundVoiceSession s = new BackgroundVoiceSession(15, 0, battery(80, 4000000));
        Map<String,Object> r = s.finish(900000, "service_stopped", battery(81, 4001000));
        assertEquals("time_limit", r.get("stop_reason"));
        assertNull(r.get("device_charge_drop_uah")); assertNull(r.get("device_battery_percent_drop"));
        BackgroundVoiceSession.Power p = new BackgroundVoiceSession.Power(-1, Integer.MIN_VALUE, true, false);
        assertNull(p.percent); assertNull(p.chargeUah);
        try { new BackgroundVoiceSession(15, 0, p).finish(1, "raw user text", p); fail(); }
        catch (IllegalArgumentException expected) {}
    }
}
