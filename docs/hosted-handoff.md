# Hosted backend handoff for Evan's team

This is the application contract for Kubernetes integration in the
[NVIDIA-hosted GitLab project](https://gitlab-master.nvidia.com/boonpingl/persona-simulation-lab/).
The recorded guide
and datasets are readable without execution services. The complete browser
**Simulate a Session** workflow remains a v2.0 deliverable; issue #1 stays open.
No Helm chart, namespace, ingress or cluster secret is supplied here.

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
internal HTTP on 8081. The worker has no inbound HTTP port. PostgreSQL 17.7 is
the job/lease store. These four roles are shown in the
[Compose reference](../deploy/compose.yaml); Kubernetes wiring is owned by the
hosting team. `SOURCE_REVISION` must be the full source commit, not a branch
name. Use the [example configuration](../deploy/config.example.env) and the
[full deployment contract](hosting.md) for every setting.

## Required platform inputs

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

## Deployment verification, in order

1. Run `scripts/prepare_datasets.py` explicitly for HF and NGC Extended on the
   mounted data. Confirm the pinned revisions, row counts, licences and hashes.
   Startup must never download source data.
2. Confirm `GET /healthz` on the web and internal backend returns 200. Open a
   recorded lesson, dataset browse and Metadata view with the worker, database
   and Phoenix stopped; ordinary inspection must make zero inference or
   deployment requests.
3. Start PostgreSQL and one worker. Check internal `GET /readyz`: the database,
   trusted identity configuration, worker role flags, remote OpenShell gateway,
   approved digest-pinned image and dataset flags must be ready. A 503 is a
   capability result, not a reason to bypass checks.
4. With explicit operator authorization, use a verified platform token and the
   internal `POST /v1/jobs` contract for one bounded scenario at a time. Follow
   the status, actual result and artifact routes. Verify course-tool evidence,
   saved usage and evaluation, cancellation and cleanup. Test two identities:
   one must receive 404 for the other's job and artifacts.
5. Kill a disposable worker during a controlled test. An expired lease must
   hold the queue in `recovery_required`. Stop the old worker, then use the
   owner/operator recovery route with `{"old_worker_stopped":true}`. Confirm
   native absence and no replayed model calls before unblocking later jobs.
6. If OTLP is configured, inspect the single metadata-only job summary in the
   operator collector. Confirm its receipt, privacy filtering and that Phoenix
   access requires the operator network/identity boundary.

Measure worker CPU, memory, storage growth and model costs during the approved
remote smoke. The local pre-execution image and idle measurements are a sizing
floor, not a live workload guarantee. Hosted retail currently executes the real
baseline, Designer and local Helix scoring; separate routing, durable job and
Helix-managed condition remain `not_run` in a new hosted job. The recorded
historical retail comparison still exists for teaching and must not be
presented as a fresh hosted result.

Keep issue #1 open until the v2.0 browser can configure, approve, queue, start,
monitor and cancel a simulation and inspect its own actual results.
