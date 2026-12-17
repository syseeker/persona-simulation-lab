"""Restricted HTTP transport for the existing read-only application services."""
from __future__ import annotations

import argparse
import hmac
import json
import os
from pathlib import Path

from aiohttp import web

from learning_lab.catalogue import all_courses
from learning_lab.datasets import DatasetQuery, browse_personas, dataset_catalogue, persona_facets
from learning_lab.journey import JourneyService
from learning_lab.settings import artifact_root, cache_root, data_root, model_id, recordings_root, role_endpoint, run_root

TOKEN_KEY = web.AppKey('service_token', str)
GUIDE_KEY = web.AppKey('guide', JourneyService)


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
    inputs_present = (all(paths.values()) and all(execution.values())
                      and models['assistant']['configured'] and models['user']['configured'])
    return {'status': 'inputs_present' if inputs_present else 'incomplete',
            'execution_ready': False, 'models': models, 'storage': paths,
            'execution': execution, 'inference_calls': 0}


async def ready(request: web.Request):
    report = capabilities()
    return web.json_response(report, status=503, headers={'Cache-Control': 'no-store'})


def create_app(token: str | None = None) -> web.Application:
    app = web.Application(client_max_size=65536)
    app[TOKEN_KEY] = token or service_token()
    app[GUIDE_KEY] = JourneyService()
    app.router.add_get('/healthz', health)
    app.router.add_get('/readyz', ready)
    app.router.add_post('/internal/rpc', rpc)

    async def close(application):
        await application[GUIDE_KEY].close()

    app.on_cleanup.append(close)
    return app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default=os.getenv('LAB_BACKEND_HOST', '127.0.0.1'))
    parser.add_argument('--port', type=int, default=int(os.getenv('LAB_BACKEND_PORT', '8081')))
    args = parser.parse_args()
    web.run_app(create_app(), host=args.host, port=args.port, access_log=None, shutdown_timeout=25)


if __name__ == '__main__':
    main()
