package com.miru.companion;

import android.content.Context;
import android.util.AtomicFile;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.Locale;
import org.json.*;

/** One app-private record per local profile. Input is never logged or uploaded. */
final class SkillInvocationStore {
    private static final Object LOCK=new Object();
    private final LocalPhoneActionClient owner;
    private final AtomicFile file;
    static final class Record {
        final SkillInvocation invocation;final JSONObject receipt;
        Record(SkillInvocation invocation,JSONObject receipt){this.invocation=invocation;this.receipt=receipt;}
    }
    SkillInvocationStore(Context c,LocalPhoneActionClient owner)throws Exception {
        this.owner=owner;
        StringBuilder key=new StringBuilder();
        for(byte b:MessageDigest.getInstance("SHA-256").digest(owner.profile.getBytes(StandardCharsets.UTF_8)))key.append(String.format(Locale.ROOT,"%02x",b&255));
        file=new AtomicFile(new File(c.getNoBackupFilesDir(),"skill-run-"+key+".json"));
    }
    private void allowed()throws IOException {
        if(!owner.active())throw new IOException("Account session ended");
        for(String suffix:new String[]{"",".bak",".new"}) {
            File f=new File(file.getBaseFile().getPath()+suffix);
            if(Files.isSymbolicLink(f.toPath()) || (f.exists() && !f.isFile()))throw new IOException("Invalid invocation storage");
        }
    }
    private boolean present(){return file.getBaseFile().exists() || new File(file.getBaseFile().getPath()+".bak").exists();}
    private static String text(JSONObject o,String key)throws Exception {
        Object v=o.get(key);if(!(v instanceof String))throw new IOException("Invalid invocation text");return (String)v;
    }
    Record load()throws Exception {synchronized(LOCK){
        allowed();
        if(!present())return null;
        byte[] data;
        try(InputStream in=file.openRead();ByteArrayOutputStream out=new ByteArrayOutputStream()) {
            byte[] b=new byte[4096];int n;while((n=in.read(b))!=-1){if(out.size()+n>65536)throw new IOException("Invocation record too large");out.write(b,0,n);}data=out.toByteArray();
        }
        JSONObject saved=new JSONObject(new String(data,StandardCharsets.UTF_8));
        if(!Integer.valueOf(1).equals(saved.get("schema_version")) || !owner.profile.equals(text(saved,"profile")))throw new IOException("Invalid invocation binding");
        SkillInvocation value=new SkillInvocation(LocalPhoneActionClient.skillReview(saved.getJSONObject("review")),text(saved,"input"),text(saved,"request_id"));
        JSONObject receipt=saved.isNull("receipt")?null:saved.getJSONObject("receipt");
        if(receipt!=null)LocalPhoneActionClient.validateSkillReceipt(value,receipt);
        allowed();return new Record(value,receipt);
    }}
    void prepare(SkillInvocation invocation)throws Exception {synchronized(LOCK){
        Record current=load();
        if(current!=null){if(!current.invocation.sameRequest(invocation))throw new IOException("Review the saved run before starting another");return;}
        save(invocation,null);
    }}
    void complete(SkillInvocation invocation,JSONObject receipt)throws Exception {synchronized(LOCK){
        Record current=load();if(current==null || !current.invocation.sameRequest(invocation))throw new IOException("Saved run changed");
        LocalPhoneActionClient.validateSkillReceipt(invocation,receipt);save(invocation,receipt);
    }}
    void discard(String expectedRequest)throws Exception {synchronized(LOCK){
        Record current=load();if(current==null || !current.invocation.requestId.equals(expectedRequest))throw new IOException("Saved run changed");
        allowed();file.delete();if(present())throw new IOException("Could not clear the saved retry");
    }}
    private void save(SkillInvocation value,JSONObject receipt)throws Exception {
        allowed();SkillReview v=value.review;
        JSONObject settings=new JSONObject().put("heading",v.heading);if("notes.checklist".equals(v.capability))settings.put("title",v.title);
        JSONObject review=new JSONObject().put("schema_version",1).put("skill_id",v.id).put("version",v.version).put("digest",v.digest)
            .put("name",v.name).put("description",v.description).put("capability",v.capability).put("settings",settings).put("status",v.status);
        byte[] bytes=new JSONObject().put("schema_version",1).put("profile",owner.profile).put("review",review).put("input",value.input)
            .put("request_id",value.requestId).put("receipt",receipt==null?JSONObject.NULL:receipt).toString().getBytes(StandardCharsets.UTF_8);
        if(bytes.length>65536)throw new IOException("Invocation record too large");
        FileOutputStream out=null;
        try {out=file.startWrite();out.write(bytes);out.getFD().sync();file.finishWrite(out);}
        catch(Exception error){if(out!=null)file.failWrite(out);throw error;}
    }
}
