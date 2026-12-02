package com.miru.companion;

import android.content.ContentProvider;
import android.content.ContentValues;
import android.database.Cursor;
import android.net.Uri;
import android.os.ParcelFileDescriptor;
import java.io.File;
import java.io.FileNotFoundException;

/** Test APK only: one synthetic enrollment bundle, no real filesystem picker. */
public class MemoryInviteFixtureProvider extends ContentProvider {
    public boolean onCreate(){return true;}
    private void valid(Uri uri)throws FileNotFoundException {
        if(!"content".equals(uri.getScheme()) || !"com.miru.companion.test.memoryinvite".equals(uri.getAuthority())
                || !"/bundle".equals(uri.getPath()) || uri.getQuery()!=null || uri.getFragment()!=null)throw new FileNotFoundException();
    }
    public ParcelFileDescriptor openFile(Uri uri,String mode)throws FileNotFoundException {
        valid(uri);if(!"r".equals(mode))throw new FileNotFoundException();
        return ParcelFileDescriptor.open(new File(getContext().getFilesDir(),"native-enrollment-bundle.json"),ParcelFileDescriptor.MODE_READ_ONLY);
    }
    public String getType(Uri uri){return "application/json";}
    public Cursor query(Uri u,String[] p,String s,String[] a,String sort){throw new UnsupportedOperationException();}
    public Uri insert(Uri u,ContentValues v){throw new UnsupportedOperationException();}
    public int update(Uri u,ContentValues v,String s,String[] a){throw new UnsupportedOperationException();}
    public int delete(Uri u,String s,String[] a){throw new UnsupportedOperationException();}
}
