"""Review and manage local Sora skills through the laptop owner API."""

import argparse
from contextlib import closing
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path
import re
import sys

from checklist_skill import MAX_INPUT_CHARACTERS
from desktop_paths import launcher_config_path
from scripts.manage_private_pairing import owner_token

API_PATH = "/api/skill-proposals"
MAX_RESPONSE_BYTES = 1024 * 1024


def _skill_id(value):
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", value):
        raise argparse.ArgumentTypeError("Use a skill ID from the list command.")
    return value


def _digest(value):
    if not re.fullmatch(r"[0-9a-f]{64}", value):
        raise argparse.ArgumentTypeError("Copy the full digest from the review command.")
    return value


def _parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="Existing local launcher config.json")
    parser.add_argument("--port", type=int, default=5000, help="Port of the local Sora backend")
    subcommands = parser.add_subparsers(dest="command", required=True)
    propose = subcommands.add_parser("propose", help="Submit a checklist skill proposal")
    propose.add_argument("skill_id", type=_skill_id)
    propose.add_argument("--name", required=True)
    propose.add_argument("--description", required=True)
    propose.add_argument("--heading", default="")
    propose.add_argument("--save-note-title", help="Propose a skill that saves the checklist as a personal note")
    listing = subcommands.add_parser("list", help="List a page of proposals and decisions")
    listing.add_argument("--offset", type=int, default=0)
    for name, help_text in (
        ("review", "Inspect one proposal version and digest"),
        ("preview", "Preview the exact proposal using sample text"),
        ("approve", "Approve the exact reviewed version"),
        ("run", "Format text read from standard input"),
        ("status", "Read the current skill control revision"),
        ("disable", "Disable all runs for one skill"),
        ("restore", "Select one previously approved version"),
    ):
        command = subcommands.add_parser(name, help=help_text)
        command.add_argument("skill_id", type=_skill_id)
        if name == "run":
            command.add_argument("--request-id", help="Stable invocation UUID required for a note-saving skill")
        if name in {"review", "preview", "approve", "run", "restore"}:
            command.add_argument("version", type=int)
        if name in {"approve", "run", "restore"}:
            command.add_argument("digest", type=_digest)
        if name in {"disable", "restore"}:
            command.add_argument("--revision", type=int, required=True, help="Revision shown by status")
        if name in {"approve", "disable", "restore"}:
            command.add_argument("--confirm", action="store_true", required=True)
    return parser


def _request(port, token, method, path, body=None):
    headers = {"Authorization": "Bearer " + token}
    if body is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(body).encode("utf-8")
    with closing(HTTPConnection("127.0.0.1", port, timeout=5)) as connection:
        connection.request(method, API_PATH + path, body=body, headers=headers)
        with connection.getresponse() as response:
            if response.status not in (200, 201):
                hints = {
                    400: "Check the command arguments and input.",
                    401: "Check that the server uses the same laptop account.",
                    403: "Use the local Sora owner backend.",
                    404: "Check the skill ID and version.",
                    409: "Review the proposal or check the skill status before retrying.",
                    413: "The request is too large.",
                }
                hint = hints.get(response.status, "Check the local Sora backend.")
                raise ValueError(f"Skill request failed (HTTP {response.status}). {hint}")
            raw = response.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                raise ValueError("The skill response is too large.")
            return json.loads(raw)


def _command_request(args):
    command = args.command
    if command == "propose":
        return "POST", "", {
            "schema_version": 1, "skill_id": args.skill_id, "name": args.name,
            "description": args.description, "capability": "notes.checklist" if args.save_note_title is not None else "text.checklist",
            "settings": {"heading": args.heading, **({"title": args.save_note_title} if args.save_note_title is not None else {})},
        }
    if command == "list":
        return "GET", f"?offset={args.offset}", None
    path = f"/{args.skill_id}"
    if command == "status":
        return "GET", path + "/control", None
    if command in {"disable", "restore"}:
        body = {"mode": "disabled", "revision": args.revision, "confirm": args.confirm}
        if command == "restore":
            body.update(mode="selected", version=args.version, digest=args.digest)
        return "PUT", path + "/control", body
    path += f"/{args.version}"
    if command == "review":
        return "GET", path, None
    if command == "preview":
        return "GET", path + "/preview", None
    if command == "approve":
        return "POST", path + "/approve", {"digest": args.digest, "confirm": args.confirm}
    text = sys.stdin.read(MAX_INPUT_CHARACTERS + 1)
    if len(text) > MAX_INPUT_CHARACTERS:
        raise ValueError(f"Enter at most {MAX_INPUT_CHARACTERS} characters of checklist text.")
    return "POST", path + "/run", {"digest": args.digest, "text": text,
                                  **({"request_id": args.request_id} if args.request_id else {})}


def main(argv=None):
    parser = _parser()
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("The backend port must be between 1 and 65535.")
    if hasattr(args, "version") and not 1 <= args.version < 2**63:
        parser.error("Use a positive version number from the list command.")
    if hasattr(args, "revision") and not 0 <= args.revision < 2**63:
        parser.error("Use the control revision shown by status.")
    if hasattr(args, "offset") and not 0 <= args.offset <= 999999999:
        parser.error("Use the next offset shown by list.")
    override = os.environ.get("MIRU_CLIENT_CONFIG_PATH", "").strip()
    path = args.config or (Path(override) if override else launcher_config_path())
    try:
        try:
            token = owner_token(path.expanduser())
        except (OSError, UnicodeError, json.JSONDecodeError):
            raise ValueError("Unable to read the local launcher config. Check --config.") from None
        method, route, body = _command_request(args)
        result = _request(args.port, token, method, route, body)
        if args.command == "run" and "note_id" not in result:
            sys.stdout.write(result["markdown"])
        else:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, HTTPException):
        parser.exit(1, "Unable to reach the local Sora backend. Check that it is running and verify --port.\n")
    except (KeyError, TypeError, UnicodeError, json.JSONDecodeError):
        parser.exit(1, "The local backend returned an invalid skill response.\n")
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
