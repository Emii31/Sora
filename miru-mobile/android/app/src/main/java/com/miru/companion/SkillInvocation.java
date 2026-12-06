package com.miru.companion;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Locale;

/** Exact input and stable retry identity; never silently normalized or regenerated. */
final class SkillInvocation {
    final SkillReview review;
    final String input,requestId;
    SkillInvocation(SkillReview review,String input,String requestId) {
        if(review==null || !"approved".equals(review.status))throw new IllegalArgumentException("Approve the reviewed skill first");
        if(input==null || input.trim().isEmpty() || input.codePointCount(0,input.length())>4096)throw new IllegalArgumentException("Enter 1 to 4096 characters");
        for(int i=0;i<input.length();i++) {
            char c=input.charAt(i);
            if(Character.isHighSurrogate(c)){if(++i>=input.length() || !Character.isLowSurrogate(input.charAt(i)))throw new IllegalArgumentException("Invalid Unicode");}
            else if(Character.isLowSurrogate(c) || c==127 || (c<32 && c!='\n' && c!='\r' && c!='\t'))throw new IllegalArgumentException("Unsupported input character");
        }
        this.review=review;this.input=input;this.requestId=PhoneActionPolicy.uuid(requestId);
    }
    String inputDigest() {
        try {
            StringBuilder out=new StringBuilder();
            for(byte b:MessageDigest.getInstance("SHA-256").digest(input.getBytes(StandardCharsets.UTF_8)))out.append(String.format(Locale.ROOT,"%02x",b&255));
            return out.toString();
        }catch(java.security.NoSuchAlgorithmException impossible){throw new IllegalStateException(impossible);}
    }
    boolean sameRequest(SkillInvocation value) {
        return value!=null && review.samePayload(value.review) && input.equals(value.input) && requestId.equals(value.requestId);
    }
}
