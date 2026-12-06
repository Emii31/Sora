"""Owner-only status and admission API for explicit self-improvement requests."""
from flask import Blueprint, jsonify, request
import self_improvement
import skill_agent
from skill_proposals_api import _read_body

self_improvement_bp = Blueprint("self_improvement", __name__, url_prefix="/api/self-improvement")


@self_improvement_bp.before_request
def guard():
    skill_agent.owner_directory()


@self_improvement_bp.get("")
def current():
    return jsonify(self_improvement.status(skill_agent.owner_directory()))


@self_improvement_bp.post("")
def start():
    body = _read_body(8192)
    if not isinstance(body, dict) or set(body) != {"request", "activate"} or type(body["activate"]) is not bool:
        return jsonify({"error": "Supply request and explicit activate fields."}), 400
    try:
        return jsonify(self_improvement.submit(body["request"], activate=body["activate"]))
    except self_improvement.code_engine.CodingError as error:
        return jsonify({"error": str(error)}), error.status
