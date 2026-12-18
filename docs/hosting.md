# Hosted foundation and laptop operation

The hosted foundation supplies the deployment inputs for v0.4 **Simulate a
Session**. The browser route and hosting acceptance are described in the
[v0.4 handoff](hosted-handoff.md#v04-browser-simulation-handoff). The curated
recordings remain historical execution evidence.
The hosting team owns Kubernetes integration; this repository supplies images,
configuration and service contracts, not Helm charts or cluster credentials.

## Local development stays available

The existing `uv sync --locked`, `npm --prefix web ci` and
`npm --prefix web run dev` commands retain their local Python stdio transport.
No PostgreSQL service, company SSO or Kubernetes cluster is required to inspect
the guide locally. Live developer commands still require their explicit model
and execution prerequisites. Keep credentials and original datasets local.

## Native URL prefixes

Build the web application with `LAB_BASE_PATH` set to an empty string for root
hosting, or a prefix such as `/team/persona-simulation-lab`. It must have no
trailing slash. SvelteKit owns prefixed assets and routes; browser API requests
use the same native prefix. External evidence links are not rewritten.

The prefix is a **build parameter**, not an arbitrary runtime rewrite. Release
metadata distinguishes root and hosted web images from the same source commit.
Configure `HOST`, `PORT` and `ORIGIN` at runtime. For example, a public URL
`https://example.org/team/persona-simulation-lab/` uses that build prefix and
`ORIGIN=https://example.org`. Only configure forwarded-header support behind
trusted proxies that remove spoofed incoming headers; never disable CSRF checks
to compensate for an incorrect origin. See the
[Node adapter](https://svelte.dev/docs/kit/adapter-node) and
[native path configuration](https://svelte.dev/docs/kit/configuration#paths).
The installed Node adapter also accepts `PROTOCOL_HEADER`, `HOST_HEADER`,
`PORT_HEADER`, `ADDRESS_HEADER` and `XFF_DEPTH` at runtime. Set these only when
the ingress strips client-supplied versions and sets its own trusted values;
`ORIGIN` alone is sufficient for the reference deployment.

## Separate web and Python processes

The web image has no Python runtime, source datasets, inference credentials,
Docker socket or Kubernetes credentials. Set `LAB_BACKEND_URL` to the internal
Python service and mount the same high-entropy `LAB_BACKEND_TOKEN_FILE` into
both services. Hosted mode refuses local-worker fallback. The HTTP transport
preserves version-one request identities and bounds request sizes.

`GET /healthz` reports process liveness. The internal authenticated
`POST /internal/rpc` initially exposes only allowlisted guide and dataset reads;
unknown or mutating calls fail closed. Neither health nor guide inspection starts
models, downloads data, creates sandboxes or imports historical traces.

The [Compose reference](../deploy/compose.yaml) illustrates service separation.
Supply `SOURCE_REVISION` and a private backend token file; no secret defaults
are provided. Bind the browser surface to loopback for local review. Backend
ports remain internal. Configuration and execution services are extended in the
following delivery rounds; this initial transport is not live-job readiness.

Compose runs both services as `${LAB_UID:-1000}:${LAB_GID:-1000}`. For a local
token file readable only by its owner, set `LAB_UID` and `LAB_GID` to the
file owner's numeric IDs before starting Compose. Set `LAB_STATE_DIR` to a
persistent directory owned by the same UID, with mode 0700; Compose mounts it
for private run state. In a cluster, mount the service credential and state
volume so that the selected non-root UID or group can read and write them.
Do not make the token world-readable. A temporary local container test used a
0400 token owned by the caller and verified the prefixed guide and health URLs.
The sampled idle memory was 160.4 MiB for the backend and 20.21 MiB for the
web process; these are startup measurements, not live execution sizing.

## Mounted data and offline capability checks

Set `LAB_DATA_DIR`, `LAB_CACHE_DIR`, `LAB_RUN_DIR`, `LAB_ARTIFACT_DIR` and
`LAB_RECORDINGS_DIR` to absolute paths. The defaults preserve existing laptop
locations. Compose mounts source datasets and curated recording packs read-only,
and sends cache, run state and artifacts to the persistent private volume. The
recording mount contains only reviewed projections; private originals stay out
of the image. A new deployment must create its state directory with the chosen
UID/GID and restrictive permissions before startup. The web process receives
only a service credential; model credentials belong to the execution boundary.

Run `uv run python scripts/prepare_datasets.py --source hf` and `--source ngc`
against mounted data before enabling execution. Validation is noninteractive:
the HF audit must match the pinned revision, licence, local shard hashes and row
count; the NGC Extended source must match its pinned provenance and full trait
audit. An unavailable source produces a nonzero exit. To fetch a missing pinned
source, add `--download` to one explicit source; this never runs at application
startup and does not accept licence terms for the operator. The HF hashes are
locally recorded audit evidence, not a repository-signed upstream checksum.

`GET /readyz` inventories configured model roles, mounts and execution settings
without contacting a provider, container engine, dataset host or OpenShell.
It reports configuration, not a successful model or sandbox invocation.
`GET /healthz` is process liveness and stays usable when execution is absent.
Set each role's `LAB_<ROLE>_BASE_URL`, `LAB_<ROLE>_MODEL` and
`LAB_<ROLE>_API_KEY_FILE` separately for `ASSISTANT`, `USER`, `DESIGNER` and
`EVALUATION`; `JUDGE` and `SUMMARY` are additional support roles. Mounted secret
files take priority over corresponding environment values. The older shared
`LAB_PROXY_*` and `NIM_*` settings remain the laptop defaults. Runtime provider
errors redact secret-file values as well as environment credentials.

The [configuration example](../deploy/config.example.env) lists the hosted
settings without values tied to an actual deployment. Its URLs and image names
are examples only; passing readiness still requires real operator resources.

## Private v1 execution contract

The hosted worker is a third process. Only it receives model keys and registered
remote OpenShell CLI credentials. It uses the pinned main, Designer, local
Helix scoring and Platform/OpenShell Python environments in separate directories.
The remote OpenShell gateway must be registered in the mounted CLI state; the
advisor image must be published in a registry the gateway can pull and selected
by an immutable `@sha256:` reference. Readiness checks `sandbox list` through
that authenticated CLI, not a local Docker image or socket. No guide request
starts a sandbox or model. A new hosted retail job runs the real baseline,
Designer, advisor and Helix scoring; its historical routing comparisons,
durable Helix job and separate managed condition remain explicitly `not_run`.
The laptop's full workflow is unchanged.

The private API is on the **internal Python service**, never the public web
route. Every `/v1/jobs` request needs a platform-issued OIDC bearer token.
The service verifies its signature, key ID, issuer, audience and expiry against
the configured trusted key-set URL before deriving an owner from issuer and
subject. It ignores forwarded identity headers and rejects owner fields in the
body. Public lesson and dataset reads remain available if PostgreSQL, SSO or
OpenShell is down; private jobs then return an unavailable status. `/readyz`
reports database and worker capability without making inference calls.

`POST /v1/jobs` accepts exactly `request_key`, `spec` and `max_model_calls`.
The request key is an owner-scoped idempotency key; retrying it with different
inputs fails. The fixed scenario spec names `scenario_id`, `source`, `source_id`
and `original_sha256`. The server caps model calls at the lower of 120 and
`LAB_HOSTED_MAX_MODEL_CALLS`. Submissions require both
`LAB_ALLOW_DEVELOPER_JOBS=1` and the verified owner's hash in the private
`developers` allowlist. The hosted legacy browser routes stay disabled. V0.4
browser starts use the dedicated [live simulation contract](contracts.md#hosted-browser-simulation-contract).
Owners can use `GET /v1/jobs`, `GET /v1/jobs/{id}`,
`GET /v1/jobs/{id}/result`, `GET /v1/jobs/{id}/artifacts`,
`GET /v1/jobs/{id}/artifacts/{artifact_id}` and
`POST /v1/jobs/{id}/cancel`. Other owners receive 404 even for known IDs.
The `operators` allowlist gates `POST /v1/jobs/{id}/recover`; its body must be
`{"old_worker_stopped":true}` after an operator has stopped the previous
worker. Recovery performs native cleanup and **never** repeats the invocation.

PostgreSQL owns queue and lease state. Only one job can run across replicas.
Expired leases become `recovery_required` and block subsequent queued jobs;
they are never reclaimed as executable work. Cancellation is durable before
the worker acts. A graceful worker stop cancels its current run and waits for
native cleanup; an ungraceful stop leaves evidence for explicit recovery.
The persistent private artifact mount stores actual run outputs. The database
stores owner hashes, request specs, status and leases, not source persona rows
or model credentials. Back up PostgreSQL and artifact storage together. The
worker creates the initial idempotent schema on startup; an application-service
database outage does not prevent public guide inspection.

The reference Compose file pins PostgreSQL 17.7 by digest and requires private
password, DSN, identity-list and model-secret mounts. Use the same numeric
owner for the shared state volume. Provision `developers` and `operators` as
newline-separated 64-character hashes of `SHA256(issuer + NUL + subject)`
from a **verified** platform identity; do not accept a browser-supplied subject.
Keep the signing key set and issuer under platform control. Rotate the mounted
service and model secret files through the deployment secret manager; never
commit them. No inference credentials enter the web image.

An isolated local build verified the worker's installed versions: UserSim
0.3.0, Fabric 0.6.1, Designer 0.10.0, local Helix 0.9.1, Platform Helix
0.10.0 and OpenShell 0.1.6. The review worker image occupies 4.52 GB on this
host. The H4 review worker idled at 170.6 MiB and 0.00% CPU against an empty
disposable PostgreSQL database with no model or gateway credentials. These are
image and idle measurements, not a live execution sizing guarantee; worker
memory, CPU, storage growth and model cost must be measured with the approved
remote smoke.

## Private results and optional operator telemetry

Every finished job stores its actual public replies, native tool results,
model-attempt usage, evaluation records, errors and cleanup receipt under the
private artifact root. `GET /v1/jobs/{id}/result` assembles those saved records
for the verified owner; `GET /v1/jobs/{id}/artifacts` lists bounded files and
`GET /v1/jobs/{id}/artifacts/{artifact_id}` opens one. An unrelated verified
identity gets 404 for each route, even if it knows a run ID or artifact ID.
The browser simulation has a separate page-scoped status and evidence contract.
The worker stores its final bounded evidence in `lab_jobs.live_evidence` and
keeps its detailed artifacts on the private run volume. The developer job
listing does not include these browser runs.

`LAB_OTLP_TRACES_URL` is optional and disabled when unset. When configured with
an HTTPS collector URL ending `/v1/traces`, the worker posts **one metadata-only
OTLP Protobuf span after a durable job result**. It contains the run ID,
scenario, status, recorded model-attempt count, available evaluation counts and
cleanup status. It contains no model prompt or reply, persona field, tool input
or output, owner identity, token or credential. Those details remain in the
owner-protected files. Set `LAB_OTLP_PROJECT` for the collector project and
mount `otlp-headers.json` as a private JSON header map in the worker's model
secret directory; use `{}` if the collector needs no header. A private CA can
be mounted at `LAB_OTLP_CA_FILE`. A failed export is recorded separately in
`observability-export.json` and never changes the job's actual result. There
is no automatic historical import or repeat of a completed run.

`LAB_PHOENIX_BASE_URL` identifies an operator-managed dashboard. Only an
allowlisted operator can read `GET /v1/observability`, which returns that URL
and whether OTLP is configured. This endpoint does not contact Phoenix or
start an import. Keep dashboard network access limited to operators until the
hosting team verifies Phoenix's own user-level access controls for private
traces. The historical local Phoenix import remains a separate explicit tool.

The worker's OTLP summary is **not** a model → tool → model trace. Use the
owner-authorized result and native Relay artifacts to investigate that sequence.
If the hosting team needs private content in a shared collector, design and
review a separate per-user access policy before enabling such export.

## Build and publication contract

The [GitLab pipeline](../.gitlab-ci.yml) replaces implicit Auto DevOps detection
with locked Python checks, frontend checks, browser tests and OCI image builds.
Its release job requires a Docker-capable CI runner with isolated DinD support
and the project's Container Registry. Application containers do not need that
permission. The release manifest records the complete source commit, image
digests and each web image's prefix. Deploy the digest, not a mutable tag.

`scripts/release_images.py` refuses a mismatched or dirty tracked checkout and
publishes only an explicitly selected registry namespace. Never put deployment
credentials in Git or build arguments. The registry login belongs to CI's
masked credentials; the images contain no inference secrets or original data.

Pipeline `88174325` used Auto DevOps. Read-only inspection on 17 December 2026
found that build job `588559152` and test job `588559153` never acquired execution:
both report stuck/timeout failure, long queue waits and **no job trace**. They do
not establish an application build or test failure. The hosting/project team
must supply an eligible runner before the replacement pipeline can be verified.
