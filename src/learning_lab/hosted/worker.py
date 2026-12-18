"""One-job-at-a-time hosted executor; expired work is held for explicit cleanup."""
from __future__ import annotations

import argparse
import asyncio
import os
import signal
import uuid

from learning_lab.hosted.jobs import JobStore
from learning_lab.journey import JourneyService, write_json
from learning_lab.hosted.telemetry import export_summary


class ExecutionWorker:
    def __init__(self, store: JobStore, service: JourneyService | None = None):
        self.store = store
        self.service = service or JourneyService()
        self.identity = str(uuid.uuid4())
        self.stop = asyncio.Event()
        self.report = {'ready': False, 'reason': 'worker has not checked prerequisites'}

    async def announce(self, *, refresh=False):
        if refresh:
            try:
                report = await self.service.readiness()
                native_image = bool(report['native']['image'])
                self.report = {'ready': bool(report['ready']),
                               'roles': report.get('roles', {}),
                               'datasets': {item['source']: item['ready'] for item in report.get('datasets', [])},
                               'gateway': bool(report['native']['gateway']),
                               'image_digest_pinned': native_image and os.getenv('LAB_DEPLOYMENT_MODE') == 'hosted'}
                roles = self.report['roles']
                checks = {
                    'OpenShell gateway': self.report['gateway'],
                    'advisor image': native_image,
                    'model roles': all(roles.get(role) for role in ('assistant', 'user', 'judge', 'summary', 'evaluation')),
                    'original persona dataset': any(self.report['datasets'].values()),
                }
                self.report['browser_missing'] = [label for label, ready in checks.items() if not ready]
                self.report['browser_ready'] = not self.report['browser_missing']
            except Exception as exc:
                self.report = {'ready': False, 'reason': type(exc).__name__}
        self.report['browser_live'] = True
        await self.store.announce(self.identity, self.report)

    async def _heartbeat(self, job_id: str, task: asyncio.Task):
        while not task.done():
            await asyncio.sleep(5)
            try:
                row = await self.store.heartbeat(self.identity, job_id)
                await self.announce()
            except Exception:
                # Losing the lease means no further billable work is safe.
                task.cancel()
                return
            if row is None or row['cancel_requested'] or self.stop.is_set():
                task.cancel()
                return

    async def record_export(self, job_id: str, finished: dict | None):
        if finished is None:
            return
        try:
            try:
                state = self.service.get(job_id)
            except (OSError, ValueError, KeyError):
                state = {}
            receipt = await export_summary(finished, state)
            folder = self.service.folder(job_id)
            if folder.is_dir():
                write_json(folder / 'observability-export.json', receipt)
        except Exception:
            # Telemetry and its receipt must never overturn the durable result.
            return

    async def execute(self, row: dict):
        job_id = str(row['id'])

        async def finish(status, *, cleanup_confirmed, error_code=None):
            options = {'cleanup_confirmed': cleanup_confirmed, 'error_code': error_code}
            if row.get('scenario_id') == 'live':
                from learning_lab.live_report import evidence_snapshot

                try:
                    state = self.service.get(job_id)
                except (OSError, ValueError, KeyError):
                    state = {}
                options['live_evidence'] = evidence_snapshot(self.service.folder(job_id), state, row['spec']['case'])
            return await self.store.finish(self.identity, job_id, status, **options)

        if row['status'] == 'recovering':
            try:
                if not (self.service.folder(job_id) / 'run.json').is_file():
                    # The guard can be written before run.json. Clear it only
                    # when this identity owns an otherwise empty run directory.
                    result_status = 'interrupted'
                    cleanup = self.service.recover_unstarted(job_id)
                else:
                    state = await self.service.recover(job_id)
                    result_status, cleanup = 'interrupted', bool(state['cleanup_confirmed'])
            except Exception:
                result_status, cleanup = 'recovery_required', False
            finished = await finish(result_status, cleanup_confirmed=cleanup,
                                    error_code=None if cleanup else 'native_cleanup_unconfirmed')
            await self.record_export(job_id, finished)
            return
        if row['cancel_requested']:
            finished = await finish('cancelled', cleanup_confirmed=True)
            await self.record_export(job_id, finished)
            return
        try:
            await self.service.start_hosted_job(row['spec'], run_id=job_id, max_model_calls=row['max_model_calls'])
            execution = self.service.tasks[job_id]
            monitor = asyncio.create_task(self._heartbeat(job_id, execution))
            try:
                await execution
            finally:
                monitor.cancel()
                await asyncio.gather(monitor, return_exceptions=True)
            state = self.service.get(job_id)
            cleanup = bool(state['cleanup_confirmed'])
            status = state['status'] if cleanup else 'recovery_required'
            finished = await finish(status, cleanup_confirmed=cleanup,
                                    error_code='run_failed' if status == 'failed' else None)
            await self.record_export(job_id, finished)
        except Exception as exc:
            # A failed readiness check can end before a run exists. An acquired
            # local guard means ownership is uncertain and must block the queue.
            run_file = self.service.folder(job_id) / 'run.json'
            guard = self.service.active.is_file()
            uncertain = run_file.is_file() or guard
            finished = await finish('recovery_required' if uncertain else 'failed',
                                    cleanup_confirmed=not uncertain, error_code=type(exc).__name__[:100])
            await self.record_export(job_id, finished)

    async def run(self, *, once=False):
        await self.store.migrate()
        await self.store.recover_expired()
        await self.announce(refresh=True)
        last_check = asyncio.get_running_loop().time()
        try:
            while not self.stop.is_set():
                tick = asyncio.get_running_loop().time()
                await self.announce(refresh=tick - last_check > 30)
                if tick - last_check > 30:
                    last_check = tick
                row = await self.store.claim(self.identity)
                if row is None:
                    if once:
                        return
                    try:
                        await asyncio.wait_for(self.stop.wait(), timeout=2)
                    except asyncio.TimeoutError:
                        pass
                    continue
                await self.execute(row)
                if once:
                    return
        finally:
            await self.service.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--once', action='store_true', help='Claim at most one queued or recovery job')
    args = parser.parse_args()
    if os.getenv('LAB_DEPLOYMENT_MODE') not in {'hosted', 'local-simulation'}:
        parser.error('Choose LAB_DEPLOYMENT_MODE=hosted or local-simulation')
    worker = ExecutionWorker(JobStore())
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    for name in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(name, worker.stop.set)
    try:
        loop.run_until_complete(worker.run(once=args.once))
    finally:
        loop.close()


if __name__ == '__main__':
    main()
