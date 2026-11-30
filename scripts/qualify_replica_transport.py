"""Qualify paired memory transport with disposable backends and real loopback TLS."""
import argparse
from contextlib import closing
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import ssl
import subprocess
import sys
import tempfile

from qualify_memory_sync import Backend, ROOT
sys.path.insert(0, str(ROOT))
from replica_transport import Peer


def run_openssl(*args):
    subprocess.run(["openssl", *map(str, args)], check=True, capture_output=True, timeout=20)


def certificates(root):
    ca, key = root / "ca.pem", root / "ca.key"
    run_openssl("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=Sora disposable CA",
                "-keyout", key, "-out", ca, "-addext", "basicConstraints=critical,CA:TRUE",
                "-addext", "keyUsage=critical,keyCertSign,cRLSign")
    server_key, csr = root / "server.key", root / "server.csr"
    run_openssl("req", "-newkey", "rsa:2048", "-nodes", "-subj", "/CN=Sora disposable server", "-keyout", server_key, "-out", csr)
    results = []
    for name, address in (("server", "127.0.0.1"), ("wrong-host", "192.168.1.2")):
        extensions = root / (name + ".ext")
        extensions.write_text(f"subjectAltName=IP:{address}\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n")
        certificate = root / (name + ".pem")
        run_openssl("x509", "-req", "-in", csr, "-CA", ca, "-CAkey", key, "-CAcreateserial", "-days", "1", "-out", certificate, "-extfile", extensions)
        results.append(certificate)
    other_ca = root / "untrusted.pem"
    other_key = root / "untrusted.key"
    run_openssl("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=Other disposable CA",
                "-keyout", other_key, "-out", other_ca, "-addext", "basicConstraints=critical,CA:TRUE")
    for path in (key, server_key, other_key):
        path.chmod(0o600)
    return ca, server_key, results[0], results[1], other_ca


def tls_json(port, ca, route, payload):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(cafile=str(ca))
    with closing(HTTPSConnection("127.0.0.1", port, context=context, timeout=10)) as connection:
        connection.request("POST", route, json.dumps(payload), headers={"Content-Type": "application/json"})
        with connection.getresponse() as response:
            if response.status != 201:
                raise RuntimeError("Disposable TLS pairing failed")
            return json.loads(response.read())


def qualify():
    with tempfile.TemporaryDirectory(prefix="sora-transport-tls-") as temporary:
        root = Path(temporary)
        ca, key, certificate, wrong_host, untrusted = certificates(root)
        remote = Backend(root / "laptop", seed_datasets=True, private_tls=(certificate, key))
        phone = Backend(root / "phone")
        try:
            remote.start()
            phone.start()
            a = json.loads(remote.cli("identity"))["replica_id"]
            b = json.loads(phone.cli("identity"))["replica_id"]
            phone.cli("trust", a)
            code = remote.request("POST", "/api/pairing/code")["code"]
            pairing = tls_json(remote.tls_port, ca, "/api/pairing/redeem", {"code": code, "name": "Qualification phone"})
            managed = subprocess.run([sys.executable, str(ROOT / "scripts" / "manage_private_pairing.py"),
                "--config", str(remote.config), "--port", str(remote.port), "bind-replica", pairing["device_id"], b,
                "--datasets", "core", "notes", "archive", "journals"], cwd=ROOT,
                capture_output=True, text=True, timeout=15)
            if managed.returncode:
                raise RuntimeError("Disposable owner binding CLI failed")
            grant = remote.request("PUT", "/api/pairing/devices/" + pairing["device_id"] + "/replica", {
                "replica_id": b, "datasets": ["core", "notes", "archive", "journals"]})
            assert grant["owner_replica_id"] == a
            profile = {"version": 1, "origin": f"https://127.0.0.1:{remote.tls_port}", "token": pairing["token"],
                       "local_replica_id": b, "remote_replica_id": a, "ca_file": str(ca)}
            profile_path = root / "peer.json"

            def save_profile():
                fd = os.open(profile_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
                with os.fdopen(fd, "w") as stream:
                    json.dump(profile, stream)

            def sync(expected=0, attempts=1):
                result = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_paired_memory.py"),
                    "--config", str(phone.config), "--port", str(phone.port), "--peer", str(profile_path),
                    "--attempts", str(attempts), "--retry-delay", "0"],
                    cwd=ROOT, capture_output=True, text=True, timeout=90)
                if result.returncode != expected:
                    raise RuntimeError("Disposable paired-sync command had an unexpected exit result")
                return json.loads(result.stdout) if expected == 0 else None

            save_profile()
            phone.edit("Synthetic phone-local preference")
            phone.request("POST", "/api/notes", {"title": "Phone note", "content": "Synthetic phone-only note"})
            result = sync()
            assert all(value == {"local_conflicts": 0, "remote_conflicts": 0} for value in result["datasets"].values())
            assert remote.core()["content"] == phone.core()["content"] == "Synthetic phone-local preference"
            for backend in (phone, remote):
                assert len(backend.request("GET", "/api/notes")["notes"]) == 7
                assert backend.request("GET", "/api/memory/slot/project/qualify")["main_md"] == "Synthetic archival project"
                assert "A synthetic day with tea." in json.dumps(backend.request("GET", "/api/journal/2026-11-29"))
            assert sync() == result

            bad_profile = dict(profile, ca_file=str(untrusted))
            try:
                Peer(bad_profile).status()
                raise AssertionError("Untrusted CA was accepted")
            except ssl.SSLCertVerificationError:
                pass
            remote.stop()
            remote.private_tls = (wrong_host, key)
            remote.start()
            profile["origin"] = f"https://127.0.0.1:{remote.tls_port}"
            try:
                Peer(profile).status()
                raise AssertionError("Wrong certificate hostname was accepted")
            except ssl.SSLCertVerificationError:
                pass

            remote.stop()
            phone.request("POST", "/api/notes", {"title": "Offline note", "content": "Written while the laptop was stopped"})
            save_profile()
            sync(expected=1, attempts=3)
            status_path = Path(str(profile_path) + ".sync-status.json")
            offline_status = json.loads(status_path.read_text())
            assert offline_status["state"] == "unavailable" and offline_status["attempt"] == 3
            assert status_path.stat().st_mode & 0o777 == 0o600
            assert len(phone.request("GET", "/api/notes")["notes"]) == 8
            remote.private_tls = (certificate, key)
            remote.start()
            profile["origin"] = f"https://127.0.0.1:{remote.tls_port}"
            save_profile()
            assert json.loads(remote.cli("identity"))["replica_id"] == a
            sync()
            assert json.loads(status_path.read_text())["state"] == "succeeded"
            assert len(remote.request("GET", "/api/notes")["notes"]) == 8

            remote.edit("Synthetic laptop correction")
            phone.edit("Synthetic phone correction")
            assert sync()["datasets"]["core"] == {"local_conflicts": 1, "remote_conflicts": 1}
            assert json.loads(status_path.read_text())["state"] == "needs_review"
            review = root / "review.json"
            phone.cli("conflicts", "--out", str(review))
            [conflict] = json.loads(review.read_text())["conflicts"]
            phone.cli("resolve", "--id", conflict["id"], "--expected-version", conflict["expected_version"], "--choice", "local")
            sync()
            assert remote.core()["content"] == phone.core()["content"] == "Synthetic phone correction"
            remote.request("DELETE", "/api/pairing/devices/" + pairing["device_id"])
            sync(expected=1, attempts=5)
            revoked_status = json.loads(status_path.read_text())
            assert revoked_status["state"] == "stopped" and revoked_status["attempt"] == 1
            assert len(phone.request("GET", "/api/notes")["notes"]) == 8
            return {"ok": True, "real_tls_loopback": True, "separate_processes": True,
                    "datasets": ["core", "notes", "archive", "journals"], "bidirectional_sync": True,
                    "untrusted_ca_rejected": True, "wrong_hostname_rejected": True,
                    "duplicate_sync_safe": True, "phone_replica_works_while_peer_offline": True,
                    "restart_and_retry": True, "explicit_conflict_resolution": True,
                    "offline_retries_bounded": True, "private_status_and_conflict_summary": True,
                    "revocation_not_retried": True,
                    "revocation_stops_transfer": True, "production_data_touched": False,
                    "physical_phone_or_lan_tested": False}
        finally:
            phone.stop()
            remote.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = qualify()
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
