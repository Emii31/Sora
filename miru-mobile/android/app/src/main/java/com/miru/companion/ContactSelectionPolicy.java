package com.miru.companion;

import java.net.URI;
import java.nio.charset.StandardCharsets;

/** Selected-row access and explicit form validation; no country/recipient guessing. */
final class ContactSelectionPolicy {
    static boolean localAppPage(String page,String origin) {
        try {
            URI url=new URI(page), base=new URI(ReminderDelivery.localOrigin(origin));
            return "http".equals(url.getScheme()) && "127.0.0.1".equals(url.getHost())
                    && url.getPort()==base.getPort() && url.getRawUserInfo()==null
                    && ("/app".equals(url.getPath()) || "/app/".equals(url.getPath()));
        } catch (Exception error) { return false; }
    }
    static void selectedUri(String value) {
        try {
            URI uri=new URI(value);
            String path=uri.getPath();
            if (!"content".equals(uri.getScheme()) || uri.getAuthority()==null || uri.getAuthority().isEmpty()
                    || uri.getRawUserInfo()!=null || uri.getRawQuery()!=null || uri.getRawFragment()!=null
                    || path==null || !path.substring(path.lastIndexOf('/')+1).matches("[1-9][0-9]{0,18}")) {
                throw new IllegalArgumentException();
            }
            for (String segment:path.split("/")) {
                if (".".equals(segment) || "..".equals(segment)) throw new IllegalArgumentException();
            }
        } catch (Exception error) { throw new IllegalArgumentException("Select one phone-number row"); }
    }
    static String label(String value,boolean optional) {
        if (value==null) throw new IllegalArgumentException("Enter contact text");
        value=value.trim();
        if ((!optional && value.isEmpty()) || value.codePointCount(0,value.length())>80
                || !StandardCharsets.UTF_8.newEncoder().canEncode(value)) {
            throw new IllegalArgumentException("Use 1–80 printable characters for the name and at most 80 for the alias");
        }
        for (int i=0;i<value.length();) {
            int point=value.codePointAt(i),type=Character.getType(point);
            if (Character.isISOControl(point) || type==Character.FORMAT || type==Character.UNASSIGNED
                    || type==Character.SURROGATE || type==Character.LINE_SEPARATOR || type==Character.PARAGRAPH_SEPARATOR
                    || (Character.isSpaceChar(point) && point!=' ')) {
                throw new IllegalArgumentException("Use printable contact text");
            }
            i+=Character.charCount(point);
        }
        return value;
    }
    static String numberForReview(String raw,String normalized) {
        if (raw==null || raw.length()>128 || normalized==null || normalized.length()>64) {
            throw new IllegalArgumentException("Invalid selected number");
        }
        if (normalized.matches("\\+[1-9][0-9]{6,14}")) return normalized;
        String stripped=raw.trim().replaceAll("[ ().-]","");
        return stripped.matches("\\+[1-9][0-9]{6,14}")?stripped:raw;
    }
    static String internationalNumber(String value) {
        value=value==null?"":value.trim();
        if (!value.matches("\\+[1-9][0-9]{6,14}")) {
            throw new IllegalArgumentException("Enter the exact international number with + and country code");
        }
        return value;
    }
}
