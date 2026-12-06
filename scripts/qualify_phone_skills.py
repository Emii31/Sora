"""Qualify native skill review with a fresh synthetic Android account only."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from uuid import uuid4
from scripts.qualify_android_reminders import adb, packages, voice_fingerprint, apk_identity, TARGET, TEST

CHECKS = {'sample_preview_has_no_note_effect', 'cancel_does_not_approve', 'exact_version_approval',
          'selection_and_idempotent_retry', 'cancel_does_not_disable', 'explicit_disable',
          'stale_revision_refused', 'account_change_closes_view', 'review_did_not_execute_skill',
          'foreground_template_created_pending','foreground_input_cancel_no_effect','foreground_reviewed_run_saved_note',
          'foreground_saved_run_reopened','foreground_local_forget_keeps_note'}
CLIENT_CHECKS = {'sample_preview_has_no_note_effect','exact_version_approval','selection_and_idempotent_retry',
                 'explicit_disable','stale_revision_refused','account_session_refused','digest_mismatch_refused','no_skill_execution'}
EXECUTION_CHECKS = {'exact_input_preview_no_note_effect','saved_before_execution','different_pending_run_refused',
                    'actual_process_restart','interrupted_atomic_write_recovered','same_uuid_replayed_once',
                    'owner_edits_preserved','completed_receipt_persisted','disabled_replay_refused',
                    'deleted_note_not_recreated','different_discard_refused','account_change_blocks_saved_input'}
CREATION_CHECKS = {'creation_pending_only','same_id_repeat_idempotent','changed_template_new_immutable_version',
                   'pending_run_refused','explicit_approval_required','text_preview_has_no_note_effect',
                   'text_run_saves_no_note','text_receipt_persisted','note_template_pending_without_note','account_change_prevents_creation'}
SPOKEN_CHECKS = {'completed_voice_route_without_audio','pending_only_preparation','same_spoken_request_deduplicated',
                 'listing_reports_pending','voice_run_refused','exact_reply_persisted_for_bridge','no_note_or_approval_effect'}


def qualify(apk, test_apk, aapt, raw_logs, client_only=False, execution_only=False,creation_only=False,spoken_only=False):
    screen_free=client_only or execution_only or creation_only or spoken_only
    if sum((client_only,execution_only,creation_only,spoken_only))>1:raise ValueError('Choose one qualification mode')
    if apk_identity(aapt, apk) != TARGET or apk_identity(aapt, test_apk) != TEST:
        raise ValueError('Use only disposable standard-package app/test APKs')
    if {TARGET, TEST} & packages():
        raise RuntimeError('Refusing to replace existing app or test data')
    busy = subprocess.run(['adb', '-d', 'shell', 'curl', '--silent', '--max-time', '2',
                           'http://127.0.0.1:5001/api/health'], capture_output=True, timeout=6)
    if busy.returncode == 0:
        raise RuntimeError('Phone backend occupied; do not stop its owner')
    if not screen_free:
        policy = adb('shell','dumpsys','window','policy')
        if not re.search(r'\bshowing=false\b',policy) or not re.search(r'\binputRestricted=false\b',policy):
            raise RuntimeError('Unlock the phone before foreground review testing; no app was installed')
    approved = voice_fingerprint()
    serial = adb('get-serialno')
    hashes = {TARGET: hashlib.sha256(apk.read_bytes()).hexdigest(), TEST: hashlib.sha256(test_apk.read_bytes()).hexdigest()}
    raw_logs.mkdir(parents=True, exist_ok=True)
    log = '/data/local/tmp/sora-skills-' + uuid4().hex + '.log'
    receipt = {'serial': serial, 'apk_hashes': hashes, 'owned_log': log, 'cleanup_complete': False}
    def save_receipt():
        (raw_logs / 'control_resources.json').write_text(json.dumps(receipt, indent=2)+'\n')
    save_receipt()
    try:
        adb('install', apk, timeout=120)
        adb('install', test_apk, timeout=90)
        adb('shell', 'run-as', TARGET, 'mkdir', '-p', 'files')
        adb('shell', 'run-as', TARGET, 'touch', 'files/sora-skills-review-test-only')
        methods = ('completedSpokenSkillPreparationWithoutAudio',) if spoken_only else ('clientTemplateCreationAndTextRunWithoutForeground',) if creation_only else ('prepareRunForRestart','afterProcessRestartReplaysWithoutDuplicate') if execution_only else (
            ('clientReviewWithoutForeground',) if client_only else ('reviewPreviewApprovalSelectionAndSessionRefusal','foregroundCreationPreviewRunAndReceiptResume'))
        for index,method in enumerate(methods):
            if index:adb('shell','am','force-stop',TARGET)
            adb('shell','rm','-f',log)
            adb('shell', 'umask 077; nohup am instrument -w -r -e sora_disposable_skills_test 1 '
                '-e class com.miru.companion.PhoneSkillsInstrumentedTest#'+method+' '+TEST+
                '/androidx.test.runner.AndroidJUnitRunner > '+log+' 2>&1 < /dev/null &')
            end = time.monotonic()+240
            while time.monotonic() < end:
                result = subprocess.run(['adb', '-d', 'shell', 'cat', log], capture_output=True, text=True, timeout=8)
                text = result.stdout+result.stderr
                if result.returncode == 0 and ('INSTRUMENTATION_CODE:' in text or 'INSTRUMENTATION_FAILED' in text):
                    (raw_logs/(method+'.txt')).write_text(text)
                    if 'OK (1 test)' not in text or 'FAILURES' in text:
                        raise RuntimeError('Native skill test failed; inspect local evidence: '+method)
                    break
                time.sleep(.5)
            else:raise RuntimeError('Native skill test timed out')
        filename = 'skills-spoken-report.json' if spoken_only else 'skills-creation-report.json' if creation_only else 'skills-execution-report.json' if execution_only else 'skills-client-report.json' if client_only else 'skills-review-report.json'
        checks = SPOKEN_CHECKS if spoken_only else CREATION_CHECKS if creation_only else EXECUTION_CHECKS if execution_only else CLIENT_CHECKS if client_only else CHECKS
        report = json.loads(adb('exec-out', 'run-as', TARGET, 'cat', 'files/'+filename))
        if (set(report) != checks | {'real_owner_data_accessed', 'microphone_used', 'speaker_used'}
                or any(report[key] is not True for key in checks)
                or any(report[key] is not False for key in ('real_owner_data_accessed', 'microphone_used', 'speaker_used'))):
            raise RuntimeError('Incomplete skill review report')
    finally:
        if adb('get-serialno') != serial:
            raise RuntimeError('Reconnect the same phone for disposable cleanup')
        installed = packages()
        for package in (TEST, TARGET):
            if package not in installed:
                continue
            location = adb('shell', 'pm', 'path', package).removeprefix('package:')
            if (not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk', location)
                    or adb('shell', 'sha256sum', location).split()[0] != hashes[package]):
                raise RuntimeError('Refusing to remove an unrecognized test package')
        if TARGET in installed:
            adb('shell', 'am', 'force-stop', TARGET)
        adb('shell', 'rm', '-f', log)
        for package in (TEST, TARGET):
            if package in installed:
                adb('uninstall', package, timeout=45)
        receipt['cleanup_complete'] = True
        save_receipt()
    if {TARGET, TEST} & packages() or voice_fingerprint() != approved:
        raise RuntimeError('Cleanup or approved voice preservation failed')
    return {'ok': True, **report, 'disposable_apps_removed': True, 'approved_voice_apk_unchanged': True,
            'approved_app_not_stopped': True, 'foreground_ui_tested':not screen_free,'wifi_or_peer_used': False, 'apk_hashes': hashes}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('apk', 'test-apk', 'aapt', 'raw-logs', 'output'):
        parser.add_argument('--'+key, type=Path, required=True)
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--client-only',action='store_true',help='No Activity or foreground interaction; UI verification stays pending')
    modes.add_argument('--execution-only',action='store_true',help='Synthetic execution/restart with no Activity, recording or playback')
    modes.add_argument('--creation-only',action='store_true',help='Synthetic template submission/text run with no Activity or recording')
    modes.add_argument('--spoken-only',action='store_true',help='Synthetic completed-voice HTTP preparation; no recording or playback')
    args = parser.parse_args()
    result = qualify(args.apk, args.test_apk, args.aapt, args.raw_logs,args.client_only,args.execution_only,args.creation_only,args.spoken_only)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(result, indent=2)+'\n'
    args.output.write_text(text)
    print(text, end='')
