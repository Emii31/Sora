package com.miru.companion;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.database.MatrixCursor;
import android.net.Uri;
import android.os.Bundle;
import android.provider.ContactsContract.CommonDataKinds.Phone;
import java.util.concurrent.atomic.AtomicInteger;

/** Literal synthetic rows only. Never reads/writes the real contacts provider. */
public final class SelectedContactFixtureProvider extends ContentProvider {
    private final AtomicInteger queries=new AtomicInteger();
    @Override public boolean onCreate(){return true;}
    @Override public String getType(Uri uri){return Phone.CONTENT_ITEM_TYPE;}
    @Override public Cursor query(Uri uri,String[] projection,String selection,String[] args,String sort){
        queries.incrementAndGet();
        if("3".equals(uri.getLastPathSegment()))throw new SecurityException("Synthetic permission denial");
        if(!("1".equals(uri.getLastPathSegment()) || "2".equals(uri.getLastPathSegment())) || selection!=null || args!=null || sort!=null)throw new IllegalArgumentException("Only selected synthetic rows exist");
        if(projection==null || projection.length!=3)throw new IllegalArgumentException("Only selected phone columns allowed");
        MatrixCursor cursor=new MatrixCursor(projection);Object[] values=new Object[projection.length];
        for(int i=0;i<projection.length;i++){
            if(Phone.DISPLAY_NAME.equals(projection[i]))values[i]="Synthetic Amma";
            else if(Phone.NUMBER.equals(projection[i]))values[i]="+1 (202) 555-0100";
            else if(Phone.NORMALIZED_NUMBER.equals(projection[i]))values[i]="+12025550100";
            else throw new IllegalArgumentException("Unexpected projection");
        }
        cursor.addRow(values);
        if("2".equals(uri.getLastPathSegment()))cursor.addRow(values);
        return cursor;
    }
    @Override public Bundle call(String method,String argument,Bundle extras){
        if("reset".equals(method))queries.set(0);
        Bundle result=new Bundle();result.putInt("queries",queries.get());return result;
    }
    @Override public Uri insert(Uri uri,ContentValues values){throw new UnsupportedOperationException();}
    @Override public int delete(Uri uri,String where,String[] args){throw new UnsupportedOperationException();}
    @Override public int update(Uri uri,ContentValues values,String where,String[] args){throw new UnsupportedOperationException();}
}
