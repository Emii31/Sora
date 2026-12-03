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
        return status==200 || (status==201 && "POST".equals(method) && "/api/local-contacts".equals(path));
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
