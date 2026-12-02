package com.miru.companion;
import org.junit.Test;
import static org.junit.Assert.*;

public class CoreMemoryEditTest {
    @Test public void exactUnicodeAndWhitespacePreserved(){
        CoreMemoryEdit value=new CoreMemoryEdit("human","  Original\n",0,4);
        assertEquals("  🌸\n",value.validate("  🌸\n"));assertEquals("",value.validate(""));
        assertEquals("About you",value.title());
        assertEquals("Our relationship",new CoreMemoryEdit("persona","",2,5000).title());
    }
    @Test public void invalidTextNeverTruncated(){
        CoreMemoryEdit value=new CoreMemoryEdit("human","",1,1);
        for(String text:new String[]{null,"ab","\ud800"}){
            try{value.validate(text);fail("Invalid draft accepted");}catch(IllegalArgumentException expected){}
        }
    }
    @Test public void invalidBlockMetadataRefused(){
        for(String key:new String[]{null,"other","../human"}){
            try{new CoreMemoryEdit(key,"",0,5000);fail();}catch(IllegalArgumentException expected){}
        }
        for(long revision:new long[]{-1,Long.MAX_VALUE}){
            try{new CoreMemoryEdit("human","",revision,5000);fail();}catch(IllegalArgumentException expected){}
        }
    }
}
