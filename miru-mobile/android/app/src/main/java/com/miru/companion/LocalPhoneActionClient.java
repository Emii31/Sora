package com.miru.companion;

import android.content.Context;
import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.Proxy;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/** Full local-owner session only. No redirect, remote fallback or automatic retry. */
final class LocalPhoneActionClient {
    static final String PATH = "/api/phone-drafts/local";
    final String profile;
    private final Context context;
    private final String origin, token;
    private volatile boolean closed;
    private volatile HttpURLConnection inFlight;

    LocalPhoneActionClient(Context context, String origin, String token, String profile) {
        this.context=context.getApplicationContext();
        this.origin=ReminderDelivery.localOrigin(origin);
        this.token=token; this.profile=profile;
        if (token == null || token.isEmpty() || profile == null || profile.isEmpty() || !active()) {
            throw new IllegalArgumentException("An active phone-local session is required");
        }
    }
    static LocalPhoneActionClient current(Context context, String expectedProfile) {
        SharedPreferences prefs=MiruProfileStore.globals(context);
        return new LocalPhoneActionClient(context, prefs.getString("miru_server_url", ""),
                prefs.getString("miru_auth_token", ""), expectedProfile);
    }
    boolean active() {
        SharedPreferences prefs=MiruProfileStore.globals(context);
        try {
            return !closed && "local".equals(prefs.getString("active_profile_mode", ""))
                    && profile.equals(MiruProfileStore.activeProfileKey(context))
                    && token.equals(prefs.getString("miru_auth_token", ""))
                    && origin.equals(ReminderDelivery.localOrigin(prefs.getString("miru_server_url", "")));
        } catch (IllegalArgumentException error) { return false; }
    }
    void close() {
        closed=true;
        HttpURLConnection connection=inFlight;
        if (connection != null) connection.disconnect();
    }
    boolean matches(String origin, String token, String profile) {
        try {
            return active() && this.origin.equals(ReminderDelivery.localOrigin(origin))
                    && this.token.equals(token) && this.profile.equals(profile);
        } catch (IllegalArgumentException error) { return false; }
    }
    private static String text(JSONObject value, String key) throws Exception {
        Object raw=value.get(key);
        if (!(raw instanceof String)) throw new IOException("Invalid request text");
        return (String) raw;
    }
    private static long integer(JSONObject value, String key) throws Exception {
        Object raw=value.get(key);
        if (!(raw instanceof Integer || raw instanceof Long)) throw new IOException("Invalid request number");
        return ((Number) raw).longValue();
    }
    private PhoneActionPolicy.Preview preview(JSONObject row) throws Exception {
        PhoneActionPolicy.Preview value=new PhoneActionPolicy.Preview(text(row,"id"),text(row,"kind"),
                text(row,"number"),text(row,"message"),text(row,"digest"),text(row,"state"),
                integer(row,"revision"),integer(row,"expires_at"),row.has("recipient_label")?text(row,"recipient_label"):"");
        if (!value.live(System.currentTimeMillis()/1000)) throw new IOException("Request expired");
        return value;
    }
    PhoneActionPolicy.Preview read(String id) throws Exception {
        return preview(request("GET", "/"+PhoneActionPolicy.uuid(id), null).getJSONObject("request"));
    }
    List<PhoneActionPolicy.Preview> pending() throws Exception {
        JSONArray rows=request("GET", "/pending", null).getJSONArray("requests");
        if (rows.length()>50) throw new IOException("Too many phone requests");
        List<PhoneActionPolicy.Preview> values=new ArrayList<>();
        for (int i=0;i<rows.length();i++) values.add(preview(rows.getJSONObject(i)));
        return values;
    }
    void cancel(PhoneActionPolicy.Preview value) throws Exception {
        request("POST", "/"+value.id+"/cancel", new JSONObject().put("revision",value.revision));
    }
    void verifyContactAccess() throws Exception {
        if (!Boolean.TRUE.equals(requestAt("GET","/api/local-contacts/access",null).get("owner"))) {
            throw new IOException("Local owner contact access required");
        }
    }
    void saveSelectedContact(String id,String name,String number,String alias) throws Exception {
        org.json.JSONArray aliases=new org.json.JSONArray();
        if (!alias.isEmpty()) aliases.put(alias);
        JSONObject result=requestAt("POST","/api/local-contacts",new JSONObject().put("request_id",PhoneActionPolicy.uuid(id))
                .put("display_name",name).put("number",number).put("aliases",aliases).put("confirm",true));
        JSONObject contact=result.getJSONObject("contact");
        if (!Boolean.FALSE.equals(contact.get("deleted")) || !name.equals(text(contact,"display_name"))
                || !number.equals(text(contact,"number"))) throw new IOException("Saved contact changed");
    }
    void release(PhoneActionPolicy.Preview reviewed) throws Exception {
        PhoneActionPolicy.Preview current=read(reviewed.id);
        if (!reviewed.samePayload(current) || !active()) throw new IOException("Preview changed");
        if ("draft".equals(current.state)) {
            JSONObject confirmed=request("POST", "/"+current.id+"/confirm", approval(current));
            current=preview(confirmed.getJSONObject("request"));
            if (!reviewed.samePayload(current) || !"confirmed".equals(current.state)) throw new IOException("Confirmation changed");
        }
        JSONObject result=request("POST", "/"+current.id+"/release", approval(current));
        if (!Boolean.TRUE.equals(result.get("released")) || !Boolean.FALSE.equals(result.get("communication_sent"))) {
            throw new IOException("Request was already released");
        }
        JSONObject descriptor=result.getJSONObject("descriptor");
        JSONObject receipt=result.getJSONObject("request");
        String label=receipt.has("recipient_label")?text(receipt,"recipient_label"):"";
        if (!reviewed.id.equals(text(receipt,"id")) || !reviewed.digest.equals(text(receipt,"digest"))
                || !reviewed.recipientLabel.equals(label)) throw new IOException("Released preview changed");
        if (!reviewed.kind.equals(text(descriptor,"kind")) || !reviewed.number.equals(text(descriptor,"number"))
                || !reviewed.message.equals(text(descriptor,"message")) || !reviewed.live(System.currentTimeMillis()/1000)) {
            throw new IOException("Handoff changed");
        }
    }
    private JSONObject approval(PhoneActionPolicy.Preview value) throws Exception {
        return new JSONObject().put("revision",value.revision).put("digest",value.digest).put("confirm",true);
    }
    private JSONObject request(String method, String suffix, JSONObject body) throws Exception {
        return requestAt(method,PATH+suffix,body);
    }
    static final class Rejected extends IOException {
        final int status;
        Rejected(int status){super("Local request rejected");this.status=status;}
    }
    JSONObject coreMemorySnapshot() throws Exception {
        return requestAt("GET","/api/core-memory",null);
    }
    static SkillReview skillReview(JSONObject row) throws Exception {
        if(integer(row,"schema_version")!=1)throw new IOException("Unsupported skill schema");
        JSONObject settings=row.getJSONObject("settings");
        boolean note="notes.checklist".equals(text(row,"capability"));
        if(settings.length()!=(note?2:1) || !settings.has("heading") || (note!=settings.has("title")))throw new IOException("Unsupported skill settings");
        return new SkillReview(text(row,"skill_id"),integer(row,"version"),text(row,"digest"),text(row,"name"),
            text(row,"description"),text(row,"capability"),text(settings,"heading"),settings.has("title")?text(settings,"title"):"",text(row,"status"));
    }
    JSONObject skills(int offset) throws Exception {
        if(offset<0)throw new IOException("Invalid skill offset");
        return requestAt("GET","/api/skill-proposals?offset="+offset,null);
    }
    SkillReview submitSkill(SkillTemplate template) throws Exception {
        SkillReview d=template.definition;JSONObject settings=new JSONObject().put("heading",d.heading);
        if("notes.checklist".equals(d.capability))settings.put("title",d.title);
        JSONObject body=new JSONObject().put("schema_version",1).put("skill_id",d.id).put("name",d.name)
            .put("description",d.description).put("capability",d.capability).put("settings",settings);
        SkillReview saved=skillReview(requestAt("POST","/api/skill-proposals",body));
        if(!template.matches(saved))throw new IOException("Proposal differs; reload skills before retrying");
        return saved;
    }
    SkillReview skill(SkillReview reviewed) throws Exception {
        SkillReview value=skillReview(requestAt("GET",reviewed.path(),null));
        if(!reviewed.samePayload(value))throw new IOException("Skill changed; review again");
        return value;
    }
    JSONObject previewSkill(SkillReview reviewed) throws Exception {
        skill(reviewed);
        JSONObject preview=requestAt("GET",reviewed.path()+"/preview",null);
        if(!reviewed.id.equals(text(preview,"skill_id")) || reviewed.version!=integer(preview,"version")
                || !reviewed.digest.equals(text(preview,"digest")) || !Boolean.TRUE.equals(preview.get("synthetic")))throw new IOException("Skill preview changed");
        return preview;
    }
    SkillReview approveSkill(SkillReview reviewed) throws Exception {
        skill(reviewed);
        SkillReview saved=skillReview(requestAt("POST",reviewed.path()+"/approve",new JSONObject().put("digest",reviewed.digest).put("confirm",true)));
        if(!reviewed.samePayload(saved) || !"approved".equals(saved.status))throw new IOException("Skill approval changed");
        return saved;
    }
    JSONObject skillControl(SkillReview reviewed) throws Exception {
        JSONObject value=requestAt("GET","/api/skill-proposals/"+reviewed.id+"/control",null);
        if(!reviewed.id.equals(text(value,"skill_id")) || integer(value,"revision")<0
                || !java.util.Arrays.asList("approved_versions","selected","disabled").contains(text(value,"mode")))throw new IOException("Invalid skill control");
        return value;
    }
    JSONObject setSkillControl(SkillReview reviewed,long revision,boolean selected) throws Exception {
        if(revision<0)throw new IOException("Invalid skill control revision");
        SkillReview current=skill(reviewed);
        if(selected && !"approved".equals(current.status))throw new IOException("Approve this skill first");
        JSONObject body=new JSONObject().put("mode",selected?"selected":"disabled").put("revision",revision).put("confirm",true);
        if(selected)body.put("version",reviewed.version).put("digest",reviewed.digest);
        JSONObject value=requestAt("PUT","/api/skill-proposals/"+reviewed.id+"/control",body);
        if(!reviewed.id.equals(text(value,"skill_id")) || !body.getString("mode").equals(text(value,"mode"))
                || integer(value,"revision")<revision || (selected && (integer(value,"version")!=reviewed.version || !reviewed.digest.equals(text(value,"digest")))))
            throw new IOException("Skill control changed");
        return value;
    }
    JSONObject previewSkillInput(SkillInvocation value) throws Exception {
        skill(value.review);
        JSONObject result=requestAt("POST",value.review.path()+"/preview-input",new JSONObject().put("digest",value.review.digest).put("text",value.input));
        if(!value.review.id.equals(text(result,"skill_id")) || value.review.version!=integer(result,"version")
                || !value.review.digest.equals(text(result,"digest")) || !value.review.capability.equals(text(result,"capability"))
                || !value.inputDigest().equals(text(result,"input_sha256")) || !Boolean.FALSE.equals(result.get("synthetic")))throw new IOException("Input preview changed");
        String markdown=text(result,"markdown");if(markdown.length()>16384)throw new IOException("Preview too large");
        JSONArray effects=result.getJSONArray("side_effects");boolean note="notes.checklist".equals(value.review.capability);
        if((note && (effects.length()!=1 || !"personal_note.create".equals(effects.get(0)) || !value.review.title.equals(text(result,"note_title"))))
                || (!note && effects.length()!=0))throw new IOException("Preview effects changed");
        return result;
    }
    JSONObject runSkill(SkillInvocation value,String reviewedMarkdown,String reviewedInputDigest) throws Exception {
        if(!value.inputDigest().equals(reviewedInputDigest) || reviewedMarkdown==null || reviewedMarkdown.length()>16384)throw new IOException("Review the exact input first");
        SkillReview current=skill(value.review);if(!"approved".equals(current.status))throw new IOException("Skill is not approved");
        boolean note="notes.checklist".equals(value.review.capability);
        JSONObject body=new JSONObject().put("digest",value.review.digest).put("text",value.input);
        if(note)body.put("request_id",value.requestId);
        JSONObject result=requestAt("POST",value.review.path()+"/run",body);
        if(!value.review.id.equals(text(result,"skill_id")) || value.review.version!=integer(result,"version")
                || !value.review.digest.equals(text(result,"digest")) || !reviewedMarkdown.equals(text(result,"markdown")))throw new IOException("Run result changed; retain the same request");
        JSONObject receipt=new JSONObject().put("kind",note?"note":"text").put("skill_id",value.review.id).put("version",value.review.version)
            .put("digest",value.review.digest).put("input_sha256",reviewedInputDigest).put("markdown",reviewedMarkdown);
        if(note){
            String id=PhoneActionPolicy.uuid(text(result,"note_id")),outcome=text(result,"outcome");
            Object replay=result.get("replayed");
            if(!value.requestId.equals(text(result,"request_id")) || !(replay instanceof Boolean)
                    || !java.util.Arrays.asList("created","existing_note","note_deleted").contains(outcome)
                    || ("created".equals(outcome)==((Boolean)replay)))throw new IOException("Invalid note receipt");
            if("note_deleted".equals(outcome)){if(!result.isNull("note"))throw new IOException("Deleted note receipt changed");}
            else {
                JSONObject saved=result.getJSONObject("note");
                if(!id.equals(text(saved,"id")) || ("created".equals(outcome)
                        && (!value.review.title.equals(text(saved,"title")) || !reviewedMarkdown.equals(text(saved,"content")))))throw new IOException("Saved note changed");
            }
            receipt.put("request_id",value.requestId).put("note_id",id).put("outcome",outcome).put("replayed",replay);
        }
        validateSkillReceipt(value,receipt);return receipt;
    }
    static void validateSkillReceipt(SkillInvocation value,JSONObject receipt)throws Exception {
        boolean note="notes.checklist".equals(value.review.capability);
        if(!value.review.id.equals(text(receipt,"skill_id")) || value.review.version!=integer(receipt,"version")
                || !value.review.digest.equals(text(receipt,"digest")) || !value.inputDigest().equals(text(receipt,"input_sha256"))
                || !(note?"note":"text").equals(text(receipt,"kind")) || text(receipt,"markdown").length()>16384)throw new IOException("Saved receipt does not match this run");
        if(note){
            PhoneActionPolicy.uuid(text(receipt,"note_id"));
            if(!value.requestId.equals(text(receipt,"request_id")) || !(receipt.get("replayed") instanceof Boolean)
                    || !java.util.Arrays.asList("created","existing_note","note_deleted").contains(text(receipt,"outcome"))
                    || ("created".equals(text(receipt,"outcome"))==((Boolean)receipt.get("replayed"))))throw new IOException("Invalid saved note receipt");
        }
    }
    JSONObject reminders(int offset) throws Exception {
        if(offset<0)throw new IOException("Invalid reminder offset");
        return requestAt("GET","/api/reminders?offset="+offset,null);
    }
    void cancelReminder(String id,long revision) throws Exception {
        requestAt("POST","/api/reminders/"+PhoneActionPolicy.uuid(id)+"/cancel",new JSONObject().put("revision",revision));
    }
    JSONObject saveCoreMemory(CoreMemoryEdit snapshot,String draft) throws Exception {
        snapshot.validate(draft);
        JSONObject result=requestAt("PATCH","/api/core-memory/"+snapshot.block,
            new JSONObject().put("content",draft).put("expected_revision",snapshot.revision));
        if(!Boolean.TRUE.equals(result.get("ok")) || integer(result,"revision")!=snapshot.revision+1
                || integer(result,"chars")!=draft.codePointCount(0,draft.length())) {
            throw new IOException("Memory save response unavailable");
        }
        return result;
    }
    JSONObject memorySyncRequest(String method,String route,JSONObject body) throws Exception {
        boolean read="GET".equals(method) && "identity".equals(route);
        boolean write="POST".equals(method) && ("peers".equals(route) || "import".equals(route)
                || "export".equals(route) || route.matches("datasets/(notes|archive|journals)/(import|export)"));
        if (!read && !write) throw new IOException("Unsupported local sync operation");
        if (body!=null && body.toString().getBytes(StandardCharsets.UTF_8).length>2*1024*1024) {
            throw new IOException("Local sync request too large");
        }
        return requestAt(method,"/api/memory-sync/"+route,body,8*1024*1024);
    }
    static boolean acceptsStatus(String method,String path,int status) {
        return status==200 || (status==201 && "POST".equals(method)
            && ("/api/local-contacts".equals(path) || "/api/skill-proposals".equals(path)));
    }
    private JSONObject requestAt(String method, String path, JSONObject body) throws Exception {
        return requestAt(method,path,body,1048576);
    }
    private JSONObject requestAt(String method, String path, JSONObject body,int limit) throws Exception {
        if (!active()) throw new IOException("Account session ended");
        HttpURLConnection connection=(HttpURLConnection) URI.create(origin+path).toURL().openConnection(Proxy.NO_PROXY);
        inFlight=connection;
        try {
            connection.setInstanceFollowRedirects(false);
            connection.setConnectTimeout(5000); connection.setReadTimeout(5000);
            connection.setRequestMethod(method);
            connection.setRequestProperty("Authorization","Bearer "+token);
            if (body != null) {
                byte[] bytes=body.toString().getBytes(StandardCharsets.UTF_8);
                connection.setRequestProperty("Content-Type","application/json");
                connection.setDoOutput(true); connection.setFixedLengthStreamingMode(bytes.length);
                try (OutputStream output=connection.getOutputStream()) { output.write(bytes); }
            }
            int status=connection.getResponseCode();
            if (status==401 || status==403) closed=true;
            if (!acceptsStatus(method,path,status)) throw new Rejected(status);
            try (InputStream input=connection.getInputStream(); ByteArrayOutputStream output=new ByteArrayOutputStream()) {
                byte[] bytes=new byte[4096]; int size;
                while ((size=input.read(bytes))!=-1) {
                    if (output.size()+size>limit) throw new IOException("Response too large");
                    output.write(bytes,0,size);
                }
                if (!active()) throw new IOException("Account session changed");
                return new JSONObject(output.toString("UTF-8"));
            }
        } finally { inFlight=null; connection.disconnect(); }
    }
}
