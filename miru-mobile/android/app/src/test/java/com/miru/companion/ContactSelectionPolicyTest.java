package com.miru.companion;

import static org.junit.Assert.*;
import org.junit.Test;

public class ContactSelectionPolicyTest {
    @Test public void bridgeRequiresTheBoundNumericLoopbackAppPage() {
        String base="http://127.0.0.1:5001";
        assertTrue(ContactSelectionPolicy.localAppPage(base+"/app?android=1",base));
        for(String page:new String[]{"https://example.com/app","http://localhost:5001/app",base+"/login",
                "http://127.0.0.1:5002/app","http://user@127.0.0.1:5001/app",base+"/app/../other"}) {
            assertFalse(page,ContactSelectionPolicy.localAppPage(page,base));
        }
    }
    @Test public void selectedUriMustIdentifyOneContentRow() {
        ContactSelectionPolicy.selectedUri("content://com.android.contacts/data/phones/123");
        ContactSelectionPolicy.selectedUri("content://com.miru.companion.test.selectedcontacts/row/1");
        for(String value:new String[]{"content://com.android.contacts/data/phones","content://provider/row/",
                "http://example.com/row/1","file:///data/1","content://user@provider/row/1",
                "content://provider/row/1?all=true","content://provider/row/1#x","content://provider/row/../1",
                "content://provider/row/%2e%2e/1"}) {
            try{ContactSelectionPolicy.selectedUri(value);fail(value);}catch(IllegalArgumentException expected){}
        }
    }
    @Test public void missingCountryCodeIsNotGuessed() {
        assertEquals("+12025550100",ContactSelectionPolicy.numberForReview("+1 (202) 555-0100",""));
        assertEquals("+12025550100",ContactSelectionPolicy.numberForReview("2025550100","+12025550100"));
        assertEquals("02025550100",ContactSelectionPolicy.numberForReview("02025550100",""));
        try{ContactSelectionPolicy.internationalNumber("02025550100");fail();}catch(IllegalArgumentException expected){}
        assertEquals("+12025550100",ContactSelectionPolicy.internationalNumber("+12025550100"));
    }
    @Test public void validatesUnicodeNameAndAliasWithoutTruncation() {
        assertEquals("মা",ContactSelectionPolicy.label(" মা ",false));
        assertEquals("",ContactSelectionPolicy.label(" ",true));
        for(String value:new String[]{"","a\nb","\ud800",new String(new char[81]).replace('\0','a')}) {
            try{ContactSelectionPolicy.label(value,false);fail();}catch(IllegalArgumentException expected){}
        }
    }
}
