"""Synchronize approved memory datasets with a paired device over private TLS."""
import argparse
from functools import partial
from http.client import HTTPException
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.manage_private_pairing import owner_token
from scripts.memory_sync import local_request
from replica_transport import Peer, SCOPES, read_profile, synchronize


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True, help="This device's existing local account config")
    parser.add_argument("--peer", type=Path, required=True, help="Owner-only pairing/TLS profile")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--datasets", nargs="+", choices=list(SCOPES), help="Default: all granted datasets")
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("Use a valid local backend port")
    try:
        local = partial(local_request, args.port, owner_token(args.config.expanduser()))
        peer = Peer(read_profile(args.peer.expanduser()))
        result = synchronize(local, peer, args.datasets)
        print(json.dumps(result))
    except (OSError, HTTPException, ValueError, KeyError, TypeError, RecursionError):
        parser.exit(1, "Synchronization stopped. Check the local account, TLS profile, replica grant and peer availability; retry safely when ready.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
