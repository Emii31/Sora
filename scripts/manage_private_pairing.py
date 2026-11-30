"""Manage the paired phones of the existing local Sora laptop account."""

import argparse
from contextlib import closing
from datetime import datetime, timezone
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from desktop_paths import launcher_config_path


def owner_token(config_path):
    with config_path.open(encoding="utf-8") as file:
        config = json.load(file)
    if not isinstance(config, dict) or not (config.get("mode") == "local" or config.get("local_only") is True):
        raise ValueError("Select the launcher config for the local Sora account.")
    token = config.get("auth_token")
    if not isinstance(token, str) or not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        raise ValueError("The launcher config has no valid local account credential.")
    return token


def owner_request(port, token, method, route, expected_status, payload=None):
    with closing(HTTPConnection("127.0.0.1", port, timeout=5)) as connection:
        kwargs = {"headers": {"Authorization": "Bearer " + token}}
        if payload is not None:
            kwargs["body"] = json.dumps(payload).encode("utf-8")
            kwargs["headers"]["Content-Type"] = "application/json"
        connection.request(method, "/api/pairing/" + route, **kwargs)
        with connection.getresponse() as response:
            if response.status != expected_status:
                hints = {
                    401: "Check that the server uses the same local Sora account.",
                    403: "Check that this port belongs to the laptop owner listener.",
                    404: "Check that private pairing is enabled or that this phone is still listed.",
                }
                hint = hints.get(response.status, "Check the laptop listener.")
                raise ValueError(f"Pairing request failed (HTTP {response.status}). {hint}")
            if response.status == 204:
                return None
            payload = response.read(1024 * 1024 + 1)
            if len(payload) > 1024 * 1024:
                raise ValueError("The pairing response is too large.")
            return json.loads(payload)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="Existing local launcher config.json")
    parser.add_argument("--port", type=int, default=5000, help="Laptop owner listener port")
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("issue", help="Display a one-time pairing code")
    subcommands.add_parser("list", help="List paired phones and their IDs")
    revoke = subcommands.add_parser("revoke", help="Revoke one paired phone by ID")
    revoke.add_argument("device_id")
    bind = subcommands.add_parser("bind-replica", help="Allow memory sync from one phone replica")
    bind.add_argument("device_id")
    bind.add_argument("replica_id")
    bind.add_argument("--datasets", nargs="+", choices=("core", "notes", "archive", "journals"),
                      required=True)
    unbind = subcommands.add_parser("unbind-replica", help="Remove replica transport permission")
    unbind.add_argument("device_id")
    issue_replica = subcommands.add_parser("issue-replica", help="Save a one-use invitation bound to a replica")
    issue_replica.add_argument("replica_id")
    issue_replica.add_argument("--datasets", nargs="+", choices=("core", "notes", "archive", "journals"), required=True)
    issue_replica.add_argument("--out", type=Path, required=True)
    fingerprint = subcommands.add_parser("ca-fingerprint", help="Display the public SHA-256 fingerprint of one CA")
    fingerprint.add_argument("--ca-file", type=Path, required=True)
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("The owner port must be between 1 and 65535.")
    if args.command in {"revoke", "bind-replica", "unbind-replica"} and not re.fullmatch(r"[a-f0-9]{32}", args.device_id):
        parser.error("Use the phone ID shown by the list command.")
    if args.command == "ca-fingerprint":
        from replica_enrollment import certificate_data
        try:
            print(certificate_data(args.ca_file.expanduser())[1])
        except (OSError, ValueError, UnicodeError):
            parser.exit(1, "Unable to read a single valid CA certificate.\n")
        return 0
    override = os.environ.get("MIRU_CLIENT_CONFIG_PATH", "").strip()
    config_path = args.config or (Path(override) if override else launcher_config_path())
    try:
        try:
            token = owner_token(config_path.expanduser())
        except (OSError, UnicodeError, json.JSONDecodeError):
            raise ValueError("Unable to read the local launcher config. Check --config.") from None
        if args.command == "issue":
            grant = owner_request(args.port, token, "POST", "code", 201)
            code = grant["code"]
            if not isinstance(code, str) or not re.fullmatch(r"[A-Za-z0-9_-]{32}", code):
                raise ValueError("The laptop returned an invalid pairing code.")
            expires = datetime.fromtimestamp(grant["expires_at"], timezone.utc)
            print(f"Pairing code: {code}\nExpires: {expires:%Y-%m-%d %H:%M:%S UTC}")
        elif args.command == "list":
            result = owner_request(args.port, token, "GET", "devices", 200)
            if not result["devices"]:
                print("No paired phones.")
            for phone in result["devices"]:
                print(f"{phone['id']}  {phone['name']}")
        elif args.command == "issue-replica":
            from memory_replica import replica_id
            from replica_enrollment import atomic_private, output_lock, validate_invitation
            peer = replica_id(args.replica_id)
            output = args.out.expanduser().absolute()
            with output_lock(output):
                if os.path.lexists(output):
                    raise ValueError("The invitation output already exists; choose a new filename.")
                grant = owner_request(args.port, token, "POST", "replica-code", 201,
                                      {"replica_id": peer, "datasets": args.datasets})
                validate_invitation(grant)
                if grant["replica_id"] != peer or set(grant["datasets"]) != set(args.datasets):
                    raise ValueError("Invitation does not match the selected replica permissions.")
                atomic_private(output, (json.dumps(grant, indent=2) + "\n").encode("utf-8"))
            print("Private one-use replica invitation saved. It expires in five minutes.")
        elif args.command == "bind-replica":
            from memory_replica import replica_id
            peer = replica_id(args.replica_id)
            owner_request(args.port, token, "PUT", "devices/" + args.device_id + "/replica", 200,
                          {"replica_id": peer, "datasets": args.datasets})
            print("Phone replica bound for the selected memory datasets.")
        elif args.command == "unbind-replica":
            owner_request(args.port, token, "DELETE", "devices/" + args.device_id + "/replica", 204)
            print("Phone replica transport permission removed.")
        else:
            owner_request(args.port, token, "DELETE", "devices/" + args.device_id, 204)
            print("Phone access revoked.")
    except (OSError, HTTPException):
        parser.exit(1, "Unable to reach the laptop owner listener. Check that it is running and verify --port.\n")
    except (KeyError, TypeError, OverflowError, UnicodeError, json.JSONDecodeError):
        parser.exit(1, "The laptop owner listener returned an invalid pairing response.\n")
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
