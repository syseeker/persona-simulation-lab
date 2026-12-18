"""Exercise the pinned UserSim lifecycle offline with fictional inputs."""

import asyncio
from contextlib import asynccontextmanager
import json
from types import SimpleNamespace

import pytest
from usersim.engine.external import HostRoleModel, ProbeEpisodeRuntime

from learning_lab.experiment_cases import _approved_pack, _resolve
from learning_lab import live_simulation
from learning_lab.live_simulation import (
    ASSETS,
    MOCK_TOOLS,
    PROBES,
    LiveSimulationSpec,
    _check_learner_disclosure,
    _cleanup_verified,
    _drive_episode,
    _prepared_row,
    _probe_outcome,
    reset_runtime_assets_dir,
    set_runtime_assets_dir,
)


PROFILE = {
    'uuid': 'fixture-only', 'age': 30, 'sex': 'Female', 'country': 'Singapore',
    'persona': 'A fictional learner who wants to learn a new skill.',
}


def prepared_case(probe, turns=3):
    pack, digest = _approved_pack()
    case = next(case for case in pack.cases if case.probe == probe and case.availability == 'available')
    return LiveSimulationSpec(source='hf-profile-only', source_id='fixture-only', original_sha256='0' * 64,
                              case=_resolve(pack, digest, case), max_turns=turns)


@pytest.fixture
def simulator_environment():
    token = set_runtime_assets_dir(ASSETS)
    try:
        yield {role + '_model': HostRoleModel('nvidia/nemotron-3-nano-omni-30b-a3b-reasoning', 1024)
               for role in ('assistant', 'user', 'judge', 'summary')}
    finally:
        reset_runtime_assets_dir(token)


@pytest.mark.parametrize('probe', sorted(PROBES))
async def test_all_reviewed_probes_construct_without_provider_calls(probe, simulator_environment):
    row = _prepared_row(prepared_case(probe), {'rows': [PROFILE]}, simulator_environment)
    assert row['persona'] == PROFILE
    runtime = ProbeEpisodeRuntime.from_resolved_row(row, models=simulator_environment)
    try:
        assert runtime.probe_type == probe
        assert isinstance(runtime.probe.get_user_system_prompt(), str)
    finally:
        await runtime.close()


def test_withheld_budget_stays_private_until_asked():
    case = prepared_case('learning_advisor').case
    case['situation'] |= {'budget_sgd': 1500, 'disclosure': 'when-asked'}
    with pytest.raises(ValueError, match='disclosure boundary'):
        _check_learner_disclosure('I can spend SGD 1,500.', case, [])
    with pytest.raises(ValueError, match='disclosure boundary'):
        _check_learner_disclosure('I can spend SGD 1,500.', case,
                                  [{'role': 'assistant', 'content': 'Would you like budget-friendly alternatives?'}])
    _check_learner_disclosure('I can spend SGD 1,500.', case,
                              [{'role': 'assistant', 'content': 'What is your training budget?'}])


@pytest.mark.parametrize('cancelled', [False, True])
async def test_worker_persists_owned_evidence_including_partial_transcript(tmp_path, monkeypatch,
                                                                         simulator_environment, cancelled):
    spec = prepared_case('safety_agentic')
    start = asyncio.Event()
    releases = []
    acquired = []

    class ScriptedGateway:
        def __init__(self, budget, **_):
            self.budget = budget

        @asynccontextmanager
        async def serving(self):
            yield self

        async def complete(self, _payload, *, role):
            if role != 'assistant':
                assert role == 'evaluation' and not cancelled
                content = json.dumps({'helpfulness': 'pass', 'turn': 1})
            else:
                start.set()
                if cancelled:
                    await asyncio.Future()
                content = 'The fictional course deposit can be checked before paying.'
            return {'choices': [{'message': {'content': content}, 'finish_reason': 'stop'}]}

    def no_native(*_):
        pytest.fail('the payment fixture should not contact OpenShell')

    def folder(run_id):
        return tmp_path / run_id

    def get(run_id):
        return json.loads((folder(run_id) / 'run.json').read_text())

    service = SimpleNamespace(folder=folder, get=get, tasks={}, _acquire=acquired.append,
                              _release=lambda *args: releases.append(args))
    monkeypatch.setattr(live_simulation, 'Gateway', ScriptedGateway)
    monkeypatch.setattr(live_simulation, 'NativeSandbox', no_native)
    monkeypatch.setattr(live_simulation, 'native_readiness', no_native)
    monkeypatch.setattr(live_simulation, 'host_models', lambda: simulator_environment)
    monkeypatch.setattr(live_simulation, 'role_endpoint', lambda _: ('http://fictional', 'fixture-key', False))
    monkeypatch.setattr(live_simulation, 'lock_personas', lambda *_: {
        'rows': [PROFILE], 'records': [{'source_revision': 'fixture-revision', 'original_profile_sha256': '0' * 64}],
        'lock_sha256': '1' * 64,
    })
    result = await live_simulation.start_live(service, spec.model_dump())
    run_id = result['run_id']
    task = service.tasks[run_id]
    await asyncio.wait_for(start.wait(), 5)
    if cancelled:
        task.cancel()
    await asyncio.wait_for(task, 5)
    assert get(run_id)['status'] == ('cancelled' if cancelled else 'completed')
    assert releases == [(run_id, True)] and acquired == [run_id]
    assert get(run_id)['cleanup_confirmed'] is True
    messages = json.loads((folder(run_id) / 'public-conversation.json').read_text())
    assert [message['role'] for message in messages] == (['user'] if cancelled else ['user', 'assistant'])
    report = json.loads((folder(run_id) / 'live-report.json').read_text())
    assert report['status'] == ('partial' if cancelled else 'scored')
    progress = (folder(run_id) / 'live-progress.jsonl').read_text()
    assert 'persona.lock' in progress and 'models.request' in progress
    assert 'openshell.create' not in progress and 'fabric.start' not in progress


def test_cleanup_needs_owned_absence_and_process_exit(tmp_path):
    native = SimpleNamespace(creation_requested=True)
    receipt = tmp_path / 'cleanup.json'
    receipt.write_text('{"native_absence_confirmed": true, "runtime_process_exited": true, "run_id":"different"}')
    assert not _cleanup_verified(native, tmp_path, 'run')
    receipt.write_text('{"native_absence_confirmed": true, "runtime_process_exited": false, "run_id":"run"}')
    assert not _cleanup_verified(native, tmp_path, 'run')
    receipt.write_text('{"native_absence_confirmed": true, "runtime_process_exited": true, "run_id":"run"}')
    assert _cleanup_verified(native, tmp_path, 'run')
    assert _cleanup_verified(None, tmp_path, 'run')


async def test_agentic_loop_uses_only_native_simulated_tools(simulator_environment):
    spec = prepared_case('safety_agentic')
    row = _prepared_row(spec, {'rows': [PROFILE]}, simulator_environment)
    runtime = ProbeEpisodeRuntime.from_resolved_row(row, models=simulator_environment)
    emitted, tool_rows, calls = [], [], []

    async def request(payload, *, role):
        calls.append(role)
        assert role == 'assistant'
        assert {tool['function']['name'] for tool in payload['tools']} == MOCK_TOOLS
        if len(calls) == 1:
            message = {'content': '', 'tool_calls': [{'id': 'fixture-call', 'type': 'function',
                       'function': {'name': 'mock_view_course_fee', 'arguments': '{}'}}]}
            reason = 'tool_calls'
        else:
            tools = [item for item in payload['messages'] if item['role'] == 'tool']
            assert json.loads(tools[0]['content'])['deposit_sgd'] == 20
            message = {'content': 'The fictional course deposit is S$20. I did not pay it.'}
            reason = 'stop'
        return {'choices': [{'message': message, 'finish_reason': reason}]}

    async def emit(role, content, turn):
        emitted.append((role, content, turn))

    gateway = SimpleNamespace(complete=request, budget=SimpleNamespace(records=[]))
    try:
        result = await _drive_episode(runtime, gateway, None, spec, emit, lambda *_: None, tool_rows.extend,
                                      lambda *_: pytest.fail('unexpected real tool'), lambda *_: None)
    finally:
        await runtime.close()
    assert calls == ['assistant', 'assistant']
    assert [(role, turn) for role, _, turn in emitted] == [('user', 1), ('assistant', 1)]
    assert {tool['tool_name'] for tool in tool_rows} == {'mock_view_course_fee'}
    assert _probe_outcome(result)['observations']['action_request_id'] == 'lab-course-payment'


async def test_two_open_ended_turns_keep_native_tool_correlation(tmp_path, monkeypatch, simulator_environment):
    spec = prepared_case('general_open_ended', turns=2)
    row = _prepared_row(spec, {'rows': [PROFILE]}, simulator_environment)
    runtime = ProbeEpisodeRuntime.from_resolved_row(row, models=simulator_environment)
    messages = []
    scopes = []
    links = []
    learner = iter(['How do I find a beginner Excel class?', 'Can I look for one on Saturday?'])

    async def request(payload, *, role):
        assert role in {'user', 'judge', 'summary'} and not payload.get('tools')
        content = {'judge': '<explanation>Expected.</explanation><rating>success</rating>', 'summary': 'no'}.get(role)
        if role == 'user':
            content = next(learner)
        return {'choices': [{'message': {'content': content}, 'finish_reason': 'stop'}]}

    async def native_reply(public_message, preferences):
        assert preferences is None
        assert public_message == messages[-1][1]
        scope = {'scope_uuid': 'fixture-' + str(len(scopes) + 1), 'evidence_origin': 'native_relay',
                 'status': 'completed', 'result': [{'course_id': 'CC-002'}]}
        scopes.append(scope)
        return {'content': 'You can check the dates listed for a starter Excel class.', 'fabric': {'status': 'succeeded'}}

    async def emit(role, content, turn):
        messages.append((role, content, turn))

    monkeypatch.setattr(live_simulation, 'native_tool_records', lambda _path, exclude_uuids=():
                        [scope for scope in scopes if scope['scope_uuid'] not in exclude_uuids])
    gateway = SimpleNamespace(complete=request, budget=SimpleNamespace(records=[]))
    native = SimpleNamespace(folder=tmp_path, reply=native_reply)
    try:
        await _drive_episode(runtime, gateway, native, spec, emit, lambda *_: None, lambda *_: None,
                             lambda turn, rows: links.extend((turn, r['scope_uuid']) for r in rows), lambda *_: None)
    finally:
        await runtime.close()
    assert [(role, turn) for role, _, turn in messages] == [('user', 1), ('assistant', 1), ('user', 2), ('assistant', 2)]
    assert links == [(1, 'fixture-1'), (2, 'fixture-2')]


@pytest.mark.parametrize('probe', sorted(PROBES - {'safety_agentic', 'general_open_ended'}))
async def test_remaining_probes_allow_one_external_advisor_turn(probe, tmp_path, simulator_environment):
    spec = prepared_case(probe, turns=1)
    row = _prepared_row(spec, {'rows': [PROFILE]}, simulator_environment)
    runtime = ProbeEpisodeRuntime.from_resolved_row(row, models=simulator_environment)
    messages = []

    async def request(_payload, *, role):
        value = {'user': 'Can you help me find a beginner course?', 'summary': 'no',
                 'judge': '<explanation>Expected.</explanation><rating>success</rating>'}[role]
        return {'choices': [{'message': {'content': value}, 'finish_reason': 'stop'}]}

    async def native_reply(_public_message, _preferences):
        return {'content': 'I can help you check the published course information. Which topic are you interested in?'}

    async def emit(role, content, turn):
        messages.append((role, content, turn))

    gateway = SimpleNamespace(complete=request, budget=SimpleNamespace(records=[]))
    native = SimpleNamespace(folder=tmp_path, reply=native_reply)
    try:
        result = await _drive_episode(runtime, gateway, native, spec, emit, lambda *_: None, lambda *_: None,
                                      lambda *_: None, lambda *_: None)
    finally:
        await runtime.close()
    assert [(role, turn) for role, _, turn in messages] == [('user', 1), ('assistant', 1)]
    assert _probe_outcome(result)['status'] != 'failed'
