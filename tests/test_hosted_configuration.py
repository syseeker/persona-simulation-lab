import json

from aiohttp.test_utils import TestClient, TestServer
import httpx
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from learning_lab.hosted.http import create_app
from learning_lab.inference import Budget, Gateway
from learning_lab.ngc_personas import file_sha256
from learning_lab.personas import DATASET, REVISION
from learning_lab.settings import credential, data_root, role_endpoint
from scripts.prepare_datasets import validate_hf


def test_mounted_role_secrets_and_independent_endpoint(monkeypatch, tmp_path):
    key = tmp_path / 'advisor-key'
    key.write_text('private-advisor-credential\n')
    key.chmod(0o400)
    monkeypatch.setenv('LAB_ASSISTANT_BASE_URL', 'https://advisor.example/v1/')
    monkeypatch.setenv('LAB_ASSISTANT_API_KEY_FILE', str(key))
    monkeypatch.setenv('LAB_USER_BASE_URL', 'https://learner.example/v1')
    monkeypatch.setenv('LAB_USER_API_KEY', 'private-learner-credential')
    assert role_endpoint('assistant') == ('https://advisor.example/v1', 'private-advisor-credential', False)
    assert role_endpoint('user') == ('https://learner.example/v1', 'private-learner-credential', False)
    assert credential('LAB_ASSISTANT_API_KEY') == 'private-advisor-credential'
    key.chmod(0o600)
    key.write_text('')
    with pytest.raises(ValueError, match='Mounted credential file'):
        role_endpoint('assistant')


def test_hf_integrity_detects_changed_mounted_asset(monkeypatch, tmp_path):
    monkeypatch.setenv('LAB_DATA_DIR', str(tmp_path))
    folder = data_root() / 'hf/data'
    folder.mkdir(parents=True)
    shard = folder / 'train-00000-of-00002.parquet'
    pq.write_table(pa.table({'uuid': ['synthetic-1'], 'age': [24]}), shard)
    audit = {'dataset': DATASET, 'revision': REVISION, 'license': 'CC BY 4.0',
             'file_sha256': {shard.name: file_sha256(shard)}, 'row_count': 1,
             'distinct_ids': 1, 'ocean_fields_present': []}
    (tmp_path / 'persona-audit.json').write_text(json.dumps(audit))
    assert validate_hf()['ready'] is True
    pq.write_table(pa.table({'uuid': ['synthetic-2'], 'age': [24]}), shard)
    assert validate_hf()['ready'] is False


@pytest.mark.asyncio
async def test_offline_readiness_never_returns_credentials(monkeypatch, tmp_path):
    monkeypatch.setenv('LAB_RUN_DIR', str(tmp_path))
    monkeypatch.setenv('LAB_CACHE_DIR', str(tmp_path))
    monkeypatch.setenv('LAB_ARTIFACT_DIR', str(tmp_path))
    monkeypatch.setenv('LAB_DATA_DIR', str(tmp_path))
    monkeypatch.setenv('LAB_RECORDINGS_DIR', str(tmp_path))
    monkeypatch.setenv('LAB_ASSISTANT_API_KEY', 'secret-excluded-from-readiness')
    async with TestClient(TestServer(create_app('x' * 48))) as client:
        response = await client.get('/readyz')
        assert response.status == 503
        body = await response.text()
        assert 'secret-excluded-from-readiness' not in body
        assert 'inference_calls": 0' in body


@pytest.mark.asyncio
async def test_gateway_uses_role_endpoint_and_redacts_file_secret(monkeypatch, tmp_path):
    secret = 'private-mounted-model-credential'
    file = tmp_path / 'model-key'
    file.write_text(secret + '\n')
    monkeypatch.setenv('LAB_ASSISTANT_BASE_URL', 'http://offline.example/v1')
    monkeypatch.setenv('LAB_ASSISTANT_API_KEY_FILE', str(file))

    def provider(request):
        assert str(request.url) == 'http://offline.example/v1/chat/completions'
        assert request.headers['authorization'] == 'Bearer ' + secret
        return httpx.Response(400, json={'error': {'message': 'Rejected ' + secret}})

    gateway = Gateway(Budget(1), 'live')
    await gateway._client.aclose()
    gateway._client = httpx.AsyncClient(transport=httpx.MockTransport(provider))
    try:
        with pytest.raises(RuntimeError, match='HTTP 400'):
            await gateway.complete({'model': 'fixture', 'messages': [{'role': 'user', 'content': 'Hi'}]})
        assert secret not in json.dumps(gateway.budget.records)
        assert gateway.budget.records[0]['provider_route'] == 'role-endpoint'
    finally:
        await gateway._client.aclose()
