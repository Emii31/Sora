package com.miru.companion;
import org.junit.Test;
import static org.junit.Assert.*;
import java.util.UUID;

public class SkillInvocationTest {
    private SkillReview review(String status){return new SkillReview("test",1,"a".repeat(64),"Test","Format supplied text","text.checklist","","",status);}
    @Test public void exactInputAndRetryIdentityAreStable(){
        String id=UUID.randomUUID().toString(),input="  Tea 🌸\r\nCharger\t\n";
        SkillInvocation a=new SkillInvocation(review("approved"),input,id),b=new SkillInvocation(review("approved"),input,id);
        assertEquals(input,a.input);assertEquals(id,a.requestId);assertTrue(a.sameRequest(b));assertEquals(a.inputDigest(),b.inputDigest());
        assertFalse(a.sameRequest(new SkillInvocation(review("approved"),input+" ",id)));
        assertFalse(a.sameRequest(new SkillInvocation(review("approved"),input,UUID.randomUUID().toString())));
    }
    @Test public void utf8HashMatchesKnownSha256(){
        assertEquals("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",new SkillInvocation(review("approved"),"abc",UUID.randomUUID().toString()).inputDigest());
    }
    @Test public void invalidInputNeverGetsTruncatedOrNormalized(){
        for(String input:new String[]{"", " \r\n\t", "x".repeat(4097),"\ud800","x\u0000y","x\u007fy"}){
            try{new SkillInvocation(review("approved"),input,UUID.randomUUID().toString());fail();}catch(IllegalArgumentException expected){}
        }
        assertEquals(4096,new SkillInvocation(review("approved"),"🌸".repeat(4096),UUID.randomUUID().toString()).input.codePointCount(0,8192));
    }
    @Test public void pendingSkillsAndInvalidRequestIdsAreRefused(){
        try{new SkillInvocation(review("pending"),"Tea",UUID.randomUUID().toString());fail();}catch(IllegalArgumentException expected){}
        try{new SkillInvocation(review("approved"),"Tea","new-request");fail();}catch(IllegalArgumentException expected){}
    }
}
