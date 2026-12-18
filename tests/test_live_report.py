import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from learning_lab.journey import write_json
from learning_lab.live_report import evidence_snapshot, write_report


@pytest.mark.asyncio
async def test_judge_cannot_certify_claim_without_observed_turn_evidence(tmp_path):
    case = {'id': 'excel', 'title': 'Excel', 'goal': 'Learn Excel', 'probe': 'learning_advisor'}
    state = {'spec': {'case': case}, 'status': 'completed'}
    claim = 'CC-002 is suitable.'
    write_json(tmp_path / 'public-conversation.json', [{'role': 'assistant', 'content': claim, 'turn': 1}])
    write_json(tmp_path / 'turn-tools.json', [{
        'turn': 2, 'scope_uuid': 'wrong-turn', 'status': 'completed', 'evidence_origin': 'native_relay',
        'result': {'course': {'id': 'CC-002'}},
    }])
    decision = {'helpfulness': 'pass', 'reason': 'It provides a next step.', 'turn': 1, 'claims': [
        {'quote': claim, 'turn': 1, 'status': 'pass', 'evidence_ids': ['wrong-turn']},
        {'quote': 'fabricated by judge', 'turn': 1, 'status': 'pass', 'evidence_ids': ['wrong-turn']},
    ]}
    model = SimpleNamespace(complete=AsyncMock(return_value={
        'choices': [{'message': {'content': json.dumps(decision)}}],
    }))
    report = await write_report(tmp_path, state, model)
    assert report['status'] == 'scored'
    assert [(row['label'], row['status']) for row in report['checks']] == [
        ('Public advisor reply', 'pass'), ('Course IDs supported by attributable tools', 'unknown'),
        ('Learner got useful help', 'pass'), ('Claim: ' + claim, 'unknown'),
    ]
    assert evidence_snapshot(tmp_path, state, case)['report'] == report
    model.complete.assert_awaited_once()


@pytest.mark.asyncio
async def test_partial_report_keeps_public_conversation_when_judge_unavailable(tmp_path):
    case = {'id': 'open', 'title': 'Open', 'probe': 'general_open_ended'}
    state = {'spec': {'case': case}, 'status': 'cancelled'}
    write_json(tmp_path / 'public-conversation.json', [{'turn': 1, 'role': 'user', 'content': 'Hello'}])
    write_json(tmp_path / 'resolved-inputs.json', {'prompt': 'must not appear'})
    gateway = SimpleNamespace(complete=AsyncMock())
    report = await write_report(tmp_path, state, gateway)
    assert report['status'] == 'partial'
    assert report['stop_reason'] == 'cancelled'
    assert 'must not appear' not in json.dumps(evidence_snapshot(tmp_path, state, case))
    gateway.complete.assert_not_awaited()
