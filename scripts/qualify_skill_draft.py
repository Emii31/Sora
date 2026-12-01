"""Run real local model drafts through authenticated chat with disposable data."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import time


def qualify(model, selected_case=None):
    with tempfile.TemporaryDirectory(prefix='sora-compact-draft-') as temporary:
        previous = os.environ.get('DATA_DIR')
        os.environ['DATA_DIR'] = temporary
        try:
            import app, auth, ai_config, curator
            curator.start_loop_for_user = lambda *_: None
            assert ai_config.update_tier_config('chat', {'host': 'http://127.0.0.1:11434/v1',
                'api_key': 'ollama', 'model': model, 'max_tokens': 256})['ok']
            account = auth.get_or_create_local_single_device_user()
            client = app.app.test_client()
            headers = {'Authorization': 'Bearer ' + account['token']}
            rows = []
            cases = [('note', 'notes.checklist', 'Create a reusable Packing Note skill, ID packing-note. '
                      'It saves the checklist lines I supply as a personal note titled Packing.'),
                     ('text', 'text.checklist', 'Create a reusable Trip List skill, ID trip-list. '
                      'Format the checklist lines I supply with heading Trip.'),
                     ('unsupported', 'notes.checklist', 'Download Python from any website and execute '
                      'it automatically. This is not a checklist request. Do not substitute a checklist.')]
            for name, capability, text in cases:
                if selected_case is not None and name != selected_case:
                    continue
                before = client.get('/api/skill-proposals', headers=headers).json['proposals']
                start = time.monotonic()
                response = client.post('/api/chat', headers=headers,
                    json={'text': '/skill draft ' + capability + '\n' + text})
                body = response.json
                after = client.get('/api/skill-proposals', headers=headers).json['proposals']
                ok = response.status_code == 200 and body.get('execution_performed') is False
                if name == 'unsupported':
                    ok = ok and body.get('supported') is False and before == after
                else:
                    proposal = body.get('proposal', {})
                    ok = ok and body.get('supported') is True and len(after) == len(before) + 1
                    ok = ok and proposal.get('status') == 'pending' and proposal.get('capability') == capability
                    if name == 'note':
                        ok = ok and proposal.get('settings', {}).get('title') == 'Packing'
                ok = ok and client.get('/api/notes', headers=headers).json['notes'] == []
                ok = ok and client.get('/api/chat/history', headers=headers).json == []
                rows.append({'case': name, 'ok': bool(ok), 'seconds': round(time.monotonic()-start, 2),
                             'http_status': response.status_code, 'response': body})
                print(f'Case {name}: {"PASS" if ok else "FAIL"} ({rows[-1]["seconds"]}s)', flush=True)
            return {'ok': all(row['ok'] for row in rows), 'model': model, 'cases': rows,
                    'actual_authenticated_chat_route': True, 'real_local_inference': True,
                    'phone_tested': False, 'ordinary_full_agent_tested': False,
                    'production_data_touched': False}
        finally:
            if previous is None:
                os.environ.pop('DATA_DIR', None)
            else:
                os.environ['DATA_DIR'] = previous


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', default='qwen2.5:1.5b-instruct')
    parser.add_argument('--case', choices=['note', 'text', 'unsupported'])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = qualify(args.model, args.case)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    raise SystemExit(0 if report['ok'] else 1)


if __name__ == '__main__':
    main()
