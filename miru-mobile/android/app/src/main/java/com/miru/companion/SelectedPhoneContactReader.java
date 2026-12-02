package com.miru.companion;

import android.content.ContentResolver;
import android.database.Cursor;
import android.net.Uri;
import android.provider.ContactsContract.CommonDataKinds.Phone;
import java.io.IOException;

/** Queries exactly the returned selected row and three columns; never a list URI. */
final class SelectedPhoneContactReader {
    static final class Selected {
        final String name,number;
        Selected(String name,String number) { this.name=name; this.number=number; }
    }
    static Selected read(ContentResolver resolver,Uri uri) throws Exception {
        if (uri==null) throw new IOException("No selected phone row");
        ContactSelectionPolicy.selectedUri(uri.toString());
        String[] projection={Phone.DISPLAY_NAME,Phone.NUMBER,Phone.NORMALIZED_NUMBER};
        try (Cursor cursor=resolver.query(uri,projection,null,null,null)) {
            if (cursor==null || cursor.getCount()!=1 || !cursor.moveToFirst()) throw new IOException("Choose exactly one phone number");
            String name=column(cursor,Phone.DISPLAY_NAME,true),raw=column(cursor,Phone.NUMBER,false);
            String normalized=column(cursor,Phone.NORMALIZED_NUMBER,true);
            if (name.codePointCount(0,name.length())>256) throw new IOException("Selected name too long");
            return new Selected(name,ContactSelectionPolicy.numberForReview(raw,normalized));
        }
    }
    private static String column(Cursor cursor,String key,boolean nullable) throws Exception {
        int index=cursor.getColumnIndexOrThrow(key);
        if (cursor.isNull(index) && nullable) return "";
        if (cursor.getType(index)!=Cursor.FIELD_TYPE_STRING) throw new IOException("Invalid selected contact data");
        return cursor.getString(index);
    }
}
