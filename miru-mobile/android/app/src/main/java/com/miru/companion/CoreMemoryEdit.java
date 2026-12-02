package com.miru.companion;

import java.nio.charset.StandardCharsets;

/** Exact core-block snapshot; character limits match Python Unicode counting. */
final class CoreMemoryEdit {
    final String block,content;
    final long revision;
    final int limit;
    CoreMemoryEdit(String block,String content,long revision,int limit) {
        if (!("human".equals(block)||"persona".equals(block)) || revision<0 || revision>=Long.MAX_VALUE
                || limit<1 || limit>100000 || content==null || !StandardCharsets.UTF_8.newEncoder().canEncode(content)) {
            throw new IllegalArgumentException("Invalid saved memory");
        }
        this.block=block;this.content=content;this.revision=revision;this.limit=limit;
    }
    String title(){return "human".equals(block)?"About you":"Our relationship";}
    String validate(String draft) {
        if(draft==null || !StandardCharsets.UTF_8.newEncoder().canEncode(draft)
                || draft.codePointCount(0,draft.length())>limit) {
            throw new IllegalArgumentException("Use at most "+limit+" characters of valid text.");
        }
        return draft; // No trimming or normalization of owner memory.
    }
}
