package com.miru.companion;

import static org.junit.Assert.*;
import org.junit.Test;

public class LocalPhoneActionClientProtocolTest {
    @Test public void creationAccepts201OnlyAtTheContactImportEndpoint() {
        assertTrue(LocalPhoneActionClient.acceptsStatus("POST","/api/local-contacts",201));
        assertTrue(LocalPhoneActionClient.acceptsStatus("POST","/api/local-contacts",200));
        assertFalse(LocalPhoneActionClient.acceptsStatus("GET","/api/local-contacts",201));
        assertFalse(LocalPhoneActionClient.acceptsStatus("POST","/api/phone-drafts/local/id/release",201));
        for(int status:new int[]{301,400,401,403,409,500})
            assertFalse(LocalPhoneActionClient.acceptsStatus("POST","/api/local-contacts",status));
    }
}
