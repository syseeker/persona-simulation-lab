"""PostgreSQL-backed private jobs with a conservative, globally serial queue."""
from __future__ import annotations

import asyncio
from datetime import datetime
import json
import uuid

import psycopg
from psycopg.rows import dict_row

from learning_lab.journey import JourneySpec
from learning_lab.settings import credential


SCHEMA = """
CREATE TABLE IF NOT EXISTS lab_jobs (
    id uuid PRIMARY KEY,
    owner_id char(64) NOT NULL,
    request_key varchar(80) NOT NULL,
    scenario_id varchar(32) NOT NULL,
    spec jsonb NOT NULL,
    max_model_calls integer NOT NULL CHECK (max_model_calls BETWEEN 1 AND 120),
    status varchar(32) NOT NULL,
    cancel_requested boolean NOT NULL DEFAULT false,
    lease_owner uuid,
    lease_until timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    started_at timestamptz,
    ended_at timestamptz,
    error_code varchar(100),
    cleanup_confirmed boolean,
    UNIQUE(owner_id, request_key)
);
CREATE INDEX IF NOT EXISTS lab_jobs_queue ON lab_jobs(status, created_at, id);
ALTER TABLE lab_jobs ADD COLUMN IF NOT EXISTS live_evidence jsonb;
CREATE TABLE IF NOT EXISTS lab_worker_state (
    id uuid PRIMARY KEY,
    seen_at timestamptz NOT NULL DEFAULT now(),
    report jsonb NOT NULL
);
"""


def utc(value):
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value) if isinstance(value, uuid.UUID) else value


def public(row: dict) -> dict:
    return {key: utc(row.get(key)) for key in ('id', 'scenario_id', 'status', 'cancel_requested',
            'created_at', 'started_at', 'ended_at', 'error_code', 'cleanup_confirmed', 'max_model_calls')}


class LiveJobPending(ValueError):
    """One account already owns an unfinished browser simulation."""


class JobStore:
    def __init__(self, dsn: str | None = None):
        self.dsn = dsn or credential('LAB_POSTGRES_DSN')
        if not self.dsn:
            raise ValueError('Mount LAB_POSTGRES_DSN_FILE before enabling hosted jobs')

    async def connect(self):
        return await psycopg.AsyncConnection.connect(self.dsn, row_factory=dict_row, connect_timeout=5)

    async def migrate(self):
        async with await self.connect() as conn:
            await conn.execute(SCHEMA)

    async def probe(self):
        async with await self.connect() as conn:
            await conn.execute('SELECT 1 FROM lab_jobs LIMIT 1')

    async def announce(self, worker_id: str, report: dict):
        async with await self.connect() as conn:
            await conn.execute("""INSERT INTO lab_worker_state(id, report) VALUES (%s, %s)
                ON CONFLICT(id) DO UPDATE SET report=excluded.report, seen_at=now()""",
                (worker_id, json.dumps(report)))

    async def worker_snapshot(self):
        async with await self.connect() as conn:
            result = await conn.execute("""SELECT report FROM lab_worker_state
                WHERE seen_at > now()-interval '20 seconds' ORDER BY seen_at DESC LIMIT 1""")
            row = await result.fetchone()
            return row['report'] if row else None

    async def submit(self, owner: str, request_key: str, spec: dict, max_calls: int):
        if not isinstance(request_key, str) or not 1 <= len(request_key) <= 80:
            raise ValueError('A bounded idempotency key is required')
        if not isinstance(max_calls, int) or not 1 <= max_calls <= 120:
            raise ValueError('Choose a model-call budget between 1 and 120')
        validated = JourneySpec.model_validate(spec).model_dump()
        identity = str(uuid.uuid4())
        async with await self.connect() as conn:
            async with conn.transaction():
                result = await conn.execute(
                    """INSERT INTO lab_jobs(id, owner_id, request_key, scenario_id, spec,
                           max_model_calls, status) VALUES (%s, %s, %s, %s, %s, %s, 'queued')
                           ON CONFLICT(owner_id, request_key) DO NOTHING RETURNING *""",
                    (identity, owner, request_key, validated['scenario_id'], json.dumps(validated), max_calls))
                row = await result.fetchone()
                if row is None:
                    result = await conn.execute('SELECT * FROM lab_jobs WHERE owner_id=%s AND request_key=%s',
                                                (owner, request_key))
                    row = await result.fetchone()
                    if row['spec'] != validated or row['max_model_calls'] != max_calls:
                        raise ValueError('The idempotency key already belongs to a different request')
                return public(row)

    async def get(self, owner: str, job_id: str):
        identity = str(uuid.UUID(job_id))
        async with await self.connect() as conn:
            result = await conn.execute('SELECT * FROM lab_jobs WHERE id=%s AND owner_id=%s', (identity, owner))
            return await result.fetchone()

    async def submit_live(self, owner: str, request_key: str, request: dict, max_calls: int, prepare):
        """Draw and lock a case once for this click, even when the HTTP response is lost."""
        async with await self.connect() as conn, conn.transaction():
            await conn.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))', (owner,))
            existing = await conn.execute('SELECT * FROM lab_jobs WHERE owner_id=%s AND request_key=%s',
                                          (owner, request_key))
            row = await existing.fetchone()
            if row is not None:
                if (row['scenario_id'] != 'live' or row['spec'].get('request') != request
                        or row['max_model_calls'] != max_calls):
                    raise ValueError('This click already belongs to a different request')
                return row
            pending = await conn.execute("""SELECT 1 FROM lab_jobs WHERE owner_id=%s AND scenario_id='live'
                AND status IN ('queued','running','recovering','recovery_pending','recovery_required') LIMIT 1""",
                (owner,))
            if await pending.fetchone():
                raise LiveJobPending('This account already has a queued or active simulation')
            spec = await asyncio.to_thread(prepare)
            result = await conn.execute("""INSERT INTO lab_jobs(id, owner_id, request_key, scenario_id, spec,
                max_model_calls, status) VALUES (%s, %s, %s, 'live', %s, %s, 'queued') RETURNING *""",
                (str(uuid.uuid4()), owner, request_key, json.dumps({**spec, 'request': request}), max_calls))
            return await result.fetchone()

    async def list(self, owner: str):
        async with await self.connect() as conn:
            result = await conn.execute("SELECT * FROM lab_jobs WHERE owner_id=%s AND scenario_id <> 'live' ORDER BY created_at DESC LIMIT 50",
                                        (owner,))
            return [public(row) for row in await result.fetchall()]

    async def cancel(self, owner: str, job_id: str):
        identity = str(uuid.UUID(job_id))
        async with await self.connect() as conn:
            result = await conn.execute(
                """UPDATE lab_jobs SET cancel_requested=true,
                   status=CASE WHEN status='queued' THEN 'cancelled' ELSE status END,
                   ended_at=CASE WHEN status='queued' THEN now() ELSE ended_at END,
                   cleanup_confirmed=CASE WHEN status='queued' AND scenario_id='live' THEN true ELSE cleanup_confirmed END
                   WHERE id=%s AND owner_id=%s AND status IN ('queued','running') RETURNING *""",
                (identity, owner))
            row = await result.fetchone()
            return public(row) if row else None

    async def request_recovery(self, owner: str, job_id: str):
        identity = str(uuid.UUID(job_id))
        async with await self.connect() as conn:
            result = await conn.execute(
                """UPDATE lab_jobs SET status='recovery_pending' WHERE id=%s AND owner_id=%s
                   AND status='recovery_required' RETURNING *""", (identity, owner))
            row = await result.fetchone()
            return public(row) if row else None

    async def request_live_recovery(self, job_id: str):
        identity = str(uuid.UUID(job_id))
        async with await self.connect() as conn:
            result = await conn.execute("""UPDATE lab_jobs SET status='recovery_pending',
                cancel_requested=true WHERE id=%s AND scenario_id='live' AND status='recovery_required' RETURNING *""",
                (identity,))
            row = await result.fetchone()
            return public(row) if row else None

    async def claim(self, worker_id: str, *, lease_seconds=30):
        async with await self.connect() as conn:
            async with conn.transaction():
                # All replicas must observe the same singleton decision.
                await conn.execute('SELECT pg_advisory_xact_lock(685177102)')
                await conn.execute("""UPDATE lab_jobs SET status='recovery_required', lease_owner=NULL,
                                   lease_until=NULL, error_code='worker_lease_expired'
                                   WHERE status IN ('running','recovering') AND lease_until < now()""")
                active = await conn.execute("""SELECT 1 FROM lab_jobs WHERE status IN
                    ('running','recovering','recovery_required') LIMIT 1""")
                if await active.fetchone():
                    return None
                recovery = await conn.execute("""SELECT * FROM lab_jobs WHERE status='recovery_pending'
                    ORDER BY created_at, id LIMIT 1 FOR UPDATE SKIP LOCKED""")
                row = await recovery.fetchone()
                if row:
                    result = await conn.execute("""UPDATE lab_jobs SET status='recovering', lease_owner=%s,
                        lease_until=now()+(%s || ' seconds')::interval WHERE id=%s RETURNING *""",
                        (worker_id, lease_seconds, row['id']))
                    return await result.fetchone()
                queued = await conn.execute("""SELECT * FROM lab_jobs WHERE status='queued'
                    ORDER BY created_at, id LIMIT 1 FOR UPDATE SKIP LOCKED""")
                row = await queued.fetchone()
                if not row:
                    return None
                result = await conn.execute("""UPDATE lab_jobs SET status='running', started_at=now(),
                    lease_owner=%s, lease_until=now()+(%s || ' seconds')::interval
                    WHERE id=%s RETURNING *""", (worker_id, lease_seconds, row['id']))
                return await result.fetchone()

    async def heartbeat(self, worker_id: str, job_id: str, *, lease_seconds=30):
        async with await self.connect() as conn:
            result = await conn.execute("""UPDATE lab_jobs SET lease_until=now()+(%s || ' seconds')::interval
                WHERE id=%s AND lease_owner=%s AND status IN ('running','recovering') RETURNING *""",
                (lease_seconds, job_id, worker_id))
            return await result.fetchone()

    async def finish(self, worker_id: str, job_id: str, status: str, *, cleanup_confirmed: bool,
                     error_code: str | None = None, live_evidence: dict | None = None):
        if status not in {'completed', 'failed', 'cancelled', 'interrupted', 'recovery_required'}:
            raise ValueError('Unknown terminal job state')
        async with await self.connect() as conn:
            result = await conn.execute("""UPDATE lab_jobs SET status=%s, ended_at=now(),
                cleanup_confirmed=%s, error_code=%s, lease_owner=NULL, lease_until=NULL,
                live_evidence=COALESCE(%s::jsonb, live_evidence)
                WHERE id=%s AND lease_owner=%s AND status IN ('running','recovering') RETURNING *""",
                (status, cleanup_confirmed, error_code, json.dumps(live_evidence) if live_evidence is not None else None,
                 job_id, worker_id))
            return await result.fetchone()

    async def recover_expired(self):
        async with await self.connect() as conn:
            result = await conn.execute("""UPDATE lab_jobs SET status='recovery_required',
                lease_owner=NULL, lease_until=NULL, error_code='worker_lease_expired'
                WHERE status IN ('running','recovering') AND lease_until < now() RETURNING id""")
            return len(await result.fetchall())
