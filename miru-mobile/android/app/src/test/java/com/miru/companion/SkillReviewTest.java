package com.miru.companion;
import org.junit.Test;
import static org.junit.Assert.*;

public class SkillReviewTest {
    private SkillReview value(String id,long version,String digest,String name,String capability,String heading,String title,String status) {
        return new SkillReview(id,version,digest,name,"A supported reusable skill",capability,heading,title,status);
    }
    private SkillReview sample(String status){return value("tea-list",1,"a".repeat(64),"Tea list","notes.checklist","Tea","Shopping",status);}
    @Test public void immutablePayloadSurvivesApprovalOnly(){
        SkillReview pending=sample("pending"),approved=sample("approved");assertTrue(pending.samePayload(approved));
        assertEquals("/api/skill-proposals/tea-list/1",pending.path());assertTrue(pending.effect().contains("only when explicitly run"));
    }
    @Test public void changedPayloadOrVersionRequiresReview(){
        SkillReview a=sample("pending");
        assertFalse(a.samePayload(value("tea-list",2,"a".repeat(64),"Tea list","notes.checklist","Tea","Shopping","pending")));
        assertFalse(a.samePayload(value("tea-list",1,"b".repeat(64),"Tea list","notes.checklist","Tea","Shopping","pending")));
        assertFalse(a.samePayload(value("tea-list",1,"a".repeat(64),"Tea list","notes.checklist","Tea","Different note","pending")));
        assertFalse(a.samePayload(null));
    }
    @Test public void pathInjectionAndInvalidVersionsAreRefused(){
        for(String id:new String[]{"../run","https://example.com","a/b","a?confirm=true","A", ""}){
            try{value(id,1,"a".repeat(64),"Name","text.checklist","","","pending");fail();}catch(IllegalArgumentException expected){}
        }
        try{value("safe",0,"a".repeat(64),"Name","text.checklist","","","pending");fail();}catch(IllegalArgumentException expected){}
    }
    @Test public void unsupportedCodeAndMalformedTextAreRefused(){
        for(String capability:new String[]{"shell","python","http","unknown"}){
            try{value("safe",1,"a".repeat(64),"Name",capability,"","","pending");fail();}catch(IllegalArgumentException expected){}
        }
        for(String title:new String[]{"", "x".repeat(121),"\ud800","line\nbreak"}){
            try{value("safe",1,"a".repeat(64),"Name","notes.checklist","",title,"pending");fail();}catch(IllegalArgumentException expected){}
        }
    }
    @Test public void unicodeUnitsAndTextOnlyEffectArePreserved(){
        SkillReview s=value("safe",1,"a".repeat(64),"🌸".repeat(80),"text.checklist","","","approved");
        assertTrue(s.effect().contains("does not save"));assertEquals(80,s.name.codePointCount(0,s.name.length()));
    }
}
