package com.miru.companion;

import static org.junit.Assert.*;

import java.io.IOException;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.atomic.AtomicBoolean;

import org.junit.Test;

public class ReminderDeliveryTest {
    private static final ReminderDelivery.Item ITEM = new ReminderDelivery.Item("id", "delivery", "Tea", "lease");

    static final class Fake implements ReminderDelivery.Transport, ReminderDelivery.Notifications {
        final List<String> events = new ArrayList<>();
        final Set<String> ledger;
        boolean allowed = true, postFails = false, saveFails = false, ackFails = false;
        Fake() { this(new HashSet<>()); }
        Fake(Set<String> ledger) { this.ledger = ledger; }
        public List<ReminderDelivery.Item> claim() { events.add("claim"); return java.util.Collections.singletonList(ITEM); }
        public void acknowledge(ReminderDelivery.Item item) throws IOException {
            events.add("ack"); if (ackFails) throw new IOException("offline");
        }
        public boolean permitted() { return allowed; }
        public boolean wasPosted(String id) { return ledger.contains(id); }
        public void post(ReminderDelivery.Item item) throws IOException {
            events.add("post"); if (postFails) throw new IOException("permission");
        }
        public void remember(String id) throws IOException {
            events.add("save"); if (saveFails) throw new IOException("disk"); ledger.add(id);
        }
    }

    @Test public void successfulPostPersistsBeforeAck() throws Exception {
        Fake fake = new Fake();
        assertEquals(1, ReminderDelivery.tick(fake, fake, () -> true));
        assertEquals(java.util.Arrays.asList("claim", "post", "save", "ack"), fake.events);
    }

    @Test public void blockedNotificationsNeverClaimOrAcknowledge() throws Exception {
        Fake fake = new Fake(); fake.allowed = false;
        assertEquals(0, ReminderDelivery.tick(fake, fake, () -> true));
        assertTrue(fake.events.isEmpty());
    }

    @Test public void stoppedSessionNeverClaims() throws Exception {
        Fake fake = new Fake();
        assertEquals(0, ReminderDelivery.tick(fake, fake, () -> false));
        assertTrue(fake.events.isEmpty());
    }

    @Test public void postFailureDoesNotPersistOrAck() throws Exception {
        Fake fake = new Fake(); fake.postFails = true;
        try { ReminderDelivery.tick(fake, fake, () -> true); fail(); } catch (IOException expected) { }
        assertEquals(java.util.Arrays.asList("claim", "post"), fake.events);
        assertTrue(fake.ledger.isEmpty());
    }

    @Test public void receiptFailureDoesNotAck() throws Exception {
        Fake fake = new Fake(); fake.saveFails = true;
        try { ReminderDelivery.tick(fake, fake, () -> true); fail(); } catch (IOException expected) { }
        assertFalse(fake.events.contains("ack"));
        assertTrue(fake.ledger.isEmpty());
    }

    @Test public void lostAckAndConsumerRestartDoNotPostAgain() throws Exception {
        Fake first = new Fake(); first.ackFails = true;
        try { ReminderDelivery.tick(first, first, () -> true); fail(); } catch (IOException expected) { }
        Fake restarted = new Fake(first.ledger);
        assertEquals(1, ReminderDelivery.tick(restarted, restarted, () -> true));
        assertEquals(java.util.Arrays.asList("claim", "ack"), restarted.events);
    }

    @Test public void sessionChangeBetweenClaimAndDisplayPreventsPosting() throws Exception {
        Fake fake = new Fake();
        AtomicBoolean initial = new AtomicBoolean(true);
        assertEquals(0, ReminderDelivery.tick(fake, fake, () -> initial.getAndSet(false)));
        assertEquals(java.util.Collections.singletonList("claim"), fake.events);
    }

    @Test public void localOriginCannotRedirectCredentialsToRemoteOrArbitraryPaths() {
        assertEquals("http://127.0.0.1:5001", ReminderDelivery.localOrigin("http://127.0.0.1:5001/"));
        for (String url : new String[]{"http://example.com:5001", "http://127.0.0.1.evil:5001",
                "http://user@127.0.0.1:5001", "http://127.0.0.1:5001/other", "http://127.0.0.1:5001?x=1"}) {
            try { ReminderDelivery.localOrigin(url); fail(url); } catch (IllegalArgumentException expected) { }
        }
    }
}
