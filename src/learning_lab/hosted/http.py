"""Restricted HTTP transport for the existing read-only application services."""
from __future__ import annotations

import argparse
import hmac
import ipaddress
import json
import os
from pathlib import Path

from aiohttp import web

from learning_lab.catalogue import all_courses
from learning_lab.datasets import DatasetQuery, browse_personas, dataset_catalogue, persona_facets
from learning_lab.journey import JourneyService
from learning_lab.settings import artifact_root, cache_root, data_root, model_id, recordings_root, role_endpoint, run_root
from learning_lab.hosted.identity import Identity, IdentityVerifier, listed_owner, owner_id
from learning_lab.runtime_profiles import public_endpoint

TOKEN_KEY = web.AppKey('service_token', str)
GUIDE_KEY = web.AppKey('guide', JourneyService)
IDENTITY_KEY = web.AppKey('identity', IdentityVerifier)
JOBS_KEY = web.AppKey('jobs', object)
LOCAL_MODE = 'local-simulation'


def local_simulation() -> bool:
    return os.getenv('LAB_DEPLOYMENT_MODE') == LOCAL_MODE


def service_token() -> str:
    path = os.environ.get('LAB_BACKEND_TOKEN_FILE')
    if not path:
        raise ValueError('Mount LAB_BACKEND_TOKEN_FILE before starting the HTTP backend')
    token = Path(path).read_text().strip()
    if not 32 <= len(token) <= 4096 or any(c.isspace() for c in token):
        raise ValueError('Invalid backend service credential file')
    return token


def authorized(request: web.Request) -> bool:
    return hmac.compare_digest(request.headers.get('Authorization', ''), 'Bearer ' + request.app[TOKEN_KEY])


async def read_rpc(guide: JourneyService, method: str, params: dict, scope: str):
    if scope == 'guide' and method == 'journey':
        if params.get('action') not in {'presets', 'source', 'lesson', 'demo-persona', 'metadata', 'execution'}:
            raise ValueError('Only recorded guide inspection is available on this transport')
        return await guide.dispatch(params)
    if scope in {'datasets', 'legacy'}:
        if method == 'dataset_catalogue' and not params:
            return dataset_catalogue()
        if method == 'browse_personas':
            return browse_personas(DatasetQuery.model_validate(params))
        if method == 'persona_facets' and not set(params) - {'source'}:
            return persona_facets(**params)
        if scope == 'legacy' and method == 'catalogue' and not params:
            return [course.model_dump(mode='json') for course in all_courses()]
    raise ValueError('The operation is unavailable on the hosted read transport')


async def rpc(request: web.Request):
    if not authorized(request):
        raise web.HTTPUnauthorized()
    identity = None
    try:
        body = await request.json()
        if not isinstance(body, dict) or set(body) != {'version', 'id', 'method', 'params', 'scope'}:
            raise ValueError('Expected a versioned worker request')
        identity = body['id']
        if body['version'] != 1 or not isinstance(identity, str) or not 1 <= len(identity) <= 80:
            raise ValueError('Invalid protocol version or request identity')
        if not isinstance(body['params'], dict):
            raise ValueError('Expected operation parameters')
        result = await read_rpc(request.app[GUIDE_KEY], body['method'], body['params'], body['scope'])
        return web.json_response({'version': 1, 'id': identity, 'result': result}, dumps=lambda v: json.dumps(v, default=str),
                                 headers={'Cache-Control': 'no-store'})
    except (ValueError, KeyError, TypeError):
        return web.json_response({'version': 1, 'id': identity,
                                  'error': {'code': 'invalid_request', 'message': 'The read operation was denied or unavailable.'}},
                                 headers={'Cache-Control': 'no-store'})


async def health(request: web.Request):
    return web.json_response({'status': 'ok', 'service': 'persona-lab-backend', 'inference_calls': 0})


def capabilities() -> dict:
    """Filesystem/configuration inventory only: no DNS, container inspection or inference."""
    models = {}
    for role in ('assistant', 'user', 'judge', 'summary', 'designer', 'evaluation'):
        try:
            endpoint, key, proxy = role_endpoint(role)
            models[role] = {'configured': bool(endpoint and key), 'model': model_id(role),
                            'route': 'proxy' if proxy else 'direct'}
        except (OSError, ValueError):
            models[role] = {'configured': False, 'model': model_id(role), 'route': 'unavailable'}
    paths = {'datasets': data_root().is_dir(), 'recordings': recordings_root().is_dir(),
             'cache_writable': os.access(cache_root(), os.W_OK),
             'runs_writable': os.access(run_root(), os.W_OK),
             'artifacts_writable': os.access(artifact_root(), os.W_OK)}
    execution = {'database_configured': bool(os.getenv('LAB_POSTGRES_DSN_FILE') or os.getenv('LAB_POSTGRES_DSN')),
                 'openshell_gateway_configured': bool(os.getenv('LAB_OPENSHELL_GATEWAY_URL')),
                 'advisor_image_configured': bool(os.getenv('LAB_ADVISOR_IMAGE'))}
    def configured_url(name, suffix=''):
        value = os.getenv(name)
        try:
            return bool(value and public_endpoint(value).endswith(suffix))
        except ValueError:
            return False
    observability = {'otlp_traces_configured': configured_url('LAB_OTLP_TRACES_URL', '/v1/traces'),
                     'phoenix_operator_url_configured': configured_url('LAB_PHOENIX_BASE_URL')}
    inputs_present = (all(paths.values()) and all(execution.values())
                      and models['assistant']['configured'] and models['user']['configured'])
    return {'status': 'inputs_present' if inputs_present else 'incomplete',
            'execution_ready': False, 'models': models, 'storage': paths,
            'execution': execution, 'observability': observability, 'inference_calls': 0}


async def ready(request: web.Request):
    report = capabilities()
    report['identity_configured'] = local_simulation() or request.app[IDENTITY_KEY].configured
    report['database_connected'] = False
    report['worker'] = None
    if JOBS_KEY in request.app:
        try:
            store = request.app[JOBS_KEY]
            await store.probe()
            report['database_connected'] = True
            report['worker'] = await store.worker_snapshot()
        except Exception:
            pass
    worker = report['worker'] or {}
    report['worker_roles'] = worker.get('roles', {})
    execution_ready = worker.get('browser_ready') if local_simulation() else (
        worker.get('ready') and worker.get('gateway') and worker.get('image_digest_pinned')
    )
    report['execution_ready'] = bool(report['identity_configured'] and report['database_connected'] and execution_ready)
    report['status'] = 'ready' if report['execution_ready'] else 'incomplete'
    return web.json_response(report, status=200 if report['execution_ready'] else 503,
                             headers={'Cache-Control': 'no-store'})


async def private_context(request: web.Request):
    try:
        identity = await request.app[IDENTITY_KEY].verify(request.headers.get('Authorization', ''))
    except RuntimeError:
        raise web.HTTPServiceUnavailable(text='Platform identity is not configured') from None
    except ValueError:
        raise web.HTTPUnauthorized(text='Platform identity could not be verified') from None
    return identity, await private_jobs(request)


def local_browser_identity(request: web.Request) -> Identity:
    transport = request.transport
    peer = transport.get_extra_info('peername') if transport else None
    listener = transport.get_extra_info('sockname') if transport else None
    try:
        loopback = peer and listener and all(ipaddress.ip_address(addr[0]).is_loopback for addr in (peer, listener))
    except ValueError:
        loopback = False
    if not local_simulation() or not loopback:
        raise web.HTTPUnauthorized(text='The local simulation must use loopback.')
    # The dedicated local database has one workstation owner. Browser request
    # data and forwarded headers never participate in its identity.
    return Identity(owner_id('persona-lab:loopback', 'workstation'))


async def local_browser_context(request: web.Request):
    # The internal route has already authenticated the web service.
    return local_browser_identity(request), await private_jobs(request)


async def private_jobs(request: web.Request):
    if JOBS_KEY not in request.app:
        raise web.HTTPServiceUnavailable(text='Private job storage is not configured')
    store = request.app[JOBS_KEY]
    try:
        await store.probe()
    except Exception:
        raise web.HTTPServiceUnavailable(text='Private job storage is unavailable') from None
    return store


def private_response(value, *, status=200):
    return web.json_response(value, status=status, dumps=lambda data: json.dumps(data, default=str),
                             headers={'Cache-Control': 'no-store'})


async def submit_job(request: web.Request):
    identity, store = await private_context(request)
    if os.getenv('LAB_ALLOW_DEVELOPER_JOBS') != '1' or not listed_owner('LAB_DEVELOPER_OWNERS_FILE', identity.owner):
        raise web.HTTPForbidden(text='Developer execution is not enabled for this identity')
    try:
        body = await request.json()
        if not isinstance(body, dict) or set(body) != {'request_key', 'spec', 'max_model_calls'}:
            raise ValueError('Use the bounded private submission contract')
        ceiling = int(os.getenv('LAB_HOSTED_MAX_MODEL_CALLS', '120'))
        if not isinstance(body['max_model_calls'], int) or not 1 <= body['max_model_calls'] <= ceiling <= 120:
            raise ValueError('Model-call budget exceeds the operator limit')
        result = await store.submit(identity.owner, body['request_key'], body['spec'], body['max_model_calls'])
    except (ValueError, TypeError, KeyError):
        raise web.HTTPBadRequest(text='Invalid private job request') from None
    return private_response(result, status=202)


async def list_jobs(request: web.Request):
    identity, store = await private_context(request)
    return private_response({'jobs': await store.list(identity.owner)})


async def owned_job(request: web.Request):
    identity, store = await private_context(request)
    try:
        row = await store.get(identity.owner, request.match_info['job_id'])
    except (ValueError, TypeError):
        row = None
    if row is None or row.get('scenario_id') == 'live':
        raise web.HTTPNotFound(text='Private job not found')
    return identity, store, row


async def get_job(request: web.Request):
    _, _, row = await owned_job(request)
    from learning_lab.hosted.jobs import public as public_job
    return private_response(public_job(row))


async def cancel_job(request: web.Request):
    identity, store, row = await owned_job(request)
    result = await store.cancel(identity.owner, str(row['id']))
    if result is None:
        raise web.HTTPConflict(text='The job can no longer be cancelled')
    return private_response(result)


async def recover_job(request: web.Request):
    identity, store, row = await owned_job(request)
    if not listed_owner('LAB_OPERATOR_OWNERS_FILE', identity.owner):
        raise web.HTTPForbidden(text='Recovery requires an approved operator')
    try:
        body = await request.json()
    except (ValueError, TypeError):
        body = None
    if body != {'old_worker_stopped': True}:
        raise web.HTTPBadRequest(text='Confirm the previous worker is stopped before native cleanup')
    result = await store.request_recovery(identity.owner, str(row['id']))
    if result is None:
        raise web.HTTPConflict(text='Only a held interrupted job can be recovered')
    return private_response(result, status=202)


async def recover_live_job(request: web.Request):
    if local_simulation():
        if not authorized(request):
            raise web.HTTPUnauthorized()
        _, store = await local_browser_context(request)
    else:
        identity, store = await private_context(request)
        if not listed_owner('LAB_OPERATOR_OWNERS_FILE', identity.owner):
            raise web.HTTPForbidden(text='Recovery requires an approved operator')
    try:
        body = await request.json()
    except (ValueError, TypeError):
        body = None
    if body != {'old_worker_stopped': True}:
        raise web.HTTPBadRequest(text='Confirm the previous worker is stopped before native cleanup')
    try:
        recovered = await store.request_live_recovery(request.match_info['job_id'])
    except (ValueError, TypeError):
        recovered = None
    if recovered is None:
        raise web.HTTPConflict(text='Only a held interrupted browser run can be recovered')
    return private_response(recovered, status=202)


async def private_result(request: web.Request):
    _, _, row = await owned_job(request)
    if row['status'] in {'queued', 'running'}:
        raise web.HTTPConflict(text='The job has no saved result yet')
    guide = request.app[GUIDE_KEY]
    job_id = str(row['id'])
    try:
        if request.match_info.get('artifact_id'):
            value = guide.artifact(job_id, request.match_info['artifact_id'])
        elif request.path.endswith('/artifacts'):
            value = guide.artifacts(job_id)
        else:
            value = guide.trace(job_id)
    except (ValueError, OSError, KeyError):
        raise web.HTTPNotFound(text='Saved private result is unavailable') from None
    return private_response(value)


async def operator_observability(request: web.Request):
    identity, _ = await private_context(request)
    if not listed_owner('LAB_OPERATOR_OWNERS_FILE', identity.owner):
        raise web.HTTPForbidden(text='Observability access requires an approved operator')
    address = os.getenv('LAB_PHOENIX_BASE_URL')
    try:
        phoenix = public_endpoint(address) if address else None
    except ValueError:
        phoenix = None
    return private_response({'phoenix_url': phoenix,
                             'otlp_traces_configured': capabilities()['observability']['otlp_traces_configured'],
                             'historical_import_started': False,
                             'inference_calls_for_inspection': 0})


def create_app(token: str | None = None) -> web.Application:
    from learning_lab.hosted.live_http import register as register_live

    app = web.Application(client_max_size=65536)
    app[TOKEN_KEY] = token or service_token()
    app[GUIDE_KEY] = JourneyService()
    app[IDENTITY_KEY] = IdentityVerifier()
    if os.getenv('LAB_POSTGRES_DSN') or os.getenv('LAB_POSTGRES_DSN_FILE'):
        from learning_lab.hosted.jobs import JobStore
        try:
            app[JOBS_KEY] = JobStore()
        except (OSError, ValueError):
            pass  # Private requests stay unavailable; recorded reads still work.
    app.router.add_get('/healthz', health)
    app.router.add_get('/readyz', ready)
    app.router.add_post('/internal/rpc', rpc)
    register_live(app, token_key=TOKEN_KEY, guide_key=GUIDE_KEY,
                  context=local_browser_context if local_simulation() else private_context)
    app.router.add_post('/v1/jobs', submit_job)
    app.router.add_get('/v1/jobs', list_jobs)
    app.router.add_get('/v1/jobs/{job_id}', get_job)
    app.router.add_post('/v1/jobs/{job_id}/cancel', cancel_job)
    app.router.add_post('/v1/jobs/{job_id}/recover', recover_job)
    app.router.add_post('/v1/live/{job_id}/recover', recover_live_job)
    app.router.add_get('/v1/jobs/{job_id}/result', private_result)
    app.router.add_get('/v1/jobs/{job_id}/artifacts', private_result)
    app.router.add_get('/v1/jobs/{job_id}/artifacts/{artifact_id}', private_result)
    app.router.add_get('/v1/observability', operator_observability)

    async def close(application):
        await application[GUIDE_KEY].close()

    app.on_cleanup.append(close)
    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default=os.getenv('LAB_BACKEND_HOST', '127.0.0.1'))
    parser.add_argument('--port', type=int, default=int(os.getenv('LAB_BACKEND_PORT', '8081')))
    args = parser.parse_args()
    if local_simulation() and args.host not in {'127.0.0.1', '::1'}:
        parser.error('Local simulation must bind to a loopback IP address')
    web.run_app(create_app(), host=args.host, port=args.port, access_log=None, shutdown_timeout=25)


if __name__ == '__main__':
    main()
