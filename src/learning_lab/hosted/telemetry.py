"""Optional, content-free OTLP summary of a finished private job.

Actual replies and tool results remain in owner-protected artifacts. This
export deliberately contains only bounded operational metadata and never
imports historical recordings or starts execution.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re

import httpx
from google.protobuf.message import DecodeError

from learning_lab.runtime_profiles import public_endpoint


def _nanos(value) -> int:
    if isinstance(value, str):
        value = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if value.tzinfo is None:
        raise ValueError('A timezone-aware job timestamp is required')
    return int(value.astimezone(timezone.utc).timestamp() * 1_000_000_000)


def _header_file() -> dict[str, str]:
    path = os.getenv('LAB_OTLP_HEADERS_FILE')
    if not path:
        return {}
    raw = Path(path).read_bytes()
    if len(raw) > 8192:
        raise ValueError('OTLP header configuration is too large')
    values = json.loads(raw)
    if not isinstance(values, dict) or len(values) > 12:
        raise ValueError('OTLP headers must be a bounded JSON object')
    headers = {}
    for key, value in values.items():
        if (not isinstance(key, str) or not re.fullmatch(r'[A-Za-z0-9-]{1,64}', key)
                or key.lower() in {'content-type', 'content-length', 'host'}
                or not isinstance(value, str) or not 1 <= len(value) <= 4096
                or any(char in value for char in '\r\n')):
            raise ValueError('An OTLP header is invalid')
        headers[key] = value
    return headers


def summary_protobuf(row: dict, state: dict, project: str) -> bytes:
    """Only these named scalar fields may leave the private result store."""
    from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceRequest
    from opentelemetry.proto.common.v1.common_pb2 import AnyValue, KeyValue, InstrumentationScope
    from opentelemetry.proto.resource.v1.resource_pb2 import Resource
    from opentelemetry.proto.trace.v1.trace_pb2 import ResourceSpans, ScopeSpans, Span, Status

    def attr(key, value):
        kind = 'bool_value' if isinstance(value, bool) else 'int_value' if isinstance(value, int) else 'string_value'
        return KeyValue(key=key, value=AnyValue(**{kind: value}))

    job_id = str(row['id'])
    attributes = {
        'citizen.run.id': job_id,
        'citizen.scenario.id': str(row['scenario_id']),
        'citizen.job.status': str(row['status']),
        'citizen.cleanup.confirmed': bool(row.get('cleanup_confirmed')),
    }
    for field, label in [('calls', 'citizen.model.attempts'),
                         ('evaluation_passed', 'citizen.evaluation.passed'),
                         ('evaluation_total', 'citizen.evaluation.total')]:
        value = state.get(field)
        if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
            attributes[label] = value
    if row.get('error_code') and re.fullmatch(r'[A-Za-z_]{1,100}', str(row['error_code'])):
        attributes['citizen.job.error_code'] = str(row['error_code'])
    start = _nanos(row.get('started_at') or row['created_at'])
    end = _nanos(row.get('ended_at') or row.get('started_at') or row['created_at'])
    end = max(start, end)
    trace_id = hashlib.sha256(('citizen-live-trace:' + job_id).encode()).digest()[:16]
    span_id = hashlib.sha256(('citizen-live-span:' + job_id).encode()).digest()[:8]
    span = Span(trace_id=trace_id, span_id=span_id, name='citizen.hosted.job',
                kind=Span.SPAN_KIND_INTERNAL, start_time_unix_nano=start,
                end_time_unix_nano=end, attributes=[attr(k, v) for k, v in attributes.items()],
                status=Status(code=Status.STATUS_CODE_ERROR if row['status'] == 'failed'
                              else Status.STATUS_CODE_OK if row['status'] == 'completed'
                              else Status.STATUS_CODE_UNSET))
    request = ExportTraceServiceRequest(resource_spans=[ResourceSpans(
        resource=Resource(attributes=[attr('service.name', 'persona-simulation-lab'),
                                      attr('openinference.project.name', project)]),
        scope_spans=[ScopeSpans(scope=InstrumentationScope(name='citizen-hosted-summary', version='1'),
                               spans=[span])])])
    return request.SerializeToString()


async def export_summary(row: dict, state: dict) -> dict:
    address = os.getenv('LAB_OTLP_TRACES_URL')
    if not address:
        return {'status': 'not_configured', 'exported_spans': 0}
    try:
        url = public_endpoint(address)
        if not url.endswith('/v1/traces'):
            raise ValueError('OTLP traces URL must end in /v1/traces')
        project = os.getenv('LAB_OTLP_PROJECT', 'citizen-lab-live')
        if not re.fullmatch(r'[A-Za-z0-9._-]{1,80}', project):
            raise ValueError('Invalid OTLP project name')
        headers = _header_file()
        payload = summary_protobuf(row, state, project)
        ca_file = os.getenv('LAB_OTLP_CA_FILE') or True
        async with httpx.AsyncClient(timeout=5, follow_redirects=False, trust_env=False,
                                     verify=ca_file) as client:
            response = await client.post(url, content=payload,
                                         headers={**headers, 'Content-Type': 'application/x-protobuf'})
        if response.status_code not in {200, 202}:
            return {'status': 'failed', 'exported_spans': 0, 'http_status': response.status_code}
        if response.content:
            from opentelemetry.proto.collector.trace.v1.trace_service_pb2 import ExportTraceServiceResponse
            parsed = ExportTraceServiceResponse.FromString(response.content)
            if parsed.partial_success.rejected_spans:
                return {'status': 'failed', 'exported_spans': 0,
                        'http_status': response.status_code, 'rejected_spans': parsed.partial_success.rejected_spans}
        return {'status': 'delivered', 'exported_spans': 1, 'http_status': response.status_code}
    except (OSError, ValueError, httpx.HTTPError, KeyError, TypeError, DecodeError):
        # Exception text can contain a secret-bearing endpoint or header.
        return {'status': 'failed', 'exported_spans': 0, 'error_code': 'otlp_delivery_unavailable'}
