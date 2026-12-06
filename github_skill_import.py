"""Read-only import of a declarative skill manifest from GitHub.

The importer never clones repositories, executes downloaded content, installs
packages, or approves a skill. It converts one small JSON manifest into the
existing pending proposal store for explicit owner review.
"""
import json
import base64
from hashlib import sha256
import os
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

import skill_agent
import skill_proposals

_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_REF = re.compile(r"^[A-Za-z0-9._/-]{1,120}$")
_PATH = re.compile(r"^(?:[A-Za-z0-9._-]+/)*[A-Za-z0-9._-]+\.json$")
_MAX_BYTES = 32 * 1024
_TIMEOUT = 8.0


class GitHubImportError(ValueError):
    pass


def _validate_locator(repository, ref, path):
    if not isinstance(repository, str) or not _REPOSITORY.fullmatch(repository):
        raise GitHubImportError("Use a GitHub repository in owner/name form.")
    if not isinstance(ref, str) or not _REF.fullmatch(ref) or ".." in ref:
        raise GitHubImportError("Use a concrete GitHub branch or tag name.")
    if not isinstance(path, str) or not _PATH.fullmatch(path) or ".." in path:
        raise GitHubImportError("Use a JSON skill manifest path without traversal.")
    return repository, ref, path


def manifest_url(repository, ref, path):
    repository, ref, path = _validate_locator(repository, ref, path)
    return f"https://raw.githubusercontent.com/{repository}/{ref}/{path}"


def _read_manifest_bytes(url):
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "Sora-skill-import/1"})
    try:
        with urlopen(request, timeout=_TIMEOUT) as response:
            content = response.read(_MAX_BYTES + 1)
    except (HTTPError, URLError, TimeoutError, OSError):
        raise GitHubImportError("GitHub skill manifest could not be fetched.") from None
    if len(content) > _MAX_BYTES:
        raise GitHubImportError("GitHub skill manifest is too large.")
    return content


def _read_manifest(url):
    content = _read_manifest_bytes(url)
    try:
        return json.loads(content.decode("utf-8")), content
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise GitHubImportError("GitHub skill manifest must be valid UTF-8 JSON.") from None


def _verify_signature(content, public_key, signature):
    if public_key is None and signature is None:
        return False
    if not isinstance(public_key, str) or not isinstance(signature, str):
        raise GitHubImportError("Provide both public_key and signature for a signed manifest.")
    try:
        key_bytes = base64.b64decode(public_key, validate=True)
        signature_bytes = base64.b64decode(signature, validate=True)
    except (ValueError, base64.binascii.Error):
        raise GitHubImportError("Signed manifest keys must be base64 encoded.") from None
    if len(key_bytes) != 32 or len(signature_bytes) != 64:
        raise GitHubImportError("Use an Ed25519 public key and signature.")
    trusted = {value.strip() for value in os.environ.get("SORA_TRUSTED_GITHUB_ED25519_KEYS", "").split(",") if value.strip()}
    if public_key not in trusted:
        raise GitHubImportError("The signing key is not trusted on this device.")
    try:
        Ed25519PublicKey.from_public_bytes(key_bytes).verify(signature_bytes, content)
    except InvalidSignature:
        raise GitHubImportError("GitHub manifest signature verification failed.") from None
    return True


def import_manifest(repository, ref, path, expected_sha256, public_key=None, signature=None):
    """Fetch one declarative manifest and save it as a pending proposal."""
    url = manifest_url(repository, ref, path)
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha256):
        raise GitHubImportError("Supply the expected 64-character lowercase SHA-256 digest.")
    body, content = _read_manifest(url)
    actual_sha256 = sha256(content).hexdigest()
    if actual_sha256 != expected_sha256.lower():
        raise GitHubImportError("GitHub manifest digest mismatch; nothing was imported.")
    signed = _verify_signature(content, public_key, signature)
    if not isinstance(body, dict) or set(body) != {"schema_version", "skill_id", "name", "description", "capability", "settings"}:
        raise GitHubImportError("Manifest must contain exactly the supported proposal fields.")
    try:
        proposal, created = skill_proposals.submit_proposal(skill_agent.owner_directory(), body)
    except (ValueError, TypeError) as error:
        raise GitHubImportError(f"Manifest rejected: {error}") from None
    result = {
        "imported": True,
        "created": created,
        "proposal": proposal,
        "source": {"repository": repository, "ref": ref, "path": path, "url": url},
        "source_sha256": actual_sha256,
        "source_signed": signed,
        "approval_changed": False,
        "execution_performed": False,
        "reply": "Imported a pending skill proposal. Review its exact digest before approving; nothing was executed.",
    }
    skill_proposals.record_source(skill_agent.owner_directory(), proposal, {
        **result["source"], "source_sha256": actual_sha256, "source_signed": signed,
    })
    return result
