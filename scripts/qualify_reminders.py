"""Qualify reminder persistence and delivery through disposable HTTP processes."""
import argparse
import json
from pathlib import Path
import tempfile

import qualify_memory_sync as harness


def qualify():
    original = harness.SERVER_CODE
    # Only this disposable child process gets a controlled clock. The application
    # has no environment switch or public API for changing production time.
    harness.SERVER_CODE = original.replace("import app, auth, curator", """import app, auth, curator
import reminders
from datetime import datetime
clock_file = Path(sys.argv[1]).parent / 'clock.txt'
reminders.utc_now = lambda: datetime.fromisoformat(clock_file.read_text().strip())""", 1)
    try:
        with tempfile.TemporaryDirectory(prefix="sora-reminder-qualification-") as temporary:
            backend = harness.Backend(Path(temporary) / "independent-phone-backend")
            clock = backend.directory / "clock.txt"
            clock.write_text("2026-11-30T12:00:00+00:00")
            try:
                backend.start()
                def chat(text):
                    return backend.request("POST", "/api/chat", {"text": text})
                chat("/reminder timezone Asia/Dhaka")
                row = chat("Remind me tomorrow at 9 AM to drink water")["reminder"]
                assert row["due_at"] == "2026-12-01T03:00:00+00:00"
                assert backend.request("POST", "/api/reminders/deliveries/claim", {}) == {"deliveries": []}
                url = "/api/reminders/" + row["id"]
                backend.stop()
                clock.write_text("2026-12-01T03:01:00+00:00")
                backend.start()
                assert backend.request("GET", url)["delivery_id"] == row["delivery_id"]
                [first] = backend.request("POST", "/api/reminders/deliveries/claim", {})["deliveries"]
                assert backend.request("POST", "/api/reminders/deliveries/claim", {})["deliveries"] == []
                backend.stop()
                clock.write_text("2026-12-01T03:02:01+00:00")
                backend.start()
                [second] = backend.request("POST", "/api/reminders/deliveries/claim", {})["deliveries"]
                assert first["delivery_id"] == second["delivery_id"] == row["delivery_id"]
                assert first["lease_token"] != second["lease_token"]
                try:
                    backend.request("POST", url + "/ack", {key: first[key] for key in ("delivery_id", "lease_token")})
                except RuntimeError as error:
                    assert "HTTP 409" in str(error)
                else:
                    raise AssertionError("Stale lease was accepted")
                acknowledgement = {key: second[key] for key in ("delivery_id", "lease_token")}
                assert backend.request("POST", url + "/ack", acknowledgement)["state"] == "delivered"
                assert backend.request("POST", url + "/ack", acknowledgement)["state"] == "delivered"
                backend.stop()
                clock.write_text("2026-12-02T12:00:00+00:00")
                backend.start()
                assert backend.request("POST", "/api/reminders/deliveries/claim", {})["deliveries"] == []
                assert backend.request("GET", url)["state"] == "delivered"
                assert backend.request("GET", "/api/chat/history") == []
                return {"ok": True, "real_http_separate_processes": True, "controlled_fixture_clock": True,
                        "explicit_timezone_and_relative_date": True, "pending_survives_restart": True,
                        "expired_lease_recovers_after_process_restart": True, "stable_delivery_id": True,
                        "stale_ack_rejected": True, "ack_is_idempotent": True, "delivered_does_not_repeat": True,
                        "production_data_touched": False, "phone_notifications_tested": False}
            finally:
                backend.stop()
    finally:
        harness.SERVER_CODE = original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.dumps(qualify(), indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report)
    print(report, end="")


if __name__ == "__main__":
    main()
