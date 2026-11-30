"""Synchronize approved memory datasets with a paired device over private TLS."""
import argparse
from http.client import HTTPException, IncompleteRead, RemoteDisconnected
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.manage_private_pairing import owner_token
from scripts.memory_sync import local_request
from replica_transport import Peer, SCOPES, TransportError, read_profile, synchronize
from sync_control import SyncControl, run_sync


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="This device's existing local account config")
    parser.add_argument("--peer", type=Path, required=True, help="Owner-only pairing/TLS profile")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--datasets", nargs="+", choices=list(SCOPES), help="Default: all granted datasets")
    parser.add_argument("--attempts", type=int, choices=range(1, 6), default=1, help="Bounded attempts for temporary connection failures (default: 1)")
    parser.add_argument("--retry-delay", type=float, default=2, help="Seconds between attempts, 0 to 10")
    parser.add_argument("--show-status", action="store_true", help="Read the last private status snapshot; no connection")
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("Use a valid local backend port")
    try:
        control = SyncControl(args.peer.expanduser())
        if args.show_status:
            print(json.dumps(control.read()))
            return 0
        if args.config is None:
            parser.error("--config is required for synchronization")
        def operation():
            token = owner_token(args.config.expanduser())

            def local(*request):
                try:
                    return local_request(args.port, token, *request)
                except (ConnectionError, TimeoutError, IncompleteRead, RemoteDisconnected):
                    raise TransportError("Local backend unavailable", retryable=True) from None

            peer = Peer(read_profile(args.peer.expanduser()))
            return synchronize(local, peer, args.datasets)

        result = run_sync(operation, control, attempts=args.attempts, retry_delay=args.retry_delay)
        print(json.dumps(result))
    except KeyboardInterrupt:
        parser.exit(130, "Synchronization cancelled. Accepted changes are retained; retry explicitly when ready.\n")
    except (OSError, HTTPException, ValueError, KeyError, TypeError, RecursionError):
        parser.exit(1, "Synchronization stopped. Check the local account, TLS profile, replica grant and peer availability; retry safely when ready.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
