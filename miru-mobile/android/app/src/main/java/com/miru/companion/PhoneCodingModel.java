package com.miru.companion;

import android.content.Context;
import android.net.Uri;
import org.json.JSONObject;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.*;

/** On-demand coding inference; reuses installed weights, never the microphone/voice workers. */
public final class PhoneCodingModel {
    private static Context context;
    private static Process worker;
    private static File keyFile;
    private static String address, key, alias;
    private PhoneCodingModel() {}
    public static synchronized void initialize(Context c) { context = c.getApplicationContext(); }

    public static synchronized boolean hasModel() {
        return context != null && new File(context.getFilesDir(), "debug-voice/qwen.gguf").isFile();
    }

    public static synchronized void importModel(Uri uri) throws Exception {
        if (context == null || uri == null) throw new IOException("Phone model storage is unavailable");
        File directory = new File(context.getFilesDir(), "debug-voice");
        if (!directory.isDirectory() && !directory.mkdirs()) throw new IOException("Cannot create phone model storage");
        File temporary = new File(directory, "qwen.gguf.partial");
        File target = new File(directory, "qwen.gguf");
        long total = 0;
        try (InputStream input = context.getContentResolver().openInputStream(uri);
             FileOutputStream output = new FileOutputStream(temporary)) {
            if (input == null) throw new IOException("Selected model could not be opened");
            byte[] buffer = new byte[1024 * 1024]; int count;
            while ((count = input.read(buffer)) != -1) {
                total += count;
                if (total > 2_000_000_000L) throw new IOException("Phone model is larger than 2 GB");
                output.write(buffer, 0, count);
            }
            output.getFD().sync();
        } catch (Exception error) { temporary.delete(); throw error; }
        if (total < 100_000_000L) { temporary.delete(); throw new IOException("Selected file is not a valid local model"); }
        if (!temporary.renameTo(target)) { temporary.delete(); throw new IOException("Could not finalize phone model import"); }
    }

    public static synchronized String connection() throws Exception {
        if (context == null) throw new IOException("Coding model is not initialized");
        if (worker != null && worker.isAlive()) return details();
        stop();
        File directory = new File(context.getFilesDir(), "debug-voice");
        File model = new File(directory, "qwen.gguf");
        File nativeDir = new File(context.getApplicationInfo().nativeLibraryDir);
        File executor = new File(nativeDir, "libvoice_exec.so"), server = new File(nativeDir, "libvoice_chat.so");
        if (!model.isFile() || !executor.isFile() || !server.isFile())
            throw new IOException("Install the existing local text model before coding");
        int port;
        try (ServerSocket reservation = new ServerSocket(0, 1, InetAddress.getByName("127.0.0.1"))) {
            port = reservation.getLocalPort();
        }
        byte[] random = new byte[32];new SecureRandom().nextBytes(random);
        StringBuilder encoded = new StringBuilder();for(byte b:random)encoded.append(String.format(Locale.ROOT,"%02x",b&255));
        key = encoded.toString();alias = "sora-code-" + UUID.randomUUID().toString();
        keyFile = new File(context.getFilesDir(), "coding-model-key");
        try (FileOutputStream out = context.openFileOutput(keyFile.getName(), Context.MODE_PRIVATE)) {
            out.write((key+"\n").getBytes(StandardCharsets.UTF_8));out.getFD().sync();
        }
        address = "http://127.0.0.1:"+port+"/v1";
        List<String> command = Arrays.asList(executor.getAbsolutePath(),server.getAbsolutePath(),
            "--host","127.0.0.1","--port",Integer.toString(port),"--alias",alias,
            "--api-key-file",keyFile.getAbsolutePath(),"-m",model.getAbsolutePath(),
            "-ngl","0","-c","4096","-t","2","-tb","2","-np","1","--no-webui");
        ProcessBuilder builder = new ProcessBuilder(command).directory(directory).redirectErrorStream(true);
        builder.environment().put("LD_LIBRARY_PATH",nativeDir.getAbsolutePath());
        builder.redirectOutput(new File("/dev/null"));worker = builder.start();
        long end = android.os.SystemClock.elapsedRealtime()+90000;
        try {
            while(android.os.SystemClock.elapsedRealtime()<end) {
                if(!worker.isAlive())throw new IOException("Local coding model exited");
                if(!healthy()){Thread.sleep(200);continue;}
                HttpURLConnection request = (HttpURLConnection)new URL(address+"/models").openConnection(Proxy.NO_PROXY);
                try {
                    request.setConnectTimeout(500);request.setReadTimeout(1000);request.setInstanceFollowRedirects(false);
                    request.setRequestProperty("Authorization","Bearer "+key);
                    if(request.getResponseCode()==200) {
                        ByteArrayOutputStream bytes=new ByteArrayOutputStream();
                        try(InputStream in=request.getInputStream()) {
                            byte[] buffer=new byte[1024];int n;
                            while((n=in.read(buffer))!=-1){if(bytes.size()+n>16384)throw new IOException("Unexpected model identity");bytes.write(buffer,0,n);}
                        }
                        String modelId=new JSONObject(bytes.toString("UTF-8")).getJSONArray("data").getJSONObject(0).getString("id");
                        if(!alias.equals(modelId))throw new IOException("Coding endpoint identity differs");
                        if(!worker.isAlive())throw new IOException("Coding model exited after startup");
                        return details();
                    }
                } catch(ConnectException | SocketTimeoutException retry) { }
                finally { request.disconnect(); }
                Thread.sleep(200);
            }
            throw new IOException("Local coding model startup timed out");
        } catch(Exception failure) { stop();throw failure; }
    }

    private static String details() throws Exception {
        return new JSONObject().put("host",address).put("api_key",key).put("model",alias).toString();
    }
    private static boolean healthy() {
        HttpURLConnection request=null;
        try {
            request=(HttpURLConnection)new URL(address.substring(0,address.length()-3)+"/health").openConnection(Proxy.NO_PROXY);
            request.setConnectTimeout(500);request.setReadTimeout(1000);request.setInstanceFollowRedirects(false);
            request.setRequestProperty("Authorization","Bearer "+key);
            return request.getResponseCode()==200;
        } catch(IOException retry){return false;}
        finally{if(request!=null)request.disconnect();}
    }
    public static synchronized void stop() {
        if(worker!=null){worker.destroy();try{if(!worker.waitFor(2,java.util.concurrent.TimeUnit.SECONDS))worker.destroyForcibly();}
            catch(InterruptedException e){worker.destroyForcibly();Thread.currentThread().interrupt();}}
        worker=null;address=null;key=null;alias=null;
        if(keyFile!=null){keyFile.delete();keyFile=null;}
    }
}
