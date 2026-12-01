"""Exercise registered skill tools in real isolated HTTP/background contexts.

The temporary server gets a fixture-only route. Production app routes are unchanged.
No model inference, owner data, phone access or approval by the agent is involved.
"""
import argparse
import json
from pathlib import Path
import tempfile

import qualify_memory_sync as harness


FIXTURE = r'''
@app.app.post('/api/_qualify-agent-tools')
def qualify_agent_tools():
    from flask import g, request, jsonify
    from queue import Queue
    from threading import Thread
    import core, skill_agent
    from tools import ToolRegistry
    body = request.get_json()
    identity, directory = g.user_id, g.user_data_dir
    batch = [{'_user_id': identity, '_skill_owner_authorized': skill_agent.request_is_owner()}]
    if body.get('mixed'):
        batch.append({'_user_id': identity})
    result = Queue()
    def worker():
        with app.app.app_context():
            core._csm_set_thread_context(identity, directory)
            skill_agent.set_background_authority(batch, identity)
            registry = ToolRegistry.auto_discover()
            tool = body.get('tool')
            if tool not in {'inspect_skills', 'propose_skill'}:
                result.put({'status': 'error'})
                return
            result.put(registry.get(tool).execute(body.get('args', {})))
    thread = Thread(target=worker, daemon=True)
    thread.start()
    thread.join(5)
    if thread.is_alive() or result.empty():
        return jsonify({'status': 'error', 'message': 'Fixture worker failed'}), 500
    return jsonify(result.get())
'''


def qualify():
    original = harness.SERVER_CODE
    marker = "server = make_server('127.0.0.1', 0, app.app)"
    assert original.count(marker) == 1
    harness.SERVER_CODE = original.replace(marker, FIXTURE + '\n' + marker)
    try:
        with tempfile.TemporaryDirectory(prefix="sora-agent-skills-") as temporary:
            backend = harness.Backend(Path(temporary) / 'owner')
            try:
                backend.start()
                args = {'skill_id': 'packing', 'name': 'Packing', 'description': 'Save packing list',
                        'capability': 'notes.checklist', 'settings': {'title': 'Packing'}}
                def tool(name, values, mixed=False):
                    return backend.request('POST', '/api/_qualify-agent-tools',
                                           {'tool': name, 'args': values, 'mixed': mixed})
                assert tool('inspect_skills', {})['proposals'] == []
                pending = tool('propose_skill', args)
                proposal = pending['proposal']
                assert pending['status'] == 'ok' and proposal['status'] == 'pending'
                assert not pending['execution_performed'] and not pending['approval_changed']
                read = tool('inspect_skills', {'skill_id': 'packing', 'version': 1})
                assert read['proposal']['digest'] == proposal['digest']
                assert tool('propose_skill', {**args, 'confirm': True})['status'] == 'error'
                assert tool('propose_skill', args, mixed=True)['status'] == 'error'
                assert backend.request('GET', '/api/notes')['notes'] == []
                backend.request('POST', '/api/skill-proposals/packing/1/approve',
                                {'digest': proposal['digest'], 'confirm': True})
                backend.request('PUT', '/api/skill-proposals/packing/control',
                                {'mode': 'disabled', 'revision': 0, 'confirm': True})
                backend.stop()
                backend.start()
                repeated = tool('propose_skill', args)
                assert not repeated['created'] and repeated['proposal']['status'] == 'approved'
                assert repeated['control']['mode'] == 'disabled'
                changed = tool('propose_skill', {**args, 'settings': {'title': 'New packing'}})
                assert changed['proposal']['version'] == 2 and changed['proposal']['status'] == 'pending'
                assert backend.request('GET', '/api/notes')['notes'] == []
                return {'ok': True, 'real_http_and_background_worker': True,
                        'real_registry_tools': True, 'new_versions_pending': True,
                        'agent_cannot_approve': True, 'mixed_authority_batch_denied': True,
                        'owner_disablement_survives_restart_and_duplicate': True,
                        'notes_created': 0, 'model_inference_tested': False,
                        'production_app_route_added': False, 'production_data_touched': False}
            finally:
                backend.stop()
    finally:
        harness.SERVER_CODE = original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    text = json.dumps(qualify(), indent=2) + '\n'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main()
