package com.miru.companion;

import java.nio.charset.StandardCharsets;
import java.util.UUID;

/** Fixed handoff types only; never accepts an arbitrary Intent or package name. */
final class PhoneActionPolicy {
    static String uuid(String value) {
        if (value == null || !UUID.fromString(value).toString().equals(value)) {
            throw new IllegalArgumentException("Invalid phone request ID");
        }
        return value;
    }

    static void payload(String kind, String number, String message) {
        if (!("call".equals(kind) || "sms".equals(kind)) || number == null
                || !number.matches("\\+[1-9][0-9]{6,14}") || message == null
                || message.codePointCount(0, message.length()) > 1000
                || !StandardCharsets.UTF_8.newEncoder().canEncode(message)
                || message.getBytes(StandardCharsets.UTF_8).length > 4000
                || ("call".equals(kind) && !message.isEmpty())
                || ("sms".equals(kind) && message.trim().isEmpty())) {
            throw new IllegalArgumentException("Invalid phone request payload");
        }
        for (int i=0; i<message.length(); i++) {
            if (Character.isISOControl(message.charAt(i)) && message.charAt(i) != '\n') {
                throw new IllegalArgumentException("Invalid message text");
            }
        }
    }

    static String action(String kind) {
        if ("call".equals(kind)) return "android.intent.action.DIAL";
        if ("sms".equals(kind)) return "android.intent.action.SENDTO";
        throw new IllegalArgumentException("Unsupported handoff");
    }

    static String uri(String kind, String number) {
        payload(kind, number, "sms".equals(kind) ? "validation" : "");
        return ("call".equals(kind) ? "tel:" : "smsto:") + number;
    }

    static final class Preview {
        final String id, kind, number, message, digest, state, recipientLabel;
        final long revision, expiresAt;
        Preview(String id, String kind, String number, String message, String digest,
                String state, long revision, long expiresAt) {
            this(id,kind,number,message,digest,state,revision,expiresAt,"");
        }
        Preview(String id, String kind, String number, String message, String digest,
                String state, long revision, long expiresAt, String recipientLabel) {
            this.id = uuid(id);
            payload(kind, number, message);
            if (digest == null || !digest.matches("[0-9a-f]{64}") || revision < 1
                    || expiresAt <= 0 || !("draft".equals(state) || "confirmed".equals(state))) {
                throw new IllegalArgumentException("Request is no longer reviewable");
            }
            this.kind=kind; this.number=number; this.message=message; this.digest=digest;
            this.state=state; this.revision=revision; this.expiresAt=expiresAt;
            if (recipientLabel==null || recipientLabel.codePointCount(0,recipientLabel.length())>80
                    || !StandardCharsets.UTF_8.newEncoder().canEncode(recipientLabel)) {
                throw new IllegalArgumentException("Invalid recipient label");
            }
            for (int i=0;i<recipientLabel.length();i++) {
                if (Character.isISOControl(recipientLabel.charAt(i))) throw new IllegalArgumentException("Invalid recipient label");
            }
            this.recipientLabel=recipientLabel;
        }
        boolean live(long epochSeconds) { return epochSeconds < expiresAt; }
        boolean samePayload(Preview other) {
            return id.equals(other.id) && digest.equals(other.digest) && kind.equals(other.kind)
                    && number.equals(other.number) && message.equals(other.message) && expiresAt == other.expiresAt
                    && recipientLabel.equals(other.recipientLabel);
        }
    }
}
