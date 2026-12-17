"""Read-only, condition-scoped execution evidence from curated demo packs.

This module never opens a native trace or starts an observability service. The
optional Phoenix links come from a bounded local import receipt; richer native
advisor I/O remains in the explicitly started loopback viewer.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
from pathlib import Path
import re
import socket
from urllib.parse import parse_qsl, urlencode, urlparse

from . import guide_metadata, recordings
from .settings import ROOT, run_root

PHOENIX_RECEIPT = run_root() / 'observability/import-receipt.json'
MAX_RECEIPT_BYTES = 2 * 1024 * 1024


def _number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0 else None


def _text(value, limit=240):
    return value[:limit] if isinstance(value, str) else None


def _published(inventory, condition_id, requirement):
    """Read only files already checked by the public capture inventory."""
    result, seen = [], set()
    folder = guide_metadata.PACKS / inventory['scenario_id'] / inventory['run_id']
    for row in inventory['rows']:
        if row['id'] != requirement or row['condition_id'] != condition_id:
            continue
        for artifact in row['artifacts']:
            if artifact.get('privacy') == 'private' or not artifact.get('path') or artifact['path'] in seen:
                continue
            seen.add(artifact['path'])
            path = guide_metadata._safe_path(folder, artifact['path'])
            body = path.read_bytes()
            if hashlib.sha256(body).hexdigest() != artifact['sha256']:
                raise ValueError('Execution capture changed after verification')
            if path.suffix == '.jsonl':
                result.extend(json.loads(line) for line in body.splitlines() if line.strip())
            else:
                value = json.loads(body)
                result.extend(value if isinstance(value, list) else [value])
    return result


def _usage(rows):
    """Count calls and known provider tokens without treating missing usage as zero."""
    records = []
    for value in rows:
        if not isinstance(value, dict):
            continue
        row = {key: value[key] for key in ('call', 'public_turn', 'attempt', 'retry_of_call')
               if isinstance(value.get(key), int) and not isinstance(value[key], bool)}
        row.update({key: _text(value.get(key)) for key in
                    ('role', 'status', 'requested_model', 'selected_model', 'model', 'thread_id', 'finish_reason')})
        row['latency_ms'] = _number(value.get('latency_ms'))
        usage = value.get('usage')
        row['usage'] = ({key: _number(usage.get(key)) for key in ('prompt_tokens', 'completion_tokens', 'total_tokens')}
                        if isinstance(usage, dict) else None)
        records.append(row)
    by_role = []
    for role in sorted({row.get('role') or 'unknown' for row in records}):
        selected = [r for r in records if (r.get('role') or 'unknown') == role]
        by_role.append({'role': role, **_usage_total(selected)})
    return {'records': records, 'summary': {**_usage_total(records), 'by_role': by_role}, 'scope': 'condition',
            'notice': 'These are model requests for this condition. Request durations are not end-to-end learner latency. Missing token usage stays unknown; gateway calls are not guessed to be Relay spans.'}


def _usage_total(records):
    known = [row for row in records if row.get('usage') and row['usage'].get('total_tokens') is not None]
    timed = [row for row in records if row.get('latency_ms') is not None]
    return {'calls': len(records), 'known_tokens': sum(row['usage']['total_tokens'] for row in known),
            'unknown_usage_calls': len(records) - len(known),
            'model_request_ms': round(sum(row['latency_ms'] for row in timed), 3),
            'unknown_latency_calls': len(records) - len(timed)}


def _historical_range(spans):
    """Bound recorded span times by complete UTC days, including unknown ends."""
    times = []
    for span in spans or []:
        for key in ('started_at', 'ended_at'):
            value = span.get(key)
            if not isinstance(value, str) or not re.match(r'^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}', value):
                continue
            try:
                parsed = datetime.fromisoformat(value)
                if parsed.tzinfo is None:
                    # Match the existing historical importer's Intake loader
                    # convention; an unzoned Relay time has no such guarantee.
                    if span.get('source') != 'native-helix-intake':
                        continue
                    parsed = parsed.replace(tzinfo=timezone.utc)
                times.append(parsed.astimezone(timezone.utc))
            except (ValueError, OverflowError):
                continue
    if not times:
        return None
    try:
        start = min(times).replace(hour=0, minute=0, second=0, microsecond=0)
        end = max(times).replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    except OverflowError:
        return None
    return start.isoformat().replace('+00:00', 'Z'), end.isoformat().replace('+00:00', 'Z')


def _phoenix(scenario_id, run_id, condition_id, spans=None):
    unavailable = {'available': False, 'url': None, 'project_name': None, 'trace_urls': [],
                   'notice': 'No verified local historical import is recorded. Opening this guide never starts Phoenix or imports traces.'}
    if not _phoenix_running():
        unavailable['notice'] = 'The separate local Phoenix viewer is stopped. Start it explicitly to open historical traces; guide inspection never starts a service.'
        return unavailable
    path = PHOENIX_RECEIPT
    if not path.is_file() or any(p.is_symlink() for p in (path, *path.parents)) or path.stat().st_size > MAX_RECEIPT_BYTES:
        return unavailable
    try:
        value = json.loads(path.read_text())
        if value.get('schema') != 'citizen-phoenix-import/v1' or value.get('status') != 'verified':
            return unavailable
        for row in value.get('conditions', []):
            if (row.get('scenario_id'), row.get('run_id'), row.get('condition_id')) != (scenario_id, run_id, condition_id):
                continue
            urls = [row.get('url'), *row.get('trace_urls', [])]
            if not urls or not all(isinstance(url, str) and len(url) < 1600 and
                                  urlparse(url).scheme == 'http' and urlparse(url).netloc == '127.0.0.1:6006'
                                  and not urlparse(url).username for url in urls):
                return unavailable
            bounds = _historical_range(spans)
            if bounds:
                ranged = []
                for url in urls:
                    parsed = urlparse(url)
                    query = [(key, value) for key, value in parse_qsl(parsed.query, keep_blank_values=True)
                             if key not in {'timeRangeKey', 'timeRangeStart', 'timeRangeEnd'}]
                    query.extend(zip(('timeRangeStart', 'timeRangeEnd'), bounds))
                    ranged.append(parsed._replace(query=urlencode(query)).geturl())
                urls = ranged
            return {'available': True, 'url': urls[0], 'project_name': _text(row.get('project_name')),
                    'trace_urls': urls[1:], 'notice': 'Historical native advisor traces imported into local Phoenix. Phoenix is a separate loopback service; no new simulation runs when you open it.'}
    except (ValueError, TypeError, KeyError):
        pass
    return unavailable


def _phoenix_running():
    """Check the owned PID and listening socket without starting any process."""
    path = PHOENIX_RECEIPT.parent / 'service.json'
    if not path.is_file() or path.is_symlink() or path.stat().st_size > 4096:
        return False
    try:
        service = json.loads(path.read_text())
        pid = service.get('pid')
        if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 1:
            return False
        proc = Path(f'/proc/{pid}')
        fields = (proc / 'stat').read_text().rsplit(')', 1)[1].split()
        expected = str(ROOT / 'integrations/observability/.venv/bin/phoenix').encode()
        if (fields[0] == 'Z' or service.get('process_identity') != f'{pid}:{fields[19]}'
                or expected not in (proc / 'cmdline').read_bytes().split(b'\0')):
            return False
        with socket.create_connection(('127.0.0.1', 6006), timeout=0.25):
            return True
    except (OSError, ValueError, KeyError, TypeError, IndexError):
        return False


def _condition_conversation(trace, run_id, condition):
    """Use the selected condition's saved messages, including application turns."""
    if condition['purpose'] == 'baseline':
        return trace.get('conversation', [])
    if condition['purpose'] == 'managed':
        saved = json.loads(recordings.read(run_id, 'platform-condition.json'))
        if saved.get('condition_id') != condition['id'] or saved.get('parent_run_id') != run_id:
            raise ValueError('Managed conversation does not match the selected condition')
        return [{'role': 'assistant', 'public_turn': 1, 'content': saved.get('reply'),
                 'response_policy': saved.get('response_policy'), 'response_origin': saved.get('response_origin')}]
    comparison = json.loads(recordings.read(run_id, 'routing-comparison.json'))
    rows = [row for row in comparison.get('conditions', [])
            if row.get('condition_id') == condition['id'] and row.get('label') == condition['purpose']]
    if len(rows) != 1:
        raise ValueError('Conversation does not match the selected comparison condition')
    return rows[0].get('conversation', [])


def _turn_number(row):
    value = row.get('public_turn', row.get('turn'))
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _linked_turn(inventory, condition_id, public_turn, conversation, spans, tools):
    """Join recorded turn/tool IDs and native parent links, never time or order.

    A matched Fabric request/result identifies the public invocation. Delivery
    decisions retain the tool UUIDs for that turn; native parent IDs identify
    its request root and descendants. Missing or shared roots stay uncorrelated.
    """
    requests = [r for r in _published(inventory, condition_id, 'CAP-FAB-05') if _turn_number(r) == public_turn]
    results = [r for r in _published(inventory, condition_id, 'CAP-FAB-06') if _turn_number(r) == public_turn]
    if len(requests) != 1 or len(results) != 1:
        return None
    request, captured = requests[0], results[0]
    result = captured.get('result') or {}
    rid, thread = request.get('request_id'), request.get('thread_id')
    sequence = request.get('invocation_sequence')
    if (request.get('schema') != 'citizen-fabric-request/v1'
            or captured.get('schema') != 'citizen-fabric-result/v1'
            or not isinstance(rid, str) or not rid or not isinstance(thread, str) or not thread
            or request.get('request', {}).get('request_id') != rid
            or request.get('request', {}).get('relay_session_root') != thread
            or captured.get('request_id') != rid or result.get('request_id') != rid
            or captured.get('thread_id') != thread
            or not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 1
            or captured.get('invocation_sequence') != sequence
            or not isinstance(result.get('invocation_id'), str) or not result['invocation_id']
            or not isinstance(result.get('runtime_id'), str) or not result['runtime_id']
            or result.get('output', {}).get('runtime_id') != result['runtime_id']
            or captured.get('boundary_status') != 'returned' or result.get('status') != 'succeeded'
            or any(r.get('turn') is not None and r['turn'] != public_turn for r in (request, captured))):
        return None
    by_id = {row['id']: row for row in spans}
    if len(by_id) != len(spans):
        return None
    tools_by_id = {row.get('scope_uuid'): row for row in tools if row.get('scope_uuid')}
    if len(tools_by_id) != len([row for row in tools if row.get('scope_uuid')]):
        return None

    def roots(reply):
        policy = reply.get('response_policy') or {}
        if (_turn_number(policy) != _turn_number(reply) or policy.get('execution_kind') != 'native_agent'
                or policy.get('agent_invoked') is not True):
            return None
        anchors = policy.get('native_tool_evidence') or []
        found, anchor_ids = set(), set()
        for anchor in anchors:
            uid = anchor.get('native_id')
            node, tool = by_id.get(uid), tools_by_id.get(uid)
            if (anchor.get('origin') != 'native_relay' or node is None or tool is None
                    or node.get('category') != 'tool' or node.get('name') != anchor.get('name')
                    or tool.get('name') != anchor.get('name')):
                return None
            visited = set()
            while node.get('name') != 'deepagents-request':
                if node['id'] in visited or node.get('parent_id') not in by_id:
                    return None
                visited.add(node['id'])
                node = by_id[node['parent_id']]
            if node['id'] in visited or node.get('category') != 'agent' or node.get('parent_id') != thread:
                return None
            found.add(node['id'])
            anchor_ids.add(uid)
        return (found, anchor_ids) if found else None

    replies = [r for r in conversation if r.get('role') == 'assistant' and _turn_number(r) == public_turn]
    if len(replies) != 1:
        return None
    policy = replies[0].get('response_policy') or {}
    if policy.get('execution_kind') != 'native_agent' or policy.get('agent_invoked') is not True:
        return None
    selected = roots(replies[0])
    if selected is None or len(selected[0]) != 1:
        return None
    root_ids, anchor_ids = selected
    for reply in conversation:
        policy = reply.get('response_policy') or {}
        if (reply.get('role') != 'assistant' or _turn_number(reply) == public_turn
                or policy.get('agent_invoked') is False):
            continue
        other = roots(reply)
        if other is None or other[0] & root_ids:
            return None
    selected_ids = set(root_ids)
    while True:
        expanded = selected_ids | {row['id'] for row in spans if row.get('parent_id') in selected_ids}
        if expanded == selected_ids:
            break
        selected_ids = expanded
    return {'spans': [row for row in spans if row['id'] in selected_ids],
            'tools': [row for row in tools if row.get('scope_uuid') in selected_ids],
            'correlation': {'status': 'turn-linked', 'public_turn': public_turn,
                'request_id': rid, 'invocation_id': result['invocation_id'], 'runtime_id': result['runtime_id'],
                'thread_id': thread, 'root_scope_ids': sorted(root_ids), 'tool_scope_ids': sorted(anchor_ids),
                'explanation': 'This public turn is linked through its matched Fabric request/result, captured tool UUIDs and native parent links. Only that request subtree is shown; accounting and Phoenix links still cover the complete condition.'}}


def execution(scenario_id='photography', condition_id=None, public_turn=None):
    """Return one scenario/condition's reviewed scopes, tools and model accounting."""
    if public_turn is not None:
        if isinstance(public_turn, str) and re.fullmatch('[1-3]', public_turn):
            public_turn = int(public_turn)
        if isinstance(public_turn, bool) or public_turn not in (1, 2, 3):
            raise ValueError('Choose a public turn from 1 to 3')
    inventory = guide_metadata.metadata(scenario_id)
    conditions = inventory['conditions']
    if condition_id is None:
        condition = next((row for row in conditions if row['purpose'] == 'baseline'), None)
    else:
        condition = next((row for row in conditions if row['id'] == condition_id), None)
        if condition is None:
            raise ValueError('Condition does not belong to the selected scenario recording')
    if condition is None:
        return {'schema': 'citizen-guide-execution/v1', 'scenario_id': scenario_id, 'run_id': inventory['run_id'],
                'available': False, 'conditions': [], 'condition': None, 'spans': [], 'tools': [],
                'usage': _usage([]), 'notices': [inventory['notice']], 'inference_calls_for_inspection': 0}
    run_id, cid = inventory['run_id'], condition['id']
    trace = recordings.trace(run_id)
    conversation = _condition_conversation(trace, run_id, condition)
    replies = [row for row in conversation if row.get('role') == 'assistant']
    messages = [row for row in conversation if row.get('role') == 'user']
    if public_turn is not None and len([row for row in replies if _turn_number(row) == public_turn]) != 1:
        raise ValueError('The selected recording has no such public turn')
    relay = _published(inventory, cid, 'CAP-REL-02')
    spans, tools, notices = [], [], []
    for item in relay:
        for source in item.get('scopes', []):
            native_id = source.get('uuid')
            if not isinstance(native_id, str):
                continue
            spans.append({'id': native_id, 'parent_id': source.get('parent_uuid'),
                          **{key: source.get(key) for key in ('parent_available', 'category', 'name', 'status', 'started_at', 'ended_at', 'duration_ms')},
                          'source': 'native-relay', 'payload_availability': 'Model payloads are retained only in the private local trace viewer.'})
        tools.extend(item.get('tools', []))
        notices.extend(item.get('notices', []))
    if condition['purpose'] == 'managed':
        managed = json.loads(recordings.read(run_id, 'platform-trace.json'))
        for source in managed.get('spans', []):
            start, end = source.get('started_at'), source.get('ended_at')
            from .evidence import _duration
            spans.append({'id': source['span_id'], 'parent_id': source.get('parent_span_id'),
                          'category': str(source.get('kind', 'unknown')).lower(), 'name': source.get('name'),
                          'status': source.get('status'), 'started_at': start, 'ended_at': end,
                          'duration_ms': _duration(start, end), 'source': 'native-helix-intake',
                          'model': source.get('model'), 'usage': {key: source.get(key) for key in ('input_tokens', 'output_tokens', 'total_tokens')}})
        tools.extend(managed.get('tools', []))
    ids = {row['id'] for row in spans}
    for row in spans:
        row['parent_available'] = not row.get('parent_id') or row['parent_id'] in ids
    selected_turn = None
    application_only = False
    if public_turn is not None:
        reply = next(row for row in replies if _turn_number(row) == public_turn)
        message = next((row for row in messages if _turn_number(row) == public_turn), {})
        policy = reply.get('response_policy') or {}
        application_only = policy.get('agent_invoked') is False and policy.get('execution_kind') == 'application_clarification'
        selected_turn = {'number': public_turn, 'input': message.get('content'),
                         'output': reply.get('content'), 'execution_kind': policy.get('execution_kind', 'native_agent'),
                         'agent_invoked': not application_only,
                         'output_representation': 'historical_application_delivery'}
    condition_span_count = len(spans)
    phoenix = _phoenix(scenario_id, run_id, cid, spans)
    if application_only:
        spans, tools = [], []
        learner = ('UserSim still generated and checked the learner message.' if condition['purpose'] == 'baseline'
                   else 'This comparison replayed the baseline learner message without running UserSim again.')
        correlation = {'status': 'application-only', 'explanation': 'The application returned its configured clarification without calling Fabric, an advisor model or a course tool. ' + learner}
    else:
        correlation = {'status': 'condition-only', 'explanation': 'The exported native scopes belong to this condition. No per-turn or gateway-call correlation is invented where the publication does not retain that join.'}
        if public_turn is not None and condition['purpose'] != 'managed':
            linked = _linked_turn(inventory, cid, public_turn, conversation, spans, tools)
            if linked:
                spans, tools, correlation = linked['spans'], linked['tools'], linked['correlation']
    displayed_ids = {row['id'] for row in spans}
    for row in spans:
        row['parent_available'] = not row.get('parent_id') or row['parent_id'] in displayed_ids
    usage = _usage(_published(inventory, cid, 'CAP-GW-02'))
    coverage = [{'capability': 'Agent/model/tool execution', 'status': 'observed' if spans else 'not-executed' if application_only else 'unavailable'},
                {'capability': 'Tool inputs and returned course facts', 'status': 'observed' if tools else 'not-executed' if application_only else 'unavailable'},
                {'capability': 'Token usage and model-request duration', 'status': 'observed' if usage['records'] else 'unavailable'},
                {'capability': 'Skill execution, spawned subagents and memory access', 'status': 'not-established',
                 'explanation': 'A configured skill or available subagent is not evidence that it ran.'}]
    return {'schema': 'citizen-guide-execution/v1', 'available': True, 'scenario_id': scenario_id, 'run_id': run_id,
            'conditions': conditions, 'condition': condition, 'scope': 'condition', 'public_turn': public_turn,
            'selected_turn': selected_turn, 'correlation': correlation, 'spans': spans, 'tools': tools,
            'condition_span_count': condition_span_count, 'category_counts': dict(Counter(row['category'] for row in spans)),
            'usage': usage, 'run_usage': {'calls': trace.get('usage', {}).get('calls'), 'scope': 'whole-run'},
            'coverage': coverage, 'notices': list(dict.fromkeys(notices)),
            'phoenix': phoenix, 'inference_calls_for_inspection': 0}
