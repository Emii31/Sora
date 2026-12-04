package com.miru.companion;

import org.junit.Test;
import static org.junit.Assert.*;

public class BackgroundVoiceAdmissionTest {
    @Test public void requiresVisiblePermittedActiveOwner() {
        for (boolean[] flags : new boolean[][]{{false,true,true},{true,false,true},{true,true,false}}) {
            BackgroundVoiceAdmission gate = new BackgroundVoiceAdmission();
            try { gate.issue(0, flags[0],flags[1],flags[2]); fail(); } catch (IllegalStateException expected) {}
            assertFalse(gate.consume("missing",1,true));
        }
    }
    @Test public void ticketsAreSingleUseAndExpire() {
        BackgroundVoiceAdmission gate = new BackgroundVoiceAdmission();
        String ticket = gate.issue(100,true,true,true);
        try { gate.issue(101,true,true,true); fail(); } catch (IllegalStateException expected) {}
        assertTrue(gate.consume(ticket,3099,true));
        assertFalse(gate.consume(ticket,3099,true));
        ticket = gate.issue(4000,true,true,true);
        assertFalse(gate.consume(ticket,7000,true));
    }
    @Test public void wrongTicketRevocationAndCancelConsumeAuthority() {
        BackgroundVoiceAdmission gate = new BackgroundVoiceAdmission();
        String ticket = gate.issue(0,true,true,true);
        assertFalse(gate.consume("wrong",1,true));
        assertFalse(gate.consume(ticket,1,true));
        ticket = gate.issue(10,true,true,true);
        assertFalse(gate.consume(ticket,11,false));
        assertFalse(gate.consume(ticket,11,true));
        ticket = gate.issue(20,true,true,true); gate.cancel();
        assertFalse(gate.consume(ticket,21,true));
    }
}
