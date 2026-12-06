"""Owner-only API for read-only GitHub skill manifest imports."""
from flask import Blueprint, jsonify, request

import github_skill_import
import skill_agent
from skill_proposals_api import _read_body

github_skill_import_bp = Blueprint("github_skill_import", __name__, url_prefix="/api/self-improvement/github")


@github_skill_import_bp.before_request
def guard():
    skill_agent.owner_directory()


@github_skill_import_bp.post("")
def import_pending():
    body = _read_body(4096)
    if not isinstance(body, dict) or set(body) not in ({"repository", "ref", "path", "sha256"}, {"repository", "ref", "path", "sha256", "public_key", "signature"}):
        return jsonify({"error": "Supply repository, ref, path, and pinned sha256; signed imports may add public_key and signature."}), 400
    try:
        return jsonify(github_skill_import.import_manifest(body["repository"], body["ref"], body["path"], body["sha256"], body.get("public_key"), body.get("signature"))), 202
    except github_skill_import.GitHubImportError as error:
        return jsonify({"error": str(error)}), 400
