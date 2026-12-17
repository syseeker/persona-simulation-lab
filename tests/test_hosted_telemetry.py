"""The optional collector sees only operational fields, never private content."""
from datetime import datetime, timezone
import json
import uuid

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
import pytest

from learning_lab.hosted.telemetry import export_summary, summary_protobuf


NOW = datetime(2026, 12, 17, tzinfo=timezone.utc)
ROW = {'id': uuid.UUID('e8717184-f802-476b-8d3f-bb33d65e75da'),
       'scenario_id': 'dreamjob', 'status': 'completed', 'cleanup_confirmed': True,
       'created_at': NOW, 'started_at': NOW, 'ended_at': NOW,
       'spec': {'private_persona': 'NEVER-SEND-PRIVATE-PROFILE'}}
STATE = {'calls': 5, 'evaluation_passed': 4, 'evaluation_total': 5,
         'private_prompt': 'NEVER-SEND-PRIVATE-PROMPT',
         'model_reply': 'NEVER-SEND-MODEL-TEXT'}


def test_summary_contains_only_named_operational_attributes():
    from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest
    encoded = summary_protobuf(ROW, STATE, 'citizen-lab-live')
    assert all(value not in encoded for value in
               [b'NEVER-SEND-PRIVATE-PROFILE', b'NEVER-SEND-PRIVATE-PROMPT', b'NEVER-SEND-MODEL-TEXT'])
    span = ExportTraceServiceRequest.FromString(encoded).resource_spans[0].scope_spans[0].spans[0]
    assert len(span.trace_id) == 16 and len(span.span_id) == 8
    assert {attr.key for attr in span.attributes} == {
        'citizen.run.id', 'citizen.scenario.id', 'citizen.job.status',
        'citizen.cleanup.confirmed', 'citizen.model.attempts',
        'citizen.evaluation.passed', 'citizen.evaluation.total'}
    assert span.trace_id == ExportTraceServiceRequest.FromString(
        summary_protobuf(ROW, STATE, 'citizen-lab-live')).resource_spans[0].scope_spans[0].spans[0].trace_id


@pytest.mark.asyncio
async def test_explicit_otlp_export_is_bounded_and_does_not_import_history(monkeypatch, tmp_path):
    from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceResponse
    seen = []
    app = web.Application()

    async def collect(request):
        data = await request.read()
        assert request.headers['Authorization'] == 'Bearer private-test-token'
        assert b'NEVER-SEND-' not in data
        seen.append(data)
        return web.Response(body=ExportTraceServiceResponse().SerializeToString(),
                            content_type='application/x-protobuf')

    app.router.add_post('/v1/traces', collect)
    headers = tmp_path / 'headers.json'
    headers.write_text(json.dumps({'Authorization': 'Bearer private-test-token'}))
    monkeypatch.setenv('LAB_OTLP_HEADERS_FILE', str(headers))
    async with TestClient(TestServer(app)) as client:
        monkeypatch.setenv('LAB_OTLP_TRACES_URL', str(client.make_url('/v1/traces')))
        receipt = await export_summary(ROW, STATE)
    assert receipt == {'status': 'delivered', 'exported_spans': 1, 'http_status': 200}
    assert len(seen) == 1
    monkeypatch.delenv('LAB_OTLP_TRACES_URL')
    assert await export_summary(ROW, STATE) == {'status': 'not_configured', 'exported_spans': 0}
