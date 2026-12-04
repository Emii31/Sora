"""Read bounded wake-check counters after owner Stop; optionally remove the owned test app."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from scripts.qualify_android_reminders import adb, voice_fingerprint, TARGET


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--control',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--remove',action='store_true',help='Only after the owner finished the test')
    a=p.parse_args();control=json.loads(a.control.read_text())
    if control['package']!=TARGET or not control['cleanup_pending']:raise ValueError('Not an active owned check')
    if hashlib.sha256(adb('get-serialno').encode()).hexdigest()!=control['serial_sha256']:raise RuntimeError('Use the same test phone')
    location=adb('shell','pm','path',TARGET).removeprefix('package:')
    if not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk',location) or adb('shell','sha256sum',location).split()[0]!=control['apk_sha256']:
        raise RuntimeError('Different installed package; do not access or remove it')
    result=json.loads(adb('shell','run-as',TARGET,'cat','files/wake-check-result.json'))
    expected={'detections','frames','peak_score','max_frame_rms','threshold','audio_saved','audio_sent','failed'}
    if set(result)!=expected or result['audio_saved'] is not False or result['audio_sent'] is not False:
        raise ValueError('Unexpected bounded report')
    if (type(result['detections']) is not int or not 0<=result['detections']<=50 or type(result['frames']) is not int
            or not 0<=result['frames']<=1200 or not 0<=result['peak_score']<=1 or not 0<=result['max_frame_rms']<=32768
            or result['threshold']!=.3 or type(result['failed']) is not bool):raise ValueError('Invalid counter report')
    before=voice_fingerprint()
    if a.remove:
        adb('uninstall',TARGET,timeout=45);control['cleanup_pending']=False;a.control.write_text(json.dumps(control,indent=2)+'\n')
    if voice_fingerprint()!=before:raise RuntimeError('Daily APK preservation failed')
    report={**result,'test_app_removed':a.remove,'daily_apk_unchanged':True,'raw_recordings_or_transcripts_collected':False}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
