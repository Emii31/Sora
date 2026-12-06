package com.miru.companion;

/** Immutable owner-review snapshot. Approval never executes a skill. */
final class SkillReview {
    final String id,digest,name,description,capability,heading,title,status;
    final long version;
    static String identity(String id) {
        if(id==null || !id.matches("[a-z][a-z0-9-]{0,47}"))throw new IllegalArgumentException("Invalid skill ID");
        return id;
    }
    static long version(long value) {if(value<1)throw new IllegalArgumentException("Invalid skill version");return value;}
    private static String text(String value,int limit,boolean empty) {
        if(value==null || (!empty && value.isEmpty()) || value.codePointCount(0,value.length())>limit)
            throw new IllegalArgumentException("Invalid skill text");
        for(int i=0;i<value.length();i++) {
            char c=value.charAt(i);
            if(Character.isHighSurrogate(c)) {if(++i>=value.length() || !Character.isLowSurrogate(value.charAt(i)))throw new IllegalArgumentException("Invalid Unicode");}
            else if(Character.isLowSurrogate(c) || Character.isISOControl(c))throw new IllegalArgumentException("Invalid Unicode");
        }
        return value;
    }
    SkillReview(String id,long version,String digest,String name,String description,String capability,String heading,String title,String status) {
        this.id=identity(id);this.version=version(version);
        if(digest==null || !digest.matches("[a-f0-9]{64}"))throw new IllegalArgumentException("Invalid skill digest");
        if(!"text.checklist".equals(capability) && !"notes.checklist".equals(capability))throw new IllegalArgumentException("Unsupported capability");
        if(!"pending".equals(status) && !"approved".equals(status))throw new IllegalArgumentException("Invalid skill status");
        this.digest=digest;this.name=text(name,80,false);this.description=text(description,500,false);
        this.capability=capability;this.heading=text(heading,80,true);this.title=text(title,120,!"notes.checklist".equals(capability));this.status=status;
    }
    String path() {return "/api/skill-proposals/"+id+"/"+version;}
    boolean samePayload(SkillReview value) {
        return value!=null && id.equals(value.id) && version==value.version && digest.equals(value.digest)
            && name.equals(value.name) && description.equals(value.description) && capability.equals(value.capability)
            && heading.equals(value.heading) && title.equals(value.title);
    }
    String effect() {return "notes.checklist".equals(capability)?"Creates a personal checklist note only when explicitly run.":"Formats text as a checklist; does not save a note.";}
}
