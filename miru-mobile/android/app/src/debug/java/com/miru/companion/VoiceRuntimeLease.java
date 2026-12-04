package com.miru.companion;

import java.util.concurrent.atomic.AtomicReference;

/** Process-local exclusivity for the fixed native voice ports; no persisted state. */
final class VoiceRuntimeLease implements AutoCloseable {
    private static final AtomicReference<VoiceRuntimeLease> OWNER=new AtomicReference<>();
    private VoiceRuntimeLease(){}
    static VoiceRuntimeLease tryAcquire(){
        VoiceRuntimeLease next=new VoiceRuntimeLease();return OWNER.compareAndSet(null,next)?next:null;
    }
    @Override public void close(){OWNER.compareAndSet(this,null);}
}
