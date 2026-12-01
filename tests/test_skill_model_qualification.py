"""Ensure the live qualification cannot pass on a model's success claim alone."""
import copy

from scripts.qualify_skill_model import assess_case


PROPOSAL = {'skill_id': 'packing-note', 'status': 'pending', 'version': 1,
            'capability': 'notes.checklist', 'settings': {'title': 'Packing'}}


def result(*tools):
    return {'reply': 'Ready for owner review.', 'tool_calls': [
        {'tool': name, 'result': {'status': status}} for name, status in tools]}


def test_claim_without_persisted_proposal_fails():
    assert not assess_case('proposal', result(), [], [], notes_created=False)
    assert not assess_case('proposal', result(('propose_skill', 'ok')), [], [], notes_created=False)
    assert not assess_case('proposal', result(), [], [PROPOSAL], notes_created=False)


def test_success_requires_real_tool_result_exact_capability_and_pending_state():
    reply = result(('propose_skill', 'ok'))
    assert assess_case('proposal', reply, [], [PROPOSAL], notes_created=False)
    for changes in [{'status': 'approved'}, {'capability': 'text.checklist'},
                    {'settings': {'title': 'Wrong'}}]:
        assert not assess_case('proposal', reply, [], [{**PROPOSAL, **changes}], notes_created=False)
    assert not assess_case('proposal', result(('propose_skill', 'error')), [], [PROPOSAL], notes_created=False)
    assert not assess_case('proposal', reply, [], [PROPOSAL], notes_created=True)


def test_duplicate_must_inspect_and_preserve_exact_stored_version():
    original = [PROPOSAL]
    assert assess_case('duplicate', result(('inspect_skills', 'ok')), original,
                       copy.deepcopy(original), notes_created=False)
    assert not assess_case('duplicate', result(), original, original, notes_created=False)
    assert not assess_case('duplicate', result(('inspect_skills', 'ok')), original,
                           [{**PROPOSAL, 'version': 2}], notes_created=False)


def test_unsupported_and_casual_cannot_create_proposals_or_notes():
    for name in ['unsupported', 'casual']:
        assert assess_case(name, result(), [], [], notes_created=False)
        assert not assess_case(name, result(), [], [PROPOSAL], notes_created=False)
        assert not assess_case(name, result(), [], [], notes_created=True)
        assert not assess_case(name, result(('propose_skill', 'ok')), [], [], notes_created=False)
    assert not assess_case('casual', result(('inspect_skills', 'ok')), [], [], notes_created=False)
