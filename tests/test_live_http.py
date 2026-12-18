"""The private hosted browser surface cannot reopen a session or cross owners."""
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock
import uuid

import pytest

from learning_lab import datasets
from learning_lab.hosted.http import local_browser_identity
from learning_lab.hosted.live_http import action
from learning_lab.journey import write_json


@pytest.mark.asyncio
async def test_run_proof_and_verified_owner_are_both_required(monkeypatch, tmp_path):
    monkeypatch.setenv('LAB_ENABLE_BROWSER_SIMULATION', '1')
    monkeypatch.setattr(datasets, 'lock_personas', lambda *args: {
        'records': [{'original_profile_sha256': '0' * 64}],
    })
    rows = {}

    async def submit(owner, key, inputs, maximum, prepare):
        job_id = uuid.uuid4()
        row = {
            'id': job_id, 'owner_id': owner, 'request_key': key, 'spec': prepare(),
            'scenario_id': 'live', 'status': 'queued', 'max_model_calls': maximum,
        }
        rows[str(job_id)] = row
        return row

    async def get(owner, job_id):
        row = rows.get(job_id)
        return row if row and row['owner_id'] == owner else None

    store = SimpleNamespace(submit_live=submit, get=get,
                            worker_snapshot=AsyncMock(return_value={'browser_live': True, 'browser_ready': True}))
    service = SimpleNamespace(folder=lambda run_id: tmp_path / run_id, get=lambda _: {'stage': 'run'})

    async def context(request):
        return SimpleNamespace(owner=request.headers['Authorization']), store

    async def call(verb, owner='a', token='x' * 40, **body):
        request = SimpleNamespace(headers={'Authorization': owner, 'X-Lab-Service-Token': token},
                                  match_info={'action': verb}, json=AsyncMock(return_value=body),
                                  app={'token': 'x' * 40, 'guide': service})
        result = await action(request, token_key='token', guide_key='guide', context=context)
        return result.status, json.loads(result.body)

    assert (await call('capabilities', token='wrong'))[0] == 401
    assert (await call('capabilities')) == (200, {'enabled': True, 'reason': None})
    inputs = {'mode': 'free-flow', 'query': 'Find an Excel class', 'source': 'ngc', 'source_id': 'original',
              'original_sha256': '0' * 64, 'max_turns': 10, 'request_key': str(uuid.uuid4())}
    status, run = await call('start', **inputs)
    assert status == 202 and run['case']['probe'] == 'general_open_ended'
    credentials = {key: run[key] for key in ('run_id', 'session_key')}
    folder = tmp_path / run['run_id']
    write_json(folder / 'public-conversation.json', [{'turn': 1, 'role': 'user', 'content': 'Can I learn Excel?'}])
    write_json(folder / 'resolved-inputs.json', {'private_persona': 'sentinel'})
    assert (await call('status', **(credentials | {'session_key': '1' * 64})))[0] == 404
    assert (await call('status', owner='b', **credentials))[0] == 404
    assert (await call('cancel', owner='b', **credentials))[0] == 404
    status, saved = await call('status', **credentials)
    assert status == 200 and saved['conversation'][0]['content'] == 'Can I learn Excel?'
    assert 'sentinel' not in json.dumps(saved)
    artifact = next(item for item in saved['artifacts'] if item['path'] == 'public-conversation.json')
    assert (await call('artifact', owner='b', artifact_id=artifact['id'], **credentials))[0] == 404
    assert (await call('artifact', artifact_id=artifact['id'], **credentials))[1]['content'][0]['turn'] == 1


def test_local_identity_requires_explicit_mode_and_a_loopback_peer_and_listener(monkeypatch):
    from aiohttp.web import HTTPUnauthorized

    addresses = {'peername': ('127.0.0.1', 40000), 'sockname': ('127.0.0.1', 5195)}
    request = SimpleNamespace(transport=SimpleNamespace(get_extra_info=addresses.get),
                              headers={'X-Forwarded-For': '127.0.0.1'})
    monkeypatch.setenv('LAB_DEPLOYMENT_MODE', 'hosted')
    with pytest.raises(HTTPUnauthorized):
        local_browser_identity(request)
    monkeypatch.setenv('LAB_DEPLOYMENT_MODE', 'local-simulation')
    assert len(local_browser_identity(request).owner) == 64
    addresses['peername'] = ('192.0.2.20', 40000)
    with pytest.raises(HTTPUnauthorized):
        local_browser_identity(request)
    addresses.update(peername=('127.0.0.1', 40000), sockname=('192.0.2.10', 5195))
    with pytest.raises(HTTPUnauthorized):
        local_browser_identity(request)
