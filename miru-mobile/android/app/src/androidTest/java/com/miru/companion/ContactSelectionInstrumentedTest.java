package com.miru.companion;

import static org.junit.Assert.*;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.Instrumentation;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.os.SystemClock;
import android.provider.ContactsContract.CommonDataKinds.Phone;
import android.view.WindowManager;
import android.widget.EditText;
import android.widget.TextView;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import androidx.test.platform.app.InstrumentationRegistry;
import org.json.JSONObject;
import org.junit.Test;
import org.junit.runner.RunWith;
import java.io.*;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;

/** Picker and dialer intercepted; real Android contacts are never queried. */
@RunWith(AndroidJUnit4.class)
public class ContactSelectionInstrumentedTest {
    private static final String BASE="http://127.0.0.1:5001", CONTACTS="/api/local-contacts", PHONE_ACTIONS="/api/phone-drafts/local";
    private static final String NUMBER="+12025550100", NAME="Synthetic Amma";
    private static final Uri FIXTURE=Uri.parse("content://com.miru.companion.test.selectedcontacts/row/1");
    private final Instrumentation instrumentation=InstrumentationRegistry.getInstrumentation();
    interface Check { boolean ready() throws Exception; }
    private void await(Check check,long millis) throws Exception {
        long end=SystemClock.elapsedRealtime()+millis;
        while(SystemClock.elapsedRealtime()<end){if(check.ready())return;SystemClock.sleep(150);}
        fail("Selected-contact qualification timed out");
    }
    private Context context(){
        Context value=instrumentation.getTargetContext();
        assertEquals("com.miru.companion",value.getPackageName());
        assertEquals("1",InstrumentationRegistry.getArguments().getString("sora_disposable_contact_test"));
        assertTrue(new File(value.getFilesDir(),"sora-contact-test-only").isFile());return value;
    }
    private Object invoke(String owner,String name,Class<?>[] types,Object... args)throws Exception{
        Method method=context().getClassLoader().loadClass("com.miru.companion."+owner).getDeclaredMethod(name,types);
        method.setAccessible(true);return method.invoke(null,args);
    }
    private String profile(String method)throws Exception{return (String)invoke("MiruProfileStore",method,new Class<?>[]{Context.class},context());}
    private void openMain()throws Exception{
        instrumentation.startActivitySync(new Intent().setClassName(context(),"com.miru.companion.MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        await(()->(Boolean)invoke("MiruPythonRuntime","isReady",new Class<?>[0]),60000);
    }
    private JSONObject request(String method,String path,JSONObject body,String token,String secret,int expected)throws Exception{
        HttpURLConnection connection=(HttpURLConnection)new URL(BASE+path).openConnection();
        try{
            connection.setRequestMethod(method);connection.setConnectTimeout(5000);connection.setReadTimeout(5000);connection.setInstanceFollowRedirects(false);
            if(token!=null)connection.setRequestProperty("Authorization","Bearer "+token);
            if(secret!=null)connection.setRequestProperty("X-Miru-Client-Secret",secret);
            if(body!=null){connection.setRequestProperty("Content-Type","application/json");connection.setDoOutput(true);
                try(OutputStream output=connection.getOutputStream()){output.write(body.toString().getBytes(StandardCharsets.UTF_8));}}
            assertEquals(expected,connection.getResponseCode());
            try(InputStream input=connection.getInputStream();ByteArrayOutputStream output=new ByteArrayOutputStream()){
                byte[] bytes=new byte[2048];int count;while((count=input.read(bytes))!=-1){assertTrue(output.size()+count<=65536);output.write(bytes,0,count);}
                return new JSONObject(output.toString("UTF-8"));}
        }finally{connection.disconnect();}
    }
    private Object field(Activity activity,String name)throws Exception{
        Field field=activity.getClass().getDeclaredField(name);field.setAccessible(true);return field.get(activity);
    }
    private AlertDialog dialog(Activity activity,String name)throws Exception{return (AlertDialog)field(activity,name);}
    private Activity selector(String profile){
        return instrumentation.startActivitySync(new Intent().setClassName(context(),"com.miru.companion.SoraContactSelectionActivity")
                .putExtra("profile",profile).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
    }
    private int queries(){return context().getContentResolver().call(FIXTURE,"stats",null,null).getInt("queries");}
    private void reset(){context().getContentResolver().call(FIXTURE,"reset",null,null);}
    private void choose(Activity activity)throws Exception{
        await(()->dialog(activity,"introDialog")!=null,15000);
        AlertDialog dialog=dialog(activity,"introDialog");
        instrumentation.runOnMainSync(()->dialog.getButton(AlertDialog.BUTTON_POSITIVE).performClick());
    }
    private void finish(Activity activity){instrumentation.runOnMainSync(activity::finish);}
    private void save(String name,JSONObject value)throws Exception{
        try(FileOutputStream output=new FileOutputStream(new File(context().getFilesDir(),name))){output.write(value.toString().getBytes(StandardCharsets.UTF_8));output.getFD().sync();}
    }
    @Test public void selectedFixtureImportAndNamedReview()throws Exception{
        openMain();
        JSONObject account=request("POST","/api/client/local/start",new JSONObject(),null,profile("getOrCreateClientSecret"),200);
        String token=account.getString("token");
        invoke("MiruProfileStore","activateProfile",new Class<?>[]{Context.class,String.class,String.class,String.class,String.class,String.class},
                context(),"local",BASE,account.getString("user_id"),token,"");
        String profile=profile("activeProfileKey");
        assertEquals(0,request("GET",CONTACTS,null,token,null,200).getJSONArray("contacts").length());
        AtomicReference<String> mode=new AtomicReference<>("cancel");
        AtomicReference<Intent> outgoing=new AtomicReference<>();
        Instrumentation.ActivityMonitor intercept=new Instrumentation.ActivityMonitor(){
            @Override public Instrumentation.ActivityResult onStartActivity(Intent intent){
                if(Intent.ACTION_PICK.equals(intent.getAction())){
                    assertEquals(Phone.CONTENT_TYPE,intent.getType());
                    if("cancel".equals(mode.get()))return new Instrumentation.ActivityResult(Activity.RESULT_CANCELED,null);
                    if("profile".equals(mode.get()))context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).edit().putString("active_profile_key","synthetic-other").commit();
                    Uri result="bad".equals(mode.get())?Uri.parse("content://com.miru.companion.test.selectedcontacts/rows"):
                            "multiple".equals(mode.get())?Uri.parse("content://com.miru.companion.test.selectedcontacts/row/2"):
                            "denied".equals(mode.get())?Uri.parse("content://com.miru.companion.test.selectedcontacts/row/3"):FIXTURE;
                    return new Instrumentation.ActivityResult(Activity.RESULT_OK,new Intent().setData(result).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION));
                }
                if(Intent.ACTION_DIAL.equals(intent.getAction())||Intent.ACTION_SENDTO.equals(intent.getAction())){
                    outgoing.set(new Intent(intent));return new Instrumentation.ActivityResult(Activity.RESULT_CANCELED,null);
                }
                return null;
            }};
        instrumentation.addMonitor(intercept);
        try{
            reset();Activity cancelled=selector(profile);choose(cancelled);
            await(cancelled::isFinishing,10000);assertEquals(0,queries());
            for(String invalid:new String[]{"bad","profile","multiple","denied"}){
                mode.set(invalid);reset();Activity rejected=selector(profile);choose(rejected);
                await(()->dialog(rejected,"feedbackDialog")!=null,10000);
                assertNull(field(rejected,"formDialog"));assertEquals(("denied".equals(invalid)||"multiple".equals(invalid))?1:0,queries());
                finish(rejected);
                context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).edit().putString("active_profile_key",profile).commit();
                assertEquals(0,request("GET",CONTACTS,null,token,null,200).getJSONArray("contacts").length());
            }
            mode.set("valid");reset();Activity activity=selector(profile);
            await(()->dialog(activity,"introDialog")!=null,15000);assertEquals(0,queries());
            choose(activity);await(()->dialog(activity,"formDialog")!=null,15000);
            assertEquals(1,queries());assertEquals(0,request("GET",CONTACTS,null,token,null,200).getJSONArray("contacts").length());
            EditText name=(EditText)field(activity,"nameInput"),number=(EditText)field(activity,"numberInput"),alias=(EditText)field(activity,"aliasInput");
            AlertDialog form=dialog(activity,"formDialog");
            java.util.concurrent.atomic.AtomicInteger formFlags=new java.util.concurrent.atomic.AtomicInteger();
            instrumentation.runOnMainSync(()->formFlags.set(form.getWindow().getAttributes().flags));
            instrumentation.runOnMainSync(()->{
                assertEquals(NAME,name.getText().toString());assertEquals(NUMBER,number.getText().toString());
                alias.setText("Mom");form.getButton(AlertDialog.BUTTON_POSITIVE).performClick();});
            await(()->dialog(activity,"feedbackDialog")!=null,15000);
            JSONObject selected=request("POST",CONTACTS+"/lookup",new JSONObject().put("query","Mom"),token,null,200)
                    .getJSONArray("candidates").getJSONObject(0);
            assertEquals(1,request("GET",CONTACTS,null,token,null,200).getJSONArray("contacts").length());
            assertEquals(0,request("GET",PHONE_ACTIONS,null,token,null,200).getJSONArray("requests").length());finish(activity);
            JSONObject named=request("POST",PHONE_ACTIONS+"/from-contact",new JSONObject().put("request_id",UUID.randomUUID().toString())
                    .put("kind","call").put("message","").put("contact_id",selected.getString("id"))
                    .put("contact_revision",selected.getInt("revision")).put("confirm_selection",true),token,null,201).getJSONObject("request");
            Activity review=instrumentation.startActivitySync(new Intent().setClassName(context(),"com.miru.companion.SoraPhoneActionActivity")
                    .putExtra("profile",profile).putExtra("request_id",named.getString("id")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
            await(()->dialog(review,"reviewDialog")!=null,15000);AlertDialog reviewed=dialog(review,"reviewDialog");
            java.util.concurrent.atomic.AtomicInteger reviewFlags=new java.util.concurrent.atomic.AtomicInteger();
            instrumentation.runOnMainSync(()->reviewFlags.set(reviewed.getWindow().getAttributes().flags));
            instrumentation.runOnMainSync(()->{
                String message=((TextView)reviewed.findViewById(android.R.id.message)).getText().toString();
                assertTrue(message.contains(NAME));assertTrue(message.contains(NUMBER));
                reviewed.getButton(AlertDialog.BUTTON_POSITIVE).performClick();});
            await(()->outgoing.get()!=null,15000);
            assertEquals(Intent.ACTION_DIAL,outgoing.get().getAction());assertEquals("tel:"+NUMBER,outgoing.get().getDataString());
            assertEquals("released",request("GET",PHONE_ACTIONS+"/"+named.getString("id"),null,token,null,200).getJSONObject("request").getString("state"));
            save("contact-selection-state.json",new JSONObject().put("id",named.getString("id")).put("pid",android.os.Process.myPid()));
            save("contact-selection-qualification.json",new JSONObject().put("system_picker_intercepted",true)
                    .put("single_synthetic_row_read",true).put("cancel_malformed_and_denied_rows_not_saved",true)
                    .put("multirow_result_refused",true)
                    .put("profile_change_blocked_before_row_query",true).put("saved_only_after_explicit_review",true)
                    .put("native_review_shows_recipient_name_and_number",true).put("named_dial_intent_intercepted",true)
                    .put("secure_form_window_flag_observed",(formFlags.get()&WindowManager.LayoutParams.FLAG_SECURE)!=0)
                    .put("secure_phone_review_window_flag_observed",(reviewFlags.get()&WindowManager.LayoutParams.FLAG_SECURE)!=0)
                    .put("real_contacts_accessed",false).put("calls_or_messages_sent",false));
        }finally{instrumentation.removeMonitor(intercept);}
    }
    @Test public void selectedContactAndNamedReceiptSurviveRestart()throws Exception{
        JSONObject state=new JSONObject(new String(Files.readAllBytes(new File(context().getFilesDir(),"contact-selection-state.json").toPath()),StandardCharsets.UTF_8));
        assertNotEquals(state.getInt("pid"),android.os.Process.myPid());openMain();
        String token=context().getSharedPreferences("miru_prefs",Context.MODE_PRIVATE).getString("miru_auth_token","");
        assertEquals("single",request("POST",CONTACTS+"/lookup",new JSONObject().put("query","Mom"),token,null,200).getString("resolution"));
        JSONObject row=request("GET",PHONE_ACTIONS+"/"+state.getString("id"),null,token,null,200).getJSONObject("request");
        assertEquals(NAME,row.getString("recipient_label"));assertEquals("released",row.getString("state"));
        Activity stale=instrumentation.startActivitySync(new Intent().setClassName(context(),"com.miru.companion.SoraPhoneActionActivity")
                .putExtra("profile",profile("activeProfileKey")).putExtra("request_id",state.getString("id")).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        await(()->dialog(stale,"feedbackDialog")!=null,10000);assertNull(field(stale,"reviewDialog"));finish(stale);
        JSONObject report=new JSONObject(new String(Files.readAllBytes(new File(context().getFilesDir(),"contact-selection-qualification.json").toPath()),StandardCharsets.UTF_8));
        report.put("selected_contact_and_named_receipt_survive_restart",true).put("released_named_request_not_reopened",true);
        save("contact-selection-qualification.json",report);
    }
    @Test public void secureWindowFlagDiagnostic()throws Exception{
        // A separate, intentionally strict diagnostic, not an import-consent gate.
        Activity activity=instrumentation.startActivitySync(new Intent().setClassName(context(),"com.miru.companion.SoraPhoneActionActivity")
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        try{
            await(()->dialog(activity,"feedbackDialog")!=null,10000);
            AlertDialog value=dialog(activity,"feedbackDialog");
            java.util.concurrent.atomic.AtomicInteger flags=new java.util.concurrent.atomic.AtomicInteger();
            instrumentation.runOnMainSync(()->flags.set(value.getWindow().getAttributes().flags));
            assertTrue("secure_window_flag_unavailable",(flags.get()&WindowManager.LayoutParams.FLAG_SECURE)!=0);
        }finally{finish(activity);}
    }
}
