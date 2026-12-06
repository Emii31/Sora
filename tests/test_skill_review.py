import skill_proposals


def test_review_page_is_read_only_and_exposes_safe_actions(tmp_path):
    proposal, _ = skill_proposals.submit_proposal(tmp_path, {
        "schema_version": 1, "skill_id": "packing", "name": "Packing",
        "description": "Packing checklist", "capability": "text.checklist",
        "settings": {"heading": "Pack"},
    })
    page = skill_proposals.review_page(tmp_path, 0)
    item = page["proposals"][0]
    assert item["digest"] == proposal["digest"]
    assert item["review"]["actions"] == ["inspect", "approve"]
    assert item["review"]["requires_digest"] is True
    assert item["review"]["execution_performed"] is False
    assert skill_proposals.read_skill_control(tmp_path, "packing")["mode"] == "approved_versions"
