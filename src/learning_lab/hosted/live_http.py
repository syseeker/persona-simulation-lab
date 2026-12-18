"""Private browser simulation actions. No browser-visible history or recovery."""
from __future__ import annotations

import hashlib
import hmac
import os
import re
from functools import partial
from typing import Literal
from uuid import UUID

from aiohttp import web
from pydantic import Field

from learning_lab.catalogue import StrictModel
from learning_lab.live_report import case_summary, evidence_snapshot


class BrowserRequest(StrictModel):
    mode: Literal['free-flow', 'random-case', 'related-case']
    query: str = Field(default='', max_length=600)
    source: Literal['ngc', 'hf-profile-only']
    source_id: str = Field(min_length=1, max_length=200)
    original_sha256: str = Field(pattern=r'^[a-f0-9]{64}$')
    max_turns: int = Field(default=3, ge=1, le=10, strict=True)
    request_key: UUID


def _error(message, status):
    return _reply({'error': message}, status=status)


def _reply(value, *, status=200):
    return web.json_response(value, status=status, headers={'Cache-Control': 'no-store'})


def _capability(token, owner, row):
    # Returns the same page proof for a retry of the same click. Only the owning
    # start request can get it. Neither the server list nor the browser stores it.
    payload = f"lab-browser-run:{owner}:{row['id']}:{row['request_key']}"
    return hmac.new(token.encode(), payload.encode(), hashlib.sha256).hexdigest()


def register(app, *, token_key, guide_key, context):
    app.router.add_post('/internal/live/{action}',
                        partial(action, token_key=token_key, guide_key=guide_key, context=context))


async def action(request: web.Request, *, token_key, guide_key, context):
    from learning_lab.hosted.jobs import LiveJobPending, public

    token = request.headers.get('X-Lab-Service-Token', '')
    backend_token = request.app[token_key]
    if not hmac.compare_digest(token.encode('utf-8', errors='surrogateescape'), backend_token.encode()):
        return _error('Browser simulation gateway authorization is required.', 401)
    if os.getenv('LAB_ENABLE_BROWSER_SIMULATION') != '1':
        return _error('Live browser simulation is disabled on this deployment.', 503)
    verb = request.match_info['action']
    try:
        identity, store = await context(request)
    except web.HTTPException as exc:
        return _error(exc.text, exc.status)
    if verb == 'capabilities':
        worker = await store.worker_snapshot()
        enabled = bool(worker and worker.get('browser_live') and worker.get('browser_ready'))
        missing = worker.get('browser_missing', []) if worker else []
        reason = 'Waiting for ' + ', '.join(missing) + '.' if missing else 'The live execution worker is unavailable.'
        return _reply({'enabled': enabled, 'reason': None if enabled else reason})

    try:
        data = await request.json()
        if not isinstance(data, dict):
            raise ValueError
    except (ValueError, TypeError):
        return _error('Expected a simulation request.', 400)
    if verb == 'start':
        from learning_lab.datasets import lock_personas
        from learning_lab.experiment_cases import CaseSelectionError, resolve_case
        from learning_lab.live_simulation import LiveSimulationSpec

        try:
            spec = BrowserRequest.model_validate(data)
            worker = await store.worker_snapshot()
            if not worker or not worker.get('browser_live') or not worker.get('browser_ready'):
                return _error('The live execution worker is unavailable.', 503)
            max_calls = int(os.getenv('LAB_HOSTED_MAX_MODEL_CALLS', '120'))
            if not 1 <= max_calls <= 120:
                return _error('The hosted simulation budget is not configured.', 503)
            query = spec.query.strip()
            inputs = spec.model_dump(mode='json', exclude={'request_key'}) | {'query': query}

            def prepare():
                case = resolve_case(spec.mode, query)
                selected = lock_personas(spec.source, [spec.source_id])['records'][0]
                if selected['original_profile_sha256'] != spec.original_sha256:
                    raise ValueError('The selected original has changed. Pick it again.')
                return LiveSimulationSpec.model_validate({
                    'scenario_id': 'live', 'case': case, 'source': spec.source, 'source_id': spec.source_id,
                    'original_sha256': spec.original_sha256, 'max_turns': spec.max_turns,
                }).model_dump(mode='json')

            row = await store.submit_live(identity.owner, str(spec.request_key), inputs, max_calls, prepare)
            return _reply({'run_id': str(row['id']), 'session_key': _capability(backend_token, identity.owner, row),
                           'run': public(row), 'case': case_summary(row['spec']['case'])}, status=202)
        except LiveJobPending:
            return _error('You already have a queued or active simulation.', 409)
        except CaseSelectionError as exc:
            return _error(str(exc), 400)
        except (ValueError, IndexError, KeyError, OSError):
            # Validation errors can contain submitted content. Use the actionable
            # class of failure without repeating the original, model text or paths.
            return _error('No approved case or matching original was available. Check the input and persona.', 400)
    if verb not in {'status', 'cancel', 'artifact'}:
        return _error('Unknown simulation action.', 404)

    required = {'run_id', 'session_key'} | ({'artifact_id'} if verb == 'artifact' else set())
    if (set(data) != required or not isinstance(data['run_id'], str)
            or not re.fullmatch(r'[a-f0-9-]{36}', data['run_id']) or not isinstance(data['session_key'], str)
            or not re.fullmatch(r'[a-f0-9]{64}', data['session_key'])):
        return _error('This run is unavailable in this browser session.', 404)
    try:
        row = await store.get(identity.owner, data['run_id'])
    except (ValueError, TypeError):
        row = None
    if (not row or row['scenario_id'] != 'live'
            or not hmac.compare_digest(data['session_key'], _capability(backend_token, identity.owner, row))):
        return _error('This run is unavailable in this browser session.', 404)
    if verb == 'cancel':
        result = await store.cancel(identity.owner, str(row['id']))
        return _reply({'run': result}) if result else _error('This run can no longer be cancelled.', 409)
    guide = request.app[guide_key]
    folder = guide.folder(str(row['id']))
    try:
        state = guide.get(str(row['id']))
    except (ValueError, OSError):
        state = {}
    evidence = row.get('live_evidence')
    if evidence is None:
        evidence = evidence_snapshot(folder, state, row['spec']['case'])
    if verb == 'artifact':
        artifact = next((entry for entry in evidence['artifacts'] if entry['id'] == data['artifact_id']), None)
        return _reply(artifact) if artifact else _error('This item of evidence is unavailable.', 404)
    artifacts = [{key: entry[key] for key in ('id', 'path')} for entry in evidence['artifacts']]
    run = public(row) | {key: state[key] for key in ('stage', 'calls', 'turn_limit', 'execution_kind', 'error') if key in state}
    return _reply({**evidence, 'artifacts': artifacts, 'run': run})
