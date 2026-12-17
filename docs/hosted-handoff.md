# Hosted handoff for Evan's team

This is the application contract for the
[NVIDIA-hosted GitLab project](https://gitlab-master.nvidia.com/boonpingl/persona-simulation-lab/)
and [issue #1](https://gitlab-master.nvidia.com/boonpingl/persona-simulation-lab/-/issues/1).
The issue asks for complete live browser simulations. Evan reports that the
three recorded lessons already work on `sa-gps`; they are fixed teaching
evidence and must not be rerun as deployment smoke tests. The immediate handoff
is the recorded guide and its portable build. The complete browser **Simulate a
Session** workflow remains a v2.0 deliverable, so issue #1 stays open. No Helm
chart, namespace, ingress or cluster secret is supplied here.

## Images and release evidence

The [GitLab release job](../.gitlab-ci.yml) builds `web-local`, `web-hosted`,
`backend` and `worker` from one full `dev` commit. Its
`artifacts/release/release-manifest.json` contains each registry image's immutable
`@sha256:` digest and the web image's SvelteKit base path. Deploy these digests
as one set. The prefix is compiled into the hosted web image; runtime rewriting
of its generated JavaScript is unsupported. A Docker-capable eligible GitLab
runner and registry access are required to produce that manifest. Until the
release job succeeds and its digests are verified, local review image IDs are
build evidence only and **not deployable registry digests**.

The web image serves the guide on port 8080. The Python application API serves
internal HTTP on 8081. Those two services serve recorded lessons; dataset
browsing also needs the original datasets mounted. The worker and PostgreSQL
17.7 serve future live jobs. The existing [Compose reference](../deploy/compose.yaml)
describes the **full** stack and requires its live-execution configuration; it
is not a recorded-only startup command. Kubernetes wiring is owned by the
hosting team. `SOURCE_REVISION` must be the full source commit, not a branch
name. Use the [example configuration](../deploy/config.example.env) and the
[full deployment contract](hosting.md) when enabling those services.

## Recorded-guide handoff now

Publish a commit-linked hosted web image and backend image from the same
source revision. Configure the native URL prefix, public origin and internal
backend URL; mount the shared backend service token in both services. Mount
curated `recordings/` read-only and provide a writable private cache/state
directory for the backend. To enable **Explore profiles**, separately mount
validated HF and Singapore NGC Extended originals read-only. Issue #1 reports
that those originals were not installed on `sa-gps` at issue creation; the
working recorded pages do not establish dataset-browse readiness.

The recorded guide does not need the execution worker, PostgreSQL, platform
SSO, model credentials, remote OpenShell or Phoenix. Keep browser execution
writes disabled. `GET /healthz` checks that a process is serving; `GET /readyz`
may return 503 for missing live capabilities and is not the recorded-guide
health gate. The current hosted page and the three recordings reported in
issue #1 are useful partial progress, not proof of a registry release or live
simulation.

For this handoff, verify the hosted URL and all three recorded lessons, their
Metadata/evidence links, and profile browsing once the originals are mounted.
Confirm that ordinary browser inspection creates no inference, deployment or
job requests. Preserve the recordings and their manifest hashes; do not start
jobs from the three fixed packs. Company CI checks now reach enabled instance
runners using `os/linux` and `type/docker` tags. The release job remains manual;
its Docker-in-Docker support and registry-pullable digests are still unverified.
The existing local image IDs are not pullable registry artifacts.

## Inputs for deferred live execution

Mount curated `recordings/` and both validated source datasets read-only.
Provision a private writable filesystem shared by backend and worker for
`LAB_CACHE_DIR`, `LAB_RUN_DIR` and `LAB_ARTIFACT_DIR`; back it up together with
PostgreSQL. Keep the state volume at restrictive permissions for the configured
non-root UID/GID. The browser image receives neither dataset nor model keys.

Mount the backend service token in web and backend; mount the PostgreSQL DSN
in backend and worker. Configure the exact OIDC issuer, audience and trusted
HTTPS JWKS URL. Put only verified issuer/subject-derived owner hashes in the
private `developers` and `operators` allowlists. Do not trust client-supplied
identity headers. Enable `LAB_ALLOW_DEVELOPER_JOBS=1` only for an approved
bounded backend smoke. Give model endpoint, model name and secret file separately
for assistant, simulated user, judge, summary, Designer and evaluation roles.
The worker alone receives those secrets and the registered remote OpenShell CLI
state. Its approved advisor image must be pullable by the gateway and pinned to
`@sha256:`. No host Docker socket is needed by the runtime containers.

Optional `LAB_OTLP_TRACES_URL`, `LAB_OTLP_PROJECT`, private header/CA files and
`LAB_PHOENIX_BASE_URL` control operational telemetry. Phoenix stays operator
only; a configured URL never starts an import or simulation. Actual private
model/tool content remains in the owner-protected artifact volume.

## Deferred live-execution verification

The following checks apply only when a future live workflow is approved and
the platform supplies its execution dependencies. They are not required to
hand off or inspect the three recorded scenarios. Any live test needs a
separately chosen test case and explicit operator authorization; it must not
replay the fixed teaching recordings.

1. Run `scripts/prepare_datasets.py` explicitly for HF and NGC Extended on the
   mounted data. Confirm the pinned revisions, row counts, licences and hashes.
   Startup must never download source data.
2. Start PostgreSQL and one worker. Check internal `GET /readyz`: the database,
   trusted identity configuration, worker role flags, remote OpenShell gateway,
   approved digest-pinned image and dataset flags must be ready. A 503 is a
   capability result, not a reason to bypass checks.
3. With explicit operator authorization, use a verified platform token and the
   internal `POST /v1/jobs` contract for one bounded new test at a time. Follow
   the status, actual result and artifact routes. Verify course-tool evidence,
   saved usage and evaluation, cancellation and cleanup. Test two identities:
   one must receive 404 for the other's job and artifacts.
4. Kill a disposable worker during a controlled test. An expired lease must
   hold the queue in `recovery_required`. Stop the old worker, then use the
   owner/operator recovery route with `{"old_worker_stopped":true}`. Confirm
   native absence and no replayed model calls before unblocking later jobs.
5. If OTLP is configured, inspect the single metadata-only job summary in the
   operator collector. Confirm its receipt, privacy filtering and that Phoenix
   access requires the operator network/identity boundary.

Measure worker CPU, memory, storage growth and model costs during a separately
approved future live test. The local pre-execution image and idle measurements
are a sizing floor, not a live workload guarantee. The hosted retail backend
code supports baseline, Designer and local Helix scoring, but no new hosted job
has verified that path. Separate routing, durable job and Helix-managed
condition remain `not_run` in a new hosted job. The recorded
historical retail comparison still exists for teaching and must not be
presented as a fresh hosted result.

Keep issue #1 open until the v2.0 browser can configure, approve, queue, start,
monitor and cancel a simulation and inspect its own actual results.
