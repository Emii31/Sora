"""Exchange private memory bundles through a local Sora backend."""
import argparse
from contextlib import closing
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.manage_private_pairing import owner_token

MAX_REPLY = 8 * 1024 * 1024
MAX_BUNDLE = 128 * 1024
MAX_PACKAGE = 32 * 1024 * 1024


def local_request(port, token, method, route, payload=None):
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    with closing(HTTPConnection("127.0.0.1", port, timeout=15)) as connection:
        connection.request(method, "/api/memory-sync/" + route, body=data,
                           headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        with connection.getresponse() as response:
            raw = response.read(MAX_REPLY + 1)
            if len(raw) > MAX_REPLY:
                raise ValueError("The local backend response is too large")
            if response.status not in {200, 204}:
                # Never repeat a remote response that may contain private data.
                raise ValueError(f"Memory sync failed (HTTP {response.status}); check local authentication, peer approval or conflict state")
            return None if response.status == 204 else json.loads(raw)


def read_bundle(path, limit=MAX_BUNDLE):
    with path.open("rb") as file:
        raw = file.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("The sync bundle is too large")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("The sync bundle must contain a JSON object")
    return value


def collect_pages(port, token, dataset, review=False):
    prefix = f"datasets/{dataset}/"
    after, version, pages, conflicts = "", None, [], []
    while True:
        if review:
            result = local_request(port, token, "GET", prefix + "conflicts?after=" + after)
            conflicts.extend(result["conflicts"])
        else:
            result = local_request(port, token, "POST", prefix + "export", {"after": after, "snapshot": version})
            version = result["snapshot"]
            pages.append(result["bundle"])
        package = ({"conflicts": conflicts} if review else
                   {"format": "sora-memory-pages-1", "dataset": dataset, "bundles": pages})
        if len(json.dumps(package, ensure_ascii=False, indent=2).encode("utf-8")) + 1 > MAX_PACKAGE:
            raise ValueError("The private export exceeds the supported package size")
        cursor = result["next_cursor"]
        if cursor is None:
            return package
        if not isinstance(cursor, str) or cursor <= after:
            raise ValueError("The backend returned an invalid export cursor")
        after = cursor


def write_private(path, payload):
    """Publish a complete owner-only file without overwriting an existing one."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".sora-sync-", delete=False) as file:
            temporary = file.name
            json.dump(payload, file, ensure_ascii=False, indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        os.link(temporary, path)
    finally:
        if temporary is not None:
            os.unlink(temporary)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True,
                        help="Local account launcher config; credentials stay out of command arguments")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--dataset", choices=("core", "notes", "archive", "journals"), default="core")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("identity")
    for name in ("trust", "untrust"):
        commands.add_parser(name).add_argument("replica_id")
    commands.add_parser("export").add_argument("--out", type=Path, required=True)
    commands.add_parser("import").add_argument("--file", type=Path, required=True)
    commands.add_parser("conflicts").add_argument("--out", type=Path, required=True,
                                                help="Private review file containing both memory versions")
    resolve = commands.add_parser("resolve")
    resolve.add_argument("--id", required=True)
    resolve.add_argument("--expected-version", required=True)
    resolve.add_argument("--choice", choices=("local", "incoming"), required=True)
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("The local backend port must be between 1 and 65535")
    try:
        token = owner_token(args.config.expanduser())
        if args.command == "identity":
            result = local_request(args.port, token, "GET", "identity")
            print(json.dumps(result))
        elif args.command in {"trust", "untrust"}:
            from memory_replica import replica_id
            peer = replica_id(args.replica_id)
            if args.command == "trust":
                local_request(args.port, token, "POST", "peers", {"replica_id": peer})
            else:
                local_request(args.port, token, "DELETE", "peers/" + peer)
            print("Peer approval updated.")
        elif args.command in {"export", "conflicts"}:
            if args.dataset != "core":
                result = collect_pages(args.port, token, args.dataset, review=args.command == "conflicts")
            elif args.command == "export":
                result = local_request(args.port, token, "POST", "export", {})
            else:
                result = local_request(args.port, token, "GET", "conflicts")
            write_private(args.out.expanduser(), result)
            print("Private memory file saved. It contains personal memory; transfer it only between your devices.")
        elif args.command == "import":
            if args.dataset == "core":
                result = local_request(args.port, token, "POST", "import", read_bundle(args.file.expanduser()))
            else:
                package = read_bundle(args.file.expanduser(), MAX_PACKAGE)
                if (set(package) != {"format", "dataset", "bundles"}
                        or package["format"] != "sora-memory-pages-1" or package["dataset"] != args.dataset
                        or not isinstance(package["bundles"], list) or not package["bundles"]
                        or any(not isinstance(page, dict) for page in package["bundles"])):
                    raise ValueError("Invalid paged memory package")
                result = {"conflicts": 0}
                for page in package["bundles"]:
                    result = local_request(args.port, token, "POST", f"datasets/{args.dataset}/import", page)
            print(f"Import completed. Unresolved conflicts: {result['conflicts']}.")
        else:
            route = "resolve" if args.dataset == "core" else f"datasets/{args.dataset}/resolve"
            local_request(args.port, token, "POST", route, {
                "id": args.id, "expected_version": args.expected_version, "choice": args.choice})
            print("Conflict resolved. Export again to share this decision.")
    except FileExistsError:
        parser.exit(1, "The output file already exists. Choose a new filename to preserve it.\n")
    except (OSError, HTTPException, UnicodeError):
        parser.exit(1, "Unable to complete the local memory exchange. Check the local backend and file permissions.\n")
    except (ValueError, KeyError, TypeError, RecursionError):
        parser.exit(1, "Memory exchange was rejected. Check the input, peer approval, authentication and current conflict version.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
