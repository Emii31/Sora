package com.miru.companion;

import android.content.Context;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.AtomicFile;

import org.json.JSONObject;

import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import java.util.Arrays;

import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

/** One private pairing profile, encrypted using an app-local Android Keystore key. */
final class PrivatePairingStore {
    private static final String ALIAS = "sora.private.pairing.v1";
    private static final String TRANSFORM = "AES/GCM/NoPadding";
    private static final byte VERSION = 1;
    private static final int NONCE_BYTES = 12;
    private final AtomicFile file;
    private final String alias;

    PrivatePairingStore(Context context) {
        this(context, ALIAS, "sora-private-pairing.bin");
    }

    PrivatePairingStore(Context context, String alias, String filename) {
        if (!alias.matches("[a-z0-9.-]{1,128}") || !filename.matches("[a-z0-9.-]{1,128}")) {
            throw new IllegalArgumentException("Invalid private profile namespace");
        }
        this.alias = alias;
        file = new AtomicFile(new File(context.getNoBackupFilesDir(), filename));
    }

    private SecretKey key(boolean create) throws Exception {
        KeyStore store = KeyStore.getInstance("AndroidKeyStore");
        store.load(null);
        SecretKey existing = (SecretKey) store.getKey(alias, null);
        if (existing != null) return existing;
        if (!create) throw new IOException("Paired profile key is missing. Pair again on this phone.");
        KeyGenerator generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
        generator.init(new KeyGenParameterSpec.Builder(alias,
                KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM)
                .setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setKeySize(256)
                .build());
        return generator.generateKey();
    }

    JSONObject load() throws Exception {
        synchronized (PrivatePairingStore.class) {
            byte[] payload;
            try {
                payload = file.readFully();
            } catch (FileNotFoundException unused) {
                return null;
            }
            if (payload.length < 1 + NONCE_BYTES + 16 || payload[0] != VERSION) {
                throw new IOException("Invalid paired profile. Pair again on this phone.");
            }
            Cipher cipher = Cipher.getInstance(TRANSFORM);
            cipher.init(Cipher.DECRYPT_MODE, key(false),
                    new GCMParameterSpec(128, Arrays.copyOfRange(payload, 1, 1 + NONCE_BYTES)));
            cipher.updateAAD(new byte[]{VERSION});
            byte[] plain = cipher.doFinal(payload, 1 + NONCE_BYTES, payload.length - 1 - NONCE_BYTES);
            return new JSONObject(new String(plain, StandardCharsets.UTF_8));
        }
    }

    void save(JSONObject profile) throws Exception {
        synchronized (PrivatePairingStore.class) {
            Cipher cipher = Cipher.getInstance(TRANSFORM);
            cipher.init(Cipher.ENCRYPT_MODE, key(true));
            byte[] nonce = cipher.getIV();
            if (nonce.length != NONCE_BYTES) throw new IOException("Unexpected profile nonce length");
            cipher.updateAAD(new byte[]{VERSION});
            byte[] encrypted = cipher.doFinal(profile.toString().getBytes(StandardCharsets.UTF_8));
            FileOutputStream output = file.startWrite();
            try {
                output.write(VERSION);
                output.write(nonce);
                output.write(encrypted);
                file.finishWrite(output);
            } catch (IOException error) {
                file.failWrite(output);
                throw error;
            }
        }
    }

    void clear() {
        synchronized (PrivatePairingStore.class) {
            file.delete();
        }
    }
}
