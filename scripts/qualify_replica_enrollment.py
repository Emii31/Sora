"""Qualify invitation/profile CLIs through real TLS using disposable backends."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from qualify_memory_sync import Backend, ROOT
from qualify_replica_transport import certificates


def command(script, arguments, expected=0):
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *map(str, arguments)],
                            cwd=ROOT, capture_output=True, text=True, timeout=60)
    if result.returncode != expected:
        raise RuntimeError("Disposable enrollment command had an unexpected exit result")
    return result


def qualify():
    with tempfile.TemporaryDirectory(prefix="sora-enrollment-tls-") as temporary:
        root = Path(temporary)
        ca, key, cert, wrong_cert, other_ca = certificates(root)
        owner = Backend(root / "owner", seed_datasets=True, private_tls=(cert, key))
        phone = Backend(root / "phone")
        wrong_host = Backend(root / "wrong-host", private_tls=(wrong_cert, key))
        try:
            owner.start()
            phone.start()
            wrong_host.start()
            b = json.loads(phone.cli("identity"))["replica_id"]
            invitation = root / "invitation.json"
            owner_args = ["--config", owner.config, "--port", owner.port]
            issued = command("manage_private_pairing.py", [*owner_args, "issue-replica", b,
                "--datasets", "core", "notes", "archive", "journals", "--out", invitation])
            invite = json.loads(invitation.read_text())
            assert invitation.stat().st_mode & 0o777 == 0o600
            assert invite["code"] not in issued.stdout
            fingerprint = command("manage_private_pairing.py", ["ca-fingerprint", "--ca-file", ca]).stdout.strip()
            output = root / "peer.json"
            phone.edit("Synthetic enrolled phone preference")
            phone.request("POST", "/api/notes", {"title": "Phone note", "content": "Synthetic phone note"})

            def enroll(certificate, expected_hash, port, expected=0, target=output):
                return command("enroll_paired_memory.py", ["--config", phone.config, "--port", phone.port, "enroll",
                    "--invite", invitation, "--origin", f"https://127.0.0.1:{port}", "--ca-file", certificate,
                    "--ca-sha256", expected_hash, "--out", target], expected)

            enroll(other_ca, fingerprint, owner.tls_port, expected=1)
            assert not output.exists()
            assert owner.request("GET", "/api/pairing/devices")["devices"] == []
            assert "/api/pairing/replica-redeem" not in (owner.directory / "server.log").read_text(errors="replace")
            enroll(ca, fingerprint, wrong_host.tls_port, expected=1)
            assert not output.exists()
            assert owner.request("GET", "/api/pairing/devices")["devices"] == []
            assert "/api/pairing/replica-redeem" not in (wrong_host.directory / "server.log").read_text(errors="replace")
            assert json.loads(phone.cli("identity"))["peers"] == []
            result = enroll(ca, fingerprint, owner.tls_port)
            assert json.loads(result.stdout)["ok"]
            profile = json.loads(output.read_text())
            assert profile["token"] not in result.stdout and invite["code"] not in result.stdout
            assert profile["local_replica_id"] == b and profile["remote_replica_id"] == invite["owner_replica_id"]
            assert output.stat().st_mode & 0o777 == 0o600
            assert Path(profile["ca_file"]).stat().st_mode & 0o777 == 0o600
            assert len(owner.request("GET", "/api/pairing/devices")["devices"]) == 1
            assert owner.core()["content"] == ""
            assert len(phone.request("GET", "/api/notes")["notes"]) == 1
            before = output.read_bytes()
            enroll(ca, fingerprint, owner.tls_port, expected=1)
            enroll(ca, fingerprint, owner.tls_port, expected=1, target=root / "replay.json")
            assert output.read_bytes() == before and not (root / "replay.json").exists()
            # The stored profile has its own pinned CA copy, independent of the input path.
            ca.rename(root / "original-ca-moved.pem")
            resumed = command("enroll_paired_memory.py", ["--config", phone.config, "--port", phone.port,
                                                        "resume", "--profile", output])
            assert json.loads(resumed.stdout)["ok"] and output.read_bytes() == before
            synced = command("sync_paired_memory.py", ["--config", phone.config, "--port", phone.port, "--peer", output])
            assert set(json.loads(synced.stdout)["datasets"]) == {"core", "notes", "archive", "journals"}
            assert owner.core()["content"] == "Synthetic enrolled phone preference"
            assert len(phone.request("GET", "/api/notes")["notes"]) == 7
            assert len(owner.request("GET", "/api/pairing/devices")["devices"]) == 1
            # Real TLS redemption, followed by a simulated loss before status verification.
            second_invite = root / "second-invite.json"
            command("manage_private_pairing.py", [*owner_args, "issue-replica", b,
                "--datasets", "notes", "--out", second_invite])
            pending_profile = root / "pending-peer.json"
            interrupted_code = "\n".join([
                "import sys",
                "from replica_transport import Peer",
                "def offline(self): raise OSError('simulated verification interruption')",
                "Peer.status = offline",
                "from scripts.enroll_paired_memory import main",
                "raise SystemExit(main(sys.argv[1:]))",
            ])
            interrupted = subprocess.run([sys.executable, "-c", interrupted_code,
                "--config", str(phone.config), "--port", str(phone.port), "enroll", "--invite", str(second_invite),
                "--origin", f"https://127.0.0.1:{owner.tls_port}", "--ca-file", profile["ca_file"],
                "--ca-sha256", fingerprint, "--out", str(pending_profile)],
                cwd=ROOT, capture_output=True, text=True, timeout=30)
            assert interrupted.returncode == 1 and Path(str(pending_profile) + ".pending").exists()
            saved = pending_profile.read_bytes()
            assert len(owner.request("GET", "/api/pairing/devices")["devices"]) == 2
            recovered = command("enroll_paired_memory.py", ["--config", phone.config, "--port", phone.port,
                                                           "resume", "--profile", pending_profile])
            assert json.loads(recovered.stdout) == {"ok": True, "datasets": ["notes"]}
            assert pending_profile.read_bytes() == saved and not Path(str(pending_profile) + ".pending").exists()
            assert len(owner.request("GET", "/api/pairing/devices")["devices"]) == 2
            return {"ok": True, "real_tls_loopback": True, "separate_disposable_processes": True,
                    "invitation_and_enrollment_cli": True, "independent_ca_fingerprint": True,
                    "wrong_fingerprint_rejected_before_redemption": True, "wrong_hostname_rejected": True,
                    "no_manual_credential_editing": True, "private_profile_and_managed_ca": True,
                    "invitation_single_use": True, "existing_profile_preserved": True,
                    "ready_profile_resume": True, "enrollment_does_not_sync_memory": True,
                    "pending_enrollment_resumed_in_fresh_process": True, "resume_avoids_second_redemption": True,
                    "subsequent_four_dataset_sync": True, "production_data_touched": False,
                    "physical_phone_or_lan_tested": False}
        finally:
            phone.stop()
            owner.stop()
            wrong_host.stop()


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
