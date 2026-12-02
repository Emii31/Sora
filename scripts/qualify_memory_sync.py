"""Qualify portable core-memory exchange against two disposable HTTP backends.

Uses synthetic memory, separate processes/account directories, real authentication
and the owner CLI. No production config, models, phone, database service or cloud.
"""
import argparse
import ipaddress
from contextlib import closing
from http.client import HTTPConnection
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
SERVER_CODE = r'''
import json, os, sys
from pathlib import Path
import app, auth, curator
from werkzeug.serving import make_server
curator.start_loop_for_user = lambda *args: None
account = auth.get_or_create_local_single_device_user()
marker = Path(auth.get_user_data_dir(account['user_id'])) / '.dataset-qualified'
if os.environ.get('SORA_SYNC_QUALIFY_DATASETS') == '1' and not marker.exists():
    import memory, memory_router, notes_api, journal
    with app.app.test_request_context('/api/core-memory', headers={'Authorization': 'Bearer ' + account['token']}):
        assert auth.check_request() is None
        for number in range(6):
            notes_api.create_personal_note('Synthetic note ' + str(number), 'Green tea ' + str(number))
        memory.write_file('projects/qualify/main.md', 'Synthetic archival project')
        memory.write_file('self/preferences.md', 'Synthetic green tea preference')
        memory_router.upsert_slot('project', {'id': 'qualify', 'title': 'Synthetic project',
            'main_file': 'projects/qualify/main.md', 'status': 'active', 'aliases': [], 'summary': 'Qualification'})
        journal._save_journal('2026-11-29', {'date': '2026-11-29', 'title': 'Synthetic journal',
            'narrative': 'A synthetic day with tea.', 'mood': {}, 'stats': {}, 'highlights': []})
    marker.touch(mode=0o600)
server = make_server('127.0.0.1', 0, app.app)
tls_port = None
if os.environ.get('SORA_SYNC_QUALIFY_CERT'):
    import threading
    from scripts.serve_private_pairing import wifi_app, tls_context
    context = tls_context(os.environ['SORA_SYNC_QUALIFY_CERT'], os.environ['SORA_SYNC_QUALIFY_KEY'])
    private = make_server(os.environ.get('SORA_SYNC_QUALIFY_BIND', '127.0.0.1'),
                          int(os.environ.get('SORA_SYNC_QUALIFY_TLS_PORT', '0')), wifi_app(app.app), ssl_context=context)
    threading.Thread(target=private.serve_forever, daemon=True).start()
    tls_port = private.server_port
path = Path(sys.argv[1])
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'w') as stream:
    json.dump({'port': server.server_port, 'token': account['token'], 'tls_port': tls_port}, stream)
server.serve_forever()
'''


class Backend:
    def __init__(self, directory, seed_datasets=False, private_tls=None, private_bind='127.0.0.1', private_port=0):
        address = ipaddress.IPv4Address(private_bind)
        private_ranges = ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')
        if not (address.is_loopback or any(address in ipaddress.IPv4Network(net) for net in private_ranges)):
            raise ValueError('Test TLS listener requires a specific private address')
        if type(private_port) is not int or not 0<=private_port<=65535:
            raise ValueError('Use a valid test TLS port')
        self.private_bind = str(address)
        self.private_port = private_port
        self.directory = directory
        directory.mkdir()
        self.process = None
        self.seed_datasets = seed_datasets
        self.private_tls = private_tls

    def start(self):
        ready = self.directory / "ready.json"
        ready.unlink(missing_ok=True)
        env = dict(os.environ, DATA_DIR=str(self.directory / "data"), PYTHONPATH=str(ROOT))
        env['SORA_SYNC_QUALIFY_BIND'] = self.private_bind
        env['SORA_SYNC_QUALIFY_TLS_PORT'] = str(self.private_port)
        env["SORA_SYNC_QUALIFY_DATASETS"] = "1" if self.seed_datasets else "0"
        env.pop("SORA_SYNC_QUALIFY_CERT", None)
        env.pop("SORA_SYNC_QUALIFY_KEY", None)
        if self.private_tls:
            env["SORA_LOCAL_PAIRING"] = "1"
            env["SORA_SYNC_QUALIFY_CERT"], env["SORA_SYNC_QUALIFY_KEY"] = map(str, self.private_tls)
        self.log = (self.directory / "server.log").open("ab")
        self.process = subprocess.Popen([sys.executable, "-c", SERVER_CODE, str(ready)],
                                        cwd=ROOT, env=env, stdout=self.log, stderr=self.log)
        deadline = time.monotonic() + 40
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                raise RuntimeError("Disposable backend failed to start")
            if ready.exists():
                try:
                    state = json.loads(ready.read_text())
                except ValueError:
                    time.sleep(0.05)
                    continue
                self.port, self.token = state["port"], state["token"]
                self.tls_port = state["tls_port"]
                self.config = self.directory / "owner.json"
                fd = os.open(self.config, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(fd, "w") as stream:
                    json.dump({"mode": "local", "auth_token": self.token}, stream)
                return
            time.sleep(0.05)
        raise RuntimeError("Disposable backend startup timed out")

    def stop(self):
        if self.process is not None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)
            self.process = None
            self.log.close()

    def request(self, method, route, payload=None):
        raw = None if payload is None else json.dumps(payload).encode()
        with closing(HTTPConnection("127.0.0.1", self.port, timeout=10)) as connection:
            connection.request(method, route, raw, headers={
                "Authorization": "Bearer " + self.token, "Content-Type": "application/json"})
            with connection.getresponse() as response:
                if response.status not in {200, 201, 204}:
                    raise RuntimeError(f"Disposable backend request failed with HTTP {response.status}")
                return None if response.status == 204 else json.loads(response.read())

    def core(self):
        return self.request("GET", "/api/core-memory")["blocks"]["human"]

    def edit(self, content):
        self.request("PATCH", "/api/core-memory/human", {
            "content": content, "expected_revision": self.core()["revision"]})

    def cli(self, *arguments):
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / "memory_sync.py"),
                                 "--config", str(self.config), "--port", str(self.port), *arguments],
                                cwd=ROOT, capture_output=True, text=True, timeout=25)
        if result.returncode:
            raise RuntimeError(f"Owner CLI command {arguments[0]} failed")
        return result.stdout


def qualify():
    with tempfile.TemporaryDirectory(prefix="sora-replica-http-") as temporary:
        root = Path(temporary)
        phone, laptop = Backend(root / "phone"), Backend(root / "laptop")
        try:
            phone.start()
            laptop.start()
            phone_id = json.loads(phone.cli("identity"))["replica_id"]
            laptop_id = json.loads(laptop.cli("identity"))["replica_id"]
            assert phone_id != laptop_id
            phone.cli("trust", laptop_id)
            laptop.cli("trust", phone_id)

            def transfer(source, target, name):
                path = root / (name + ".json")
                source.cli("export", "--out", str(path))
                assert path.stat().st_mode & 0o777 == 0o600
                target.cli("import", "--file", str(path))
                return path

            phone.edit("Synthetic preference: green tea")
            initial = transfer(phone, laptop, "initial")
            assert laptop.core()["content"] == phone.core()["content"]
            revision = laptop.core()["revision"]
            laptop.cli("import", "--file", str(initial))
            assert laptop.core()["revision"] == revision
            transfer(laptop, phone, "baseline-return")

            # Both backends edit independently while no exchange takes place.
            phone.edit("Synthetic phone correction")
            laptop.edit("Synthetic laptop correction")
            transfer(phone, laptop, "conflicting")
            assert laptop.core()["content"] == "Synthetic laptop correction"
            review = root / "review.json"
            laptop.cli("conflicts", "--out", str(review))
            [conflict] = json.loads(review.read_text())["conflicts"]
            laptop.cli("resolve", "--id", conflict["id"], "--expected-version",
                       conflict["expected_version"], "--choice", "incoming")
            transfer(laptop, phone, "resolved")
            assert phone.core()["content"] == laptop.core()["content"] == "Synthetic phone correction"
            stale = root / "stale-phone.json"
            phone.cli("export", "--out", str(stale))

            laptop.stop()
            phone.edit("")
            deletion = root / "offline-clear.json"
            phone.cli("export", "--out", str(deletion))
            laptop.start()
            assert json.loads(laptop.cli("identity"))["replica_id"] == laptop_id
            laptop.cli("import", "--file", str(deletion))
            laptop.cli("import", "--file", str(stale))
            assert laptop.core()["content"] == ""
            laptop.stop()
            laptop.start()
            laptop.cli("import", "--file", str(stale))
            assert laptop.core()["content"] == ""
            return {"ok": True, "scope": "core-memory", "separate_processes": True,
                    "real_authenticated_http": True, "owner_cli": True,
                    "idempotent_import": True, "offline_conflict_resolution": True,
                    "peer_offline_edit": True, "restart_identity": True,
                    "deletion_survives_restart_and_stale_replay": True,
                    "production_data_touched": False, "android_deployment_tested": False}
        finally:
            phone.stop()
            laptop.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = qualify()
    rendered = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
