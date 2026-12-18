"""Start the single-user simulation stack on this workstation."""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import secrets
import signal
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / '.private/live-dev'
IMAGE = 'postgres:17.7-bookworm@sha256:86e0b703649d7a792bd9243ee28afc9d8f7c6b2b5638077c9d6882d4d472bbfd'


def secret_file(path: Path) -> str:
    if path.is_symlink():
        raise ValueError('Use a regular file for local simulation credentials')
    if not path.exists():
        path.write_text(secrets.token_hex(32) + '\n')
    path.chmod(0o600)
    return path.read_text().strip()


def docker(*args, check=True) -> subprocess.CompletedProcess:
    return subprocess.run(['docker', *args], capture_output=True, text=True, check=check, timeout=180)


def start_database(database: dict):
    scope = hashlib.sha256(os.fsencode(STATE)).hexdigest()[:12]
    container = f'persona-live-postgres-{scope}'
    password_file = STATE / 'postgres-password'
    password = secret_file(password_file)
    found = docker('container', 'inspect', '--format', '{{.State.Running}}', container, check=False)
    if found.returncode:
        docker('run', '--detach', '--name', container,
               '--publish', '127.0.0.1::5432',
               '--mount', f'type=volume,src={container},dst=/var/lib/postgresql/data',
               '--mount', f'type=bind,src={password_file},dst=/run/lab-postgres-password,readonly',
               '--env', 'POSTGRES_USER=lab', '--env', 'POSTGRES_DB=lab',
               '--env', 'POSTGRES_PASSWORD_FILE=/run/lab-postgres-password', IMAGE)
        database['started'] = container
    elif found.stdout.strip() != 'true':
        docker('container', 'start', container)
        database['started'] = container
    port = docker('port', container, '5432/tcp').stdout.strip().split(':')[-1]
    if not port.isdigit():
        raise ValueError('Local PostgreSQL has no loopback port')
    for _ in range(30):
        ready = docker('exec', container, 'pg_isready', '-U', 'lab', '-d', 'lab', check=False)
        if ready.returncode == 0:
            return f'postgresql://lab:{password}@127.0.0.1:{port}/lab'
        time.sleep(1)
    raise RuntimeError('Local PostgreSQL did not become ready')


def launch(name, command, env):
    target = STATE / 'logs' / f'{name}.log'
    target.parent.mkdir(exist_ok=True, mode=0o700)
    with target.open('ab') as log:
        target.chmod(0o600)
        return subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=log, start_new_session=True)


def stop(process):
    if process.poll() is not None:
        return
    os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=90)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()


def read(url, *, data=None, token=None):
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'} if token else {}
    with urlopen(Request(url, data=data, headers=headers), timeout=3) as response:
        return json.load(response)


def wait_for_web(origin, processes):
    for _ in range(60):
        exited = [name for name, process in processes.items() if process.poll() is not None]
        if exited:
            raise RuntimeError(f'{", ".join(exited)} stopped. See {STATE / "logs"}.')
        try:
            read(origin + '/healthz')
            return
        except (URLError, TimeoutError):
            time.sleep(0.5)
    raise RuntimeError('The local web server did not become ready')


def serve(args, token_file, web_origin, backend_origin, processes, database):
    if not (ROOT / 'web/node_modules/.bin/vite').is_file():
        raise RuntimeError('Install the web dependencies with npm --prefix web ci')
    import psycopg  # noqa: F401 – fail before starting services if hosted dependencies are missing

    common = os.environ | {
        'LAB_DEPLOYMENT_MODE': 'local-simulation',
        'LAB_BACKEND_TOKEN_FILE': str(token_file),
    }
    for key in ('LAB_BACKEND_URL', 'LAB_BASE_PATH', 'ADDRESS_HEADER', 'HOST_HEADER', 'PROTOCOL_HEADER',
                'PORT_HEADER', 'LAB_POSTGRES_DSN', 'LAB_POSTGRES_DSN_FILE'):
        common.pop(key, None)
    backend = common | {
        'LAB_ENABLE_BROWSER_SIMULATION': '1',
        'LAB_RUN_DIR': str(STATE / 'runs'),
        'LAB_ARTIFACT_DIR': str(STATE / 'runs'),
        'LAB_OTLP_TRACES_URL': '',
    }
    revision = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True)
    if revision.returncode == 0:
        backend['LAB_SOURCE_REVISION'] = revision.stdout.strip()
    if args.postgres_dsn_file:
        backend['LAB_POSTGRES_DSN_FILE'] = str(args.postgres_dsn_file.expanduser().resolve(strict=True))
    else:
        backend['LAB_POSTGRES_DSN'] = start_database(database)
    backend['LAB_OPENSHELL_IMAGE'] = (
        os.getenv('LAB_OPENSHELL_IMAGE') or os.getenv('LAB_ADVISOR_IMAGE') or 'citizen-learning-advisor:live-dev'
    )
    web_env = common | {
        'ORIGIN': web_origin,
        'LAB_LOCAL_SIMULATION_ORIGIN': web_origin,
        'LAB_LOCAL_SIMULATION_BACKEND_URL': backend_origin,
    }
    processes['backend'] = launch('backend', [sys.executable, '-m', 'learning_lab.hosted.http',
                                 '--host', '127.0.0.1', '--port', str(args.backend_port)], backend)
    processes['worker'] = launch('worker', [sys.executable, '-m', 'learning_lab.hosted.worker'], backend)
    processes['web'] = launch('web', ['npm', '--prefix', 'web', 'run', 'dev', '--', '--port',
                              str(args.web_port), '--strictPort'], web_env)
    wait_for_web(web_origin, processes)
    print(f'Open {web_origin} and choose Simulate a Session.', flush=True)
    print(f'Logs and saved runs are in {STATE}. Press Ctrl+C to stop.', flush=True)
    while all(process.poll() is None for process in processes.values()):
        time.sleep(1)
    exited = [name for name, process in processes.items() if process.poll() is not None]
    raise RuntimeError(f'{", ".join(exited)} stopped. See {STATE / "logs"}.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--web-port', type=int, default=5194)
    parser.add_argument('--backend-port', type=int, default=5195)
    parser.add_argument('--postgres-dsn-file', type=Path)
    parser.add_argument('--recover', type=UUID, help='Request cleanup of a held local run after its old worker has stopped')
    args = parser.parse_args()
    if (args.web_port == args.backend_port
            or not all(1024 <= port <= 65535 for port in (args.web_port, args.backend_port))):
        parser.error('Choose distinct Web and backend ports between 1024 and 65535')
    web_origin = f'http://127.0.0.1:{args.web_port}'
    backend_origin = f'http://127.0.0.1:{args.backend_port}'
    token_file = STATE / 'backend-token'
    os.umask(0o077)
    if args.recover:
        try:
            result = read(f'{backend_origin}/v1/live/{args.recover}/recover',
                          data=b'{"old_worker_stopped":true}', token=token_file.read_text().strip())
        except (OSError, HTTPError):
            parser.exit(1, 'Local recovery could not be queued. Check the backend and run state.\n')
        print(result['status'])
        return
    STATE.mkdir(parents=True, exist_ok=True, mode=0o700)
    processes = {}
    database = {}
    with (STATE / 'launcher.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.exit(1, 'A local simulation stack is already running.\n')
        signal.signal(signal.SIGTERM, signal.default_int_handler)
        try:
            secret_file(token_file)
            serve(args, token_file, web_origin, backend_origin, processes, database)
        except KeyboardInterrupt:
            pass
        except ImportError:
            parser.exit(1, 'Install the backend dependencies with uv sync --locked --extra hosted.\n')
        except (ValueError, RuntimeError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
        except (OSError, subprocess.SubprocessError):
            print(f'Check Docker or the supplied PostgreSQL connection and {STATE / "logs"}.', file=sys.stderr)
            return 1
        finally:
            for process in reversed(tuple(processes.values())):
                stop(process)
            if database.get('started'):
                docker('container', 'stop', database['started'], check=False)


if __name__ == '__main__':
    raise SystemExit(main())
