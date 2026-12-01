"""Discover owner-local declarative skill proposals without executing them."""
from tools.base import BaseTool


class InspectSkillsTool(BaseTool):
    name = "inspect_skills"
    description = ("Inspect existing declarative skill proposals and owner controls, or list supported capabilities. "
                   "This does not execute or approve anything. Check before proposing a duplicate skill. "
                   "Use an exact skill_id/version to inspect one version, or offset to list.")
    tags = {"read"}
    input_schema = {"type": "object", "additionalProperties": False, "properties": {
        "skill_id": {"type": "string"}, "version": {"type": "integer"}, "offset": {"type": "integer"}}}

    def execute(self, args):
        import skill_agent
        return skill_agent.tool_result(skill_agent.inspect, args)
