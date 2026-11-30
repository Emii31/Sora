"""Create or resume a private paired-memory profile without editing credentials."""
import argparse
from functools import partial
from http.client import HTTPException
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from replica_enrollment import enroll, resume
from scripts.manage_private_pairing import owner_token
from scripts.memory_sync import local_request


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="Existing local account config")
    parser.add_argument("--port", type=int, default=5000)
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("enroll")
    start.add_argument("--invite", type=Path, required=True)
    start.add_argument("--origin", required=True)
    start.add_argument("--ca-file", type=Path, required=True)
    start.add_argument("--ca-sha256", required=True, help="Public fingerprint independently verified with the owner")
    start.add_argument("--out", type=Path, required=True)
    start.add_argument("--name", default="Sora phone")
    retry = commands.add_parser("resume")
    retry.add_argument("--profile", type=Path, required=True)
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("Use a valid local backend port")
    try:
        local = partial(local_request, args.port, owner_token(args.config.expanduser()))
        if args.command == "enroll":
            result = enroll(local, args.invite.expanduser(), args.origin, args.ca_file.expanduser(),
                            args.ca_sha256, args.out.expanduser(), args.name)
        else:
            result = resume(local, args.profile.expanduser())
        print(json.dumps(result))
    except (OSError, HTTPException, ValueError, KeyError, TypeError, RecursionError):
        parser.exit(1, "Enrollment did not complete. Verify the invitation, CA fingerprint and local account. If a pending profile was saved, use resume; otherwise request a new invitation. Existing credentials were not overwritten.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
