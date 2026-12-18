# Hosted handoff for Evan's team

This is the application contract for the
[NVIDIA-hosted GitLab project](https://gitlab-master.nvidia.com/boonpingl/persona-simulation-lab/)
and [issue #1](https://gitlab-master.nvidia.com/boonpingl/persona-simulation-lab/-/issues/1).
The issue asks for complete live browser simulations. The three recorded
lessons already on `sa-gps` are fixed teaching evidence. Use a fresh case for
deployment acceptance. V0.4 is the new browser simulation milestone, and issue
#1 remains open until the hosted flow passes. No Helm chart, namespace, ingress
or cluster secret is supplied here.

## v0.4 browser simulation handoff

1. Ship commit-matched web, backend and worker images with the hosted base path
   set at build time. Build and approve the digest-pinned OpenShell advisor
   image from the same application source. The reviewed case assets ship in the
   application images. Mount the validated original Singapore dataset and fixed
   recordings read-only, and share private writable run storage between the
   backend and worker.
2. Provide PostgreSQL, the internal backend URL and the mounted backend service
   token. Configure `LAB_OIDC_ISSUER`, `LAB_OIDC_AUDIENCE` and
   `LAB_OIDC_JWKS_URL` for signed platform identities. The ingress must verify
   login and forward the signed token in the header chosen by
   `LAB_LIVE_IDENTITY_HEADER` on the web service (default `authorization`).
   Strip caller-supplied values before the ingress writes a dedicated identity
   header. The backend independently checks the token. Mount the operator
   allowlist for recovery.
3. Configure the remote OpenShell gateway, advisor image, role endpoints and
   mounted model secrets on the worker. Live readiness checks the advisor,
   learner, UserSim judge, UserSim summary and post-run evaluation roles. Enable
   `LAB_ENABLE_BROWSER_SIMULATION=1` on the backend when ready.
   The dedicated routes stay off by default. [Configuration example](../deploy/config.example.env)
4. Check two signed-in teammates. Each can submit independently, with the
   second waiting for the single active worker. Verify that neither can read or
   cancel the other's run and that refreshing or closing a page clears browser
   evidence access. The queued or running job may still finish. Operators can
   inspect its row and `live_evidence` in `lab_jobs` and its detailed files in
   the private run store. Confirm the report includes observed chat, probe
   outcome, tool or mock activity, scores, usage and cleanup.
5. When a previous worker has stopped and its job requires recovery, an operator
   can call `POST /v1/live/{job_id}/recover` on the internal backend with the
   existing platform token and `{"old_worker_stopped":true}`. Confirm cleanup
   before queued runs advance. Recovery does not rerun the learner or advisor.

### Update the reviewed case pack

Use the [Python generator](../scripts/generate_experiments.py) from a developer
checkout. Model calls in this workflow are explicit and happen offline from the
browser feature. The versioned starter pack is lab-authored and can be used
without preparing more cases. [Current case index](experiment-cases.md)

```bash
uv run --locked python scripts/generate_experiments.py generate \
  --brief .private/experiment-brief.md --output .private/experiment-draft.json
```

Review the draft JSON and its companion Markdown offline. Edit the case details,
verify any factual references and confirm that no private inputs would be
published. Approve explicitly and copy the approved pack into the deployment
source before rebuilding images.

```bash
uv run --locked python scripts/generate_experiments.py approve \
  --input .private/experiment-draft.json --output .private/experiment-approved.json
cp .private/experiment-approved.json src/learning_lab/assets/experiment-cases.json
uv run --locked python scripts/generate_experiments.py index --output docs/experiment-cases.md
```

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
17.7 serve live jobs. The existing [Compose reference](../deploy/compose.yaml)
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

## Inputs for the earlier developer execution interface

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

## Developer execution verification reference

The following earlier checks verify the developer job interface when its
execution dependencies are available. Hosted browser acceptance uses the
checklist above and a fresh simulation case.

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

Keep issue #1 open until the v0.4 browser flow is verified on `sa-gps`.
