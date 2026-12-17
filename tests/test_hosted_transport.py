import json

from aiohttp.test_utils import TestClient, TestServer
import pytest

from learning_lab.hosted.http import create_app


@pytest.mark.asyncio
async def test_read_transport_requires_service_auth_and_cannot_dispatch_execution():
    async with TestClient(TestServer(create_app('x' * 48))) as client:
        assert (await client.get('/healthz')).status == 200
        payload = {'version': 1, 'id': 'request', 'method': 'journey', 'scope': 'guide', 'params': {'action': 'presets'}}
        assert (await client.post('/internal/rpc', json=payload)).status == 401
        headers = {'Authorization': 'Bearer ' + 'x' * 48}
        result = await (await client.post('/internal/rpc', json=payload, headers=headers)).json()
        assert result['version'] == 1 and 'result' in result
        for action in ['start', 'cancel', 'recover', 'get', 'list', 'artifact']:
            payload['params'] = {'action': action}
            denied = await (await client.post('/internal/rpc', json=payload, headers=headers)).json()
            assert denied['error']['code'] == 'invalid_request'
            assert 'x' * 48 not in json.dumps(denied)


@pytest.mark.asyncio
async def test_public_recorded_reads_survive_unavailable_identity_and_database(monkeypatch, tmp_path):
    monkeypatch.setenv('LAB_OIDC_JWKS_URL', 'http://untrusted.example/keys')
    monkeypatch.setenv('LAB_POSTGRES_DSN_FILE', str(tmp_path / 'missing-dsn'))
    async with TestClient(TestServer(create_app('x' * 48))) as client:
        assert (await client.get('/healthz')).status == 200
        assert (await client.get('/readyz')).status == 503
        headers = {'Authorization': 'Bearer ' + 'x' * 48}
        request = {'version': 1, 'id': 'offline', 'method': 'journey', 'scope': 'guide',
                   'params': {'action': 'presets'}}
        response = await client.post('/internal/rpc', json=request, headers=headers)
        assert response.status == 200 and 'result' in await response.json()
        assert (await client.get('/v1/jobs')).status == 503
