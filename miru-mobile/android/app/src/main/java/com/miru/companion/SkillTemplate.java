package com.miru.companion;

/** Supported pending proposal only; contains no code or execution authority. */
final class SkillTemplate {
    final SkillReview definition;
    private static String clean(String value){if(value==null)throw new IllegalArgumentException("Missing template text");return value.strip();}
    SkillTemplate(String id,String name,String heading,String title,boolean note) {
        definition=new SkillReview(id,1,"0".repeat(64),clean(name),"Reusable checklist from text supplied by its owner.",
            note?"notes.checklist":"text.checklist",clean(heading),note?clean(title):"","pending");
    }
    boolean matches(SkillReview value) {
        SkillReview d=definition;
        return value!=null && d.id.equals(value.id) && d.name.equals(value.name) && d.description.equals(value.description)
            && d.capability.equals(value.capability) && d.heading.equals(value.heading) && d.title.equals(value.title);
    }
}
