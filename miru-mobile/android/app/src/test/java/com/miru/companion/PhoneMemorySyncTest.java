package com.miru.companion;

import org.junit.Test;
import static org.junit.Assert.*;

public class PhoneMemorySyncTest {
    @Test public void namespaceBindsCompleteLocalProfileWithoutPrivateText() throws Exception {
        String a=PhoneMemorySync.namespace("local-origin-account-a");
        assertTrue(a.matches("[a-f0-9]{64}"));
        assertEquals(a,PhoneMemorySync.namespace("local-origin-account-a"));
        assertNotEquals(a,PhoneMemorySync.namespace("local-origin-account-b"));
        assertNotEquals(a,PhoneMemorySync.namespace("other-origin-account-a"));
    }
    @Test public void invalidNamespaceNeverCreatesAPath() throws Exception {
        for (String value:new String[]{null,"",new String(new char[1025])}) {
            try { PhoneMemorySync.namespace(value);fail("Invalid profile accepted"); }
            catch (java.io.IOException expected) { }
        }
    }
}
