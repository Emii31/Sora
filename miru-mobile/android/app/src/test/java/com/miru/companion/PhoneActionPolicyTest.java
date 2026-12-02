package com.miru.companion;

import static org.junit.Assert.*;
import org.junit.Test;

public class PhoneActionPolicyTest {
    private static final String ID="00000000-0000-4000-8000-000000000001";
    private static final String DIGEST=new String(new char[64]).replace('\0','a');
    @Test public void recipientNameIsPartOfTheReviewedSnapshot() {
        PhoneActionPolicy.Preview named=new PhoneActionPolicy.Preview(ID,"call","+12025550100","",DIGEST,"draft",1,2000,"Amma");
        PhoneActionPolicy.Preview changed=new PhoneActionPolicy.Preview(ID,"call","+12025550100","",DIGEST,"draft",1,2000,"Other");
        PhoneActionPolicy.Preview legacy=new PhoneActionPolicy.Preview(ID,"call","+12025550100","",DIGEST,"draft",1,2000);
        assertEquals("Amma",named.recipientLabel);assertEquals("",legacy.recipientLabel);
        assertFalse(named.samePayload(changed));assertFalse(named.samePayload(legacy));
    }
    @Test public void onlyDialAndComposerActionsExist() {
        assertEquals("android.intent.action.DIAL",PhoneActionPolicy.action("call"));
        assertEquals("android.intent.action.SENDTO",PhoneActionPolicy.action("sms"));
        assertEquals("tel:+12025550100",PhoneActionPolicy.uri("call","+12025550100"));
        assertEquals("smsto:+12025550100",PhoneActionPolicy.uri("sms","+12025550100"));
        for (String kind:new String[]{"send","ACTION_CALL","shell","","https"}) {
            try { PhoneActionPolicy.action(kind); fail("Unsupported action accepted"); }
            catch (IllegalArgumentException expected) { }
        }
    }
    @Test public void rejectsUriInjectionAndControlText() {
        for (String number:new String[]{"911","tel:+12025550100","+12025550100?body=x","+12025550100;123","*123#"}) {
            try { PhoneActionPolicy.payload("call",number,""); fail("Invalid number accepted"); }
            catch (IllegalArgumentException expected) { }
        }
        for (String message:new String[]{"","a\0b","a\tb","\ud800"}) {
            try { PhoneActionPolicy.payload("sms","+12025550100",message); fail("Invalid SMS accepted"); }
            catch (IllegalArgumentException expected) { }
        }
        PhoneActionPolicy.payload("sms","+12025550100","Tea\nচা");
        String emoji=new String(Character.toChars(0x1f600));
        StringBuilder text=new StringBuilder();
        for (int i=0;i<1000;i++) text.append(emoji);
        PhoneActionPolicy.payload("sms","+12025550100",text.toString());
    }
    @Test public void previewExpiryAndPayloadComparisonAreExact() {
        PhoneActionPolicy.Preview first=new PhoneActionPolicy.Preview(ID,"sms","+12025550100","Tea",DIGEST,"draft",1,2000);
        PhoneActionPolicy.Preview confirmed=new PhoneActionPolicy.Preview(ID,"sms","+12025550100","Tea",DIGEST,"confirmed",2,2000);
        assertTrue(first.samePayload(confirmed));
        assertTrue(first.live(1999)); assertFalse(first.live(2000));
        PhoneActionPolicy.Preview changed=new PhoneActionPolicy.Preview(ID,"sms","+12025550101","Tea",DIGEST,"confirmed",2,2000);
        assertFalse(first.samePayload(changed));
        try { new PhoneActionPolicy.Preview(ID,"sms","+12025550100","Tea",DIGEST,"released",3,2000); fail("Released request reviewable"); }
        catch (IllegalArgumentException expected) { }
    }
}
