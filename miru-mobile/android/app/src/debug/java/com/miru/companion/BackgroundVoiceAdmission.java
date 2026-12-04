package com.miru.companion;

import java.util.UUID;

/** One-use, short-lived start authorization issued by the visible owner control. */
final class BackgroundVoiceAdmission {
    private String ticket;
    private long expires;
    synchronized String issue(long now,boolean visible,boolean permitted,boolean ownerActive){
        if(!visible||!permitted||!ownerActive||ticket!=null)throw new IllegalStateException("Visible authorized owner required");
        ticket=UUID.randomUUID().toString();expires=now+3000;return ticket;
    }
    synchronized boolean consume(String value,long now,boolean ownerActive){
        boolean accepted=ticket!=null&&ticket.equals(value)&&now<expires&&ownerActive;
        ticket=null;return accepted;
    }
    synchronized void cancel(){ticket=null;}
}
