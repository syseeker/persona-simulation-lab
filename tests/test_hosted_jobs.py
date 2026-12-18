"""Real PostgreSQL integration; LAB_TEST_POSTGRES_DSN points to disposable test DB."""
import asyncio
import json
import os
import uuid

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from cryptography.hazmat.primitives.asymmetric import rsa
import jwt
import pytest

from learning_lab.hosted.identity import owner_id
from learning_lab.hosted.jobs import JobStore
from learning_lab.hosted.http import create_app
from learning_lab.hosted.worker import ExecutionWorker
from learning_lab.journey import JourneyService


DSN = os.getenv('LAB_TEST_POSTGRES_DSN')
pytestmark = pytest.mark.skipif(not DSN, reason='Disposable PostgreSQL test database was not supplied')
SPEC = {'scenario_id': 'photography', 'source': 'ngc', 'source_id': 'test-persona', 'original_sha256': '0' * 64}


@pytest.mark.asyncio
async def test_browser_queue_keeps_draw_and_persists_evidence_without_legacy_history():
    from learning_lab.hosted.jobs import LiveJobPending

    store = JobStore(DSN)
    await store.migrate()
    async with await store.connect() as conn:
        await conn.execute('TRUNCATE lab_jobs')
    inputs = {'mode': 'random-case', 'source': 'ngc', 'max_turns': 3}
    draws = []

    def draw():
        draws.append(True)
        return {'scenario_id': 'live', 'case': {'id': 'random'}}

    owner_a, owner_b = 'a' * 64, 'b' * 64
    first = await store.submit_live(owner_a, 'click-a', inputs, 12, draw)
    replay = await store.submit_live(owner_a, 'click-a', inputs, 12, draw)
    assert replay['id'] == first['id'] and len(draws) == 1
    with pytest.raises(LiveJobPending):
        await store.submit_live(owner_a, 'second-click', inputs, 12, draw)
    second = await store.submit_live(owner_b, 'click-b', inputs, 12, draw)
    worker = str(uuid.uuid4())
    assert (await store.claim(worker))['id'] == first['id']
    assert await store.claim(worker) is None
    assert await store.get(owner_b, str(first['id'])) is None
    evidence = {'conversation': [{'role': 'user', 'content': 'Find an Excel class'}]}
    await store.finish(worker, str(first['id']), 'completed', cleanup_confirmed=True, live_evidence=evidence)
    assert (await store.get(owner_a, str(first['id'])))['live_evidence'] == evidence
    assert await store.list(owner_a) == []
    assert (await store.claim(worker))['id'] == second['id']


@pytest.mark.asyncio
async def test_queue_is_serial_idempotent_and_expired_work_never_replays():
    store = JobStore(DSN)
    await store.migrate()
    async with await store.connect() as conn:
        await conn.execute('TRUNCATE lab_jobs')
    first = await store.submit('a' * 64, 'first', SPEC, 12)
    assert (await store.submit('a' * 64, 'first', SPEC, 12))['id'] == first['id']
    await JobStore(DSN).migrate()
    assert (await JobStore(DSN).get('a' * 64, first['id']))['status'] == 'queued'
    second = await store.submit('a' * 64, 'second', SPEC, 12)
    worker_a, worker_b = str(uuid.uuid4()), str(uuid.uuid4())
    claims = await asyncio.gather(store.claim(worker_a), store.claim(worker_b))
    assert sum(row is not None for row in claims) == 1
    active = next(row for row in claims if row is not None)
    assert str(active['id']) == first['id']
    assert await store.claim(worker_b) is None
    assert (await store.cancel('a' * 64, second['id']))['status'] == 'cancelled'
    assert await store.claim(worker_b) is None
    async with await store.connect() as conn:
        await conn.execute("UPDATE lab_jobs SET lease_until=now()-interval '1 second' WHERE id=%s", (first['id'],))
    assert await store.claim(worker_b) is None
    held = await store.get('a' * 64, first['id'])
    assert held['status'] == 'recovery_required'
    assert await store.get('b' * 64, first['id']) is None
    assert (await store.request_recovery('a' * 64, first['id']))['status'] == 'recovery_pending'
    recovery = await store.claim(worker_b)
    assert recovery['status'] == 'recovering' and str(recovery['id']) == first['id']
    assert await store.claim(worker_a) is None
    await store.finish(worker_b, first['id'], 'interrupted', cleanup_confirmed=True)
    assert await store.claim(worker_a) is None


@pytest.mark.asyncio
async def test_worker_does_not_execute_when_native_prerequisites_fail(monkeypatch, tmp_path):
    store = JobStore(DSN)
    await store.migrate()
    async with await store.connect() as conn:
        await conn.execute('TRUNCATE lab_jobs, lab_worker_state')
    job = await store.submit('a' * 64, 'unready', SPEC, 2)
    monkeypatch.setenv('LAB_DEPLOYMENT_MODE', 'hosted')
    service = JourneyService(root=tmp_path / 'journeys')

    async def unready():
        return {'ready': False, 'native': {'gateway': False, 'image': False},
                'roles': {}, 'datasets': []}

    monkeypatch.setattr(service, 'readiness', unready)
    await ExecutionWorker(store, service).run(once=True)
    row = await store.get('a' * 64, job['id'])
    assert row['status'] == 'failed' and row['cleanup_confirmed']
    assert not service.folder(job['id']).exists()


@pytest.mark.asyncio
async def test_interrupted_preinvocation_guard_recovers_without_replaying(monkeypatch, tmp_path):
    store = JobStore(DSN)
    await store.migrate()
    async with await store.connect() as conn:
        await conn.execute('TRUNCATE lab_jobs, lab_worker_state')
    job = await store.submit('a' * 64, 'guard-only', SPEC, 2)
    owner = str(uuid.uuid4())
    assert await store.claim(owner)
    async with await store.connect() as conn:
        await conn.execute("UPDATE lab_jobs SET lease_until=now()-interval '1 second' WHERE id=%s", (job['id'],))
    assert await store.recover_expired() == 1
    assert await store.request_recovery('a' * 64, job['id'])
    monkeypatch.setenv('LAB_DEPLOYMENT_MODE', 'hosted')
    service = JourneyService(root=tmp_path / 'journeys')
    service.root.mkdir(parents=True)
    service.active.write_text(json.dumps({'run_id': job['id'], 'owner_pid': -1}))

    async def unready():
        return {'ready': False, 'native': {'gateway': False, 'image': False},
                'roles': {}, 'datasets': []}

    monkeypatch.setattr(service, 'readiness', unready)
    await ExecutionWorker(store, service).run(once=True)
    result = await store.get('a' * 64, job['id'])
    assert result['status'] == 'interrupted' and result['cleanup_confirmed']
    assert not service.active.exists() and not service.folder(job['id']).exists()


@pytest.mark.asyncio
async def test_oidc_private_routes_isolate_two_verified_identities(monkeypatch, tmp_path):
    store = JobStore(DSN)
    await store.migrate()
    async with await store.connect() as conn:
        await conn.execute('TRUNCATE lab_jobs')
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key()))
    jwk.update(kid='test-key', alg='RS256', use='sig')
    jwks_app = web.Application()

    async def key_set(_):
        return web.json_response({'keys': [jwk]})

    jwks_app.router.add_get('/keys', key_set)
    async with TestClient(TestServer(jwks_app)) as jwks:
        issuer = str(jwks.make_url('/')).rstrip('/')
        monkeypatch.setenv('LAB_OIDC_ISSUER', issuer)
        monkeypatch.setenv('LAB_OIDC_AUDIENCE', 'hosted-test')
        monkeypatch.setenv('LAB_OIDC_JWKS_URL', str(jwks.make_url('/keys')))
        monkeypatch.setenv('LAB_POSTGRES_DSN', DSN)
        monkeypatch.setenv('LAB_DEPLOYMENT_MODE', 'hosted')
        monkeypatch.setenv('LAB_ARTIFACT_DIR', str(tmp_path))
        monkeypatch.setenv('LAB_ALLOW_DEVELOPER_JOBS', '1')
        developer = tmp_path / 'developers'
        developer.write_text(owner_id(issuer, 'user-a') + '\n')
        monkeypatch.setenv('LAB_DEVELOPER_OWNERS_FILE', str(developer))
        operator = tmp_path / 'operators'
        operator.write_text(owner_id(issuer, 'user-a') + '\n')
        monkeypatch.setenv('LAB_OPERATOR_OWNERS_FILE', str(operator))
        monkeypatch.setenv('LAB_PHOENIX_BASE_URL', 'http://127.0.0.1:6006')

        def bearer(subject):
            from datetime import datetime, timedelta, timezone
            now = datetime.now(timezone.utc)
            token = jwt.encode({'iss': issuer, 'aud': 'hosted-test', 'sub': subject,
                                'iat': now, 'exp': now + timedelta(minutes=5)}, key,
                               algorithm='RS256', headers={'kid': 'test-key'})
            return {'Authorization': 'Bearer ' + token}

        async with TestClient(TestServer(create_app('x' * 48))) as client:
            assert (await client.get('/v1/jobs')).status == 401
            assert (await client.get('/v1/observability', headers=bearer('user-b'))).status == 403
            operator_view = await (await client.get('/v1/observability',
                                                    headers=bearer('user-a'))).json()
            assert operator_view['phoenix_url'] == 'http://127.0.0.1:6006'
            assert operator_view['historical_import_started'] is False
            body = {'request_key': 'identity-test', 'spec': SPEC, 'max_model_calls': 10}
            assert (await client.post('/v1/jobs', json={**body, 'owner_id': 'b' * 64},
                                      headers=bearer('user-a'))).status == 400
            created = await client.post('/v1/jobs', json=body, headers=bearer('user-a'))
            assert created.status == 202
            job_id = (await created.json())['id']
            saved = tmp_path / 'journeys' / job_id
            saved.mkdir(parents=True)
            (saved / 'run.json').write_text(json.dumps({
                'run_id': job_id, 'episode_id': str(uuid.uuid4()), 'scenario_id': 'photography',
                'status': 'completed', 'created_at': '2026-12-17T00:00:00+00:00',
                'cleanup_confirmed': True, 'owner_pid': -1}))
            (saved / 'public-conversation.json').write_text('[]')
            async with await store.connect() as conn:
                await conn.execute("UPDATE lab_jobs SET status='completed', cleanup_confirmed=true WHERE id=%s", (job_id,))
            assert (await client.get('/v1/jobs/' + job_id, headers=bearer('user-b'))).status == 404
            assert (await client.post('/v1/jobs/' + job_id + '/cancel', headers=bearer('user-b'))).status == 404
            assert (await client.get('/v1/jobs/' + job_id + '/artifacts', headers=bearer('user-b'))).status == 404
            assert (await client.get('/v1/jobs/' + job_id + '/result', headers=bearer('user-b'))).status == 404
            assert (await client.post('/v1/jobs', json=body, headers=bearer('user-b'))).status == 403
            result = await client.get('/v1/jobs/' + job_id + '/result', headers=bearer('user-a'))
            assert result.status == 200 and (await result.json())['run']['run_id'] == job_id
            artifacts = await (await client.get('/v1/jobs/' + job_id + '/artifacts',
                                                 headers=bearer('user-a'))).json()
            public_copy = next(item for item in artifacts['artifacts'] if item['path'] == 'public-conversation.json')
            assert (await client.get('/v1/jobs/' + job_id + '/artifacts/' + public_copy['id'],
                                     headers=bearer('user-b'))).status == 404
            assert (await client.get('/v1/jobs/' + job_id + '/artifacts/' + public_copy['id'],
                                     headers=bearer('user-a'))).status == 200
            assert (await client.post('/v1/jobs/' + job_id + '/cancel', headers=bearer('user-a'))).status == 409
            queued = await (await client.post('/v1/jobs', json={**body, 'request_key': 'to-cancel'},
                                                headers=bearer('user-a'))).json()
            cancelled = await client.post('/v1/jobs/' + queued['id'] + '/cancel', headers=bearer('user-a'))
            assert (await cancelled.json())['status'] == 'cancelled'
            assert (await client.post('/v1/jobs/' + job_id + '/cancel', headers=bearer('user-a'))).status == 409
            async with await store.connect() as conn:
                await conn.execute("UPDATE lab_jobs SET status='recovery_required' WHERE id=%s", (job_id,))
            url = '/v1/jobs/' + job_id + '/recover'
            assert (await client.post(url, json={'old_worker_stopped': True},
                                      headers=bearer('user-b'))).status == 404
            assert (await client.post(url, json={'old_worker_stopped': False},
                                      headers=bearer('user-a'))).status == 400
            assert (await client.post(url, json={'old_worker_stopped': True},
                                      headers=bearer('user-a'))).status == 202
