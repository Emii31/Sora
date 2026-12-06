package com.miru.companion;
import org.junit.Test;
import static org.junit.Assert.*;

public class SkillTemplateTest {
    @Test public void templatesRemainPendingAndOnlyChooseSupportedCapabilities(){
        SkillTemplate text=new SkillTemplate("skill-test"," Packing "," Items ","Ignored",false);
        assertEquals("pending",text.definition.status);assertEquals("text.checklist",text.definition.capability);
        assertEquals("Packing",text.definition.name);assertEquals("Items",text.definition.heading);assertEquals("",text.definition.title);
        assertEquals("notes.checklist",new SkillTemplate("note","Packing","","Shopping",true).definition.capability);
    }
    @Test public void invalidMetadataNeverCreatesAnUnboundedProposal(){
        try{new SkillTemplate("../code","Name","","",false);fail();}catch(IllegalArgumentException expected){}
        try{new SkillTemplate("safe"," ","","",false);fail();}catch(IllegalArgumentException expected){}
        try{new SkillTemplate("safe","Name","","",true);fail();}catch(IllegalArgumentException expected){}
        try{new SkillTemplate("safe","Name","x".repeat(81),"Title",true);fail();}catch(IllegalArgumentException expected){}
    }
    @Test public void serverVersionAndApprovalDoNotChangeTheReviewedTemplate(){
        SkillTemplate draft=new SkillTemplate("safe","Name","Heading","Title",true);
        assertTrue(draft.matches(new SkillReview("safe",2,"b".repeat(64),draft.definition.name,draft.definition.description,"notes.checklist","Heading","Title","approved")));
        assertFalse(draft.matches(new SkillReview("safe",2,"b".repeat(64),draft.definition.name,draft.definition.description,"notes.checklist","Heading","Different","pending")));
    }
}
