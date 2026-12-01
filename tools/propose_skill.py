"""Request review of a bounded task capability, never approval or code installation."""
from tools.base import BaseTool


class ProposeSkillTool(BaseTool):
    name = "propose_skill"
    description = ("When the local owner asks for a reusable supported task, submit a declarative skill for owner review. "
                   "Supported: text.checklist returns a formatted list; notes.checklist saves a list as a note after approval. "
                   "Settings allow heading and, for notes.checklist, a required title. New/changed versions stay pending. "
                   "Never claim a proposal ran, was approved, installed code or added an unsupported capability. "
                   "For unsupported tasks explain the missing capability; do not invent code or schema fields.")
    tags = {"write"}
    input_schema = {"type": "object", "additionalProperties": False,
        "required": ["skill_id", "name", "description", "capability", "settings"],
        "properties": {
            "skill_id": {"type": "string", "pattern": "^[a-z][a-z0-9-]{0,47}$"},
            "name": {"type": "string", "maxLength": 80},
            "description": {"type": "string", "maxLength": 500},
            "capability": {"type": "string", "enum": ["text.checklist", "notes.checklist"]},
            "settings": {"type": "object", "additionalProperties": False, "properties": {
                "title": {"type": "string", "maxLength": 120}, "heading": {"type": "string", "maxLength": 80}}}}}

    def execute(self, args):
        import skill_agent
        return skill_agent.tool_result(skill_agent.propose, args)
