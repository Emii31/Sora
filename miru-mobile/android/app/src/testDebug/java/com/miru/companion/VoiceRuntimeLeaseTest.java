package com.miru.companion;

import org.junit.Test;
import static org.junit.Assert.*;

public class VoiceRuntimeLeaseTest {
    @Test public void excludesSecondOwnerAndStaleCloseCannotReleaseNewOwner() {
        VoiceRuntimeLease first = VoiceRuntimeLease.tryAcquire();
        assertNotNull(first);
        VoiceRuntimeLease second = null;
        try {
            assertNull(VoiceRuntimeLease.tryAcquire());
            first.close();
            second = VoiceRuntimeLease.tryAcquire();
            assertNotNull(second);
            first.close();
            assertNull(VoiceRuntimeLease.tryAcquire());
        } finally { first.close(); if (second != null) second.close(); }
        VoiceRuntimeLease next = VoiceRuntimeLease.tryAcquire();
        assertNotNull(next); next.close();
    }
    @Test public void competingThreadsHaveOnlyOneOwner() throws Exception {
        java.util.concurrent.CountDownLatch start = new java.util.concurrent.CountDownLatch(1);
        java.util.concurrent.CountDownLatch attempted = new java.util.concurrent.CountDownLatch(8);
        java.util.concurrent.atomic.AtomicInteger successes = new java.util.concurrent.atomic.AtomicInteger();
        Thread[] threads = new Thread[8];
        for (int i=0;i<threads.length;i++) {
            threads[i] = new Thread(() -> {
                try { start.await(); } catch (InterruptedException e) { throw new AssertionError(e); }
                VoiceRuntimeLease lease = VoiceRuntimeLease.tryAcquire();
                if (lease != null) successes.incrementAndGet();
                attempted.countDown();
                try { assertTrue(attempted.await(3, java.util.concurrent.TimeUnit.SECONDS)); }
                catch (InterruptedException e) { throw new AssertionError(e); }
                finally { if (lease != null) lease.close(); }
            });
            threads[i].start();
        }
        start.countDown();
        for (Thread thread : threads) thread.join(4000);
        assertEquals(1, successes.get());
        VoiceRuntimeLease next = VoiceRuntimeLease.tryAcquire(); assertNotNull(next); next.close();
    }
}
