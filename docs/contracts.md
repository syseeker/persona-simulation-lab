# Application Contracts

The repository-hosted guide adds the strict journey contract below while retaining existing service APIs. Three-preset metadata does not replace the retained backend story enum. All three presets execute through the guide's shared service. Retail learning adds separately identified comparison and managed conditions; their failures do not disappear when the baseline passes. See the [current plan](../PLAN.md), [retail integration](retail-integration.md) and [frozen v0.2 record](history/v0.2/INDEX.md).

## Hosted browser simulation contract

`GET /api/live/capabilities` reports whether the hosted worker is available.
`POST /api/live/start` accepts `mode` (`free-flow`, `random-case` or
`related-case`), `query`, `source`, `source_id`, `original_sha256`, `max_turns`
(an integer from 1 to 10, default 3), and a UUID `request_key`. The server
resolves the case only on submission. Random and related selection sample the
approved pack without inference, with an explicit error when a related search
finds no case. The request cannot supply a case, tool policy, owner or model
credentials. Repeating the request with the same key and inputs retrieves the
same start receipt. Each owner can have one queued or active browser run.

The SvelteKit proxy requires a matching origin for browser POST actions, then
uses the mounted service credential and the ingress-supplied signed identity
token for the internal backend call. The backend verifies platform issuer,
audience, signature and expiry. `LAB_ENABLE_BROWSER_SIMULATION=1` opens this
specific route. The original hosted preset execution routes keep their existing
restriction. [Browser proxy](../web/src/routes/api/live/%5Baction%5D/+server.ts)

The start receipt contains a run ID and a page-only session key. `POST` actions
`status`, `cancel` and `artifact` require that pair and the same verified owner.
An artifact request additionally carries an opaque `artifact_id`. The API has
no live-job list or browser recovery action. The browser keeps the receipt only
in memory. Closing or reloading the page clears access, and the worker can
finish the job independently. An unavailable or mismatched run proof cannot
authorize a read or cancellation. Responses disable caching. [Internal live routes](../src/learning_lab/hosted/live_http.py)

PostgreSQL preserves each job, the selected case and the final bounded evidence
projection in `lab_jobs.live_evidence`. The worker streams capture to the
private filesystem during execution and writes its report and cleanup outcome
before finalizing the job. If a worker stops without confirmed cleanup, an
operator can verify the former worker is stopped and request recovery through
`POST /v1/live/{job_id}/recover` with an approved operator identity and
`{"old_worker_stopped":true}`. Recovery cleans that run and never replays its
conversation. [Hosting inputs and verification](hosted-handoff.md#v04-browser-simulation-handoff)

## Integration Guide journey contract

`JourneyService` uses schema `citizen-journey/v1` and versioned, read-only preset metadata. `/api/journey/[action]` delegates through a persistent **`--guide-only`** worker without initializing legacy recovery. CLI `guide` commands and developer MCP `lab_guide` use this same service. The advisor's three read-only course tools never expose it.

GET actions are `presets`, `readiness`, `list`, `get`, `trace`, `source`, `artifacts`, `artifact`, `lesson`, `demo-persona` and `metadata`. Queries reject unknown/repeated fields and values above 200 characters. POST actions are `sample`, `start`, `cancel` and `recover`; bodies are bounded at 16,000 characters, must be objects, cannot override `action` and reject a mismatching Origin. Responses disable caching. Reads do not initialize native execution or infer.

`start` accepts only `spec` with `scenario_id: photography|boardgames|dreamjob`, source (`ngc` or `hf-profile-only`), selected source ID and original SHA-256. It resolves and revalidates the original, then creates fresh run/condition/episode IDs. Extra harness, routing, execution or budget fields are rejected. Photography fixes one public turn and Fabric/Deep Agents; board games fixes two turns and Fabric/Hermes with native Guardrails. Both use fixed LiteLLM, standalone OpenShell, 120 calls, 1,024 output tokens and four advisor tool rounds. Designer, Switchyard and Helix are omitted from those two presets. Retail adds its separately bounded generation, comparison, evaluation and managed conditions. Board-games constraints retain only the original publicly stated goal across the follow-up; private preferences are discarded. Native Guardrails errors fail closed, and its separate probe must retain a native decision. Exact private UserSim input stays local and is not an allowlisted browser log.

The simulator receives the locked profile plus authored situation. The advisor receives only its latest public message and constraints extracted from that message, never the private preamble/preferences. One native Fabric runtime/thread persists through the condition. Native exec carries the in-sandbox model bridge to the host budget gateway, keeping provider keys outside the agent image. Image source hashes are verified before model admission.

Retail checks for missing decision constraints before agent dispatch and can return an application-only clarification without a Fabric invocation. Agent-dispatched turns additionally validate application delivery after capturing the unchanged native proposal. The source-only renderer uses attributable successful tool facts and enforces 180 words. Only a response that passes native output Guardrails becomes a confirmed delivery. The next actual request carries the previous confirmed response as `APPLICATION_DELIVERY_RECORD`; it contains no future/private learner data. Native model proposals, application-delivered content and their evaluation scope remain distinct. Effective settings and validation/delivery receipts are captured separately; unpresented proposal text stays private. In managed retail the source boundary uses tools from the exact fresh Helix session at the host caller. The [selected demos and capture manifests](configuration-evidence-inventory.md#current-demos-and-location-keys) establish the reviewed executions; historical recordings keep their original behaviour. See the [retail contract](retail-integration.md).

Output lives under ignored `runs/journeys/RUN_ID/`; its episode subdirectory retains native evidence. A cross-process file lease plus persisted guard prevents a second condition and preserves unresolved ownership. Navigation never cancels a workload. Explicit cancellation awaits native creation, retains partial output and attempts exact-condition cleanup. Ambiguous creation/failed cleanup retains the guard. Recovery refuses another live owner and checks ownership labels/native identity. No global sandbox deletion or implicit recovery is available.

`trace` projects saved public conversation, source lock, situation, checks, native Relay scopes/tools and gateway ledger. Native uint64 revisions become decimal strings only at the JavaScript boundary. Simulator stop judges stay distinct from response evaluation. Gateway and native span identities are not silently joined; an unknown saved request stays missing. Stage animation is explanatory unless a selected saved request supplies attributable boundaries.

`source` accepts allowlisted component/module identifiers, never a path. It returns the current working-tree excerpt, relative file/symbol/hash, configured-or-origin GitHub repository and committed reference. Unpublished files explicitly lack a resolving code URL. Run source revision/hashes remain separate. `artifact` requires a discovered, run-scoped opaque ID; same-named files in different runs have different IDs. Reads reject traversal and symlink escape, redact credentials, bound previews at 1 MiB and retain original-file checksums. Private-run log URLs are local/application-relative; fixed published recordings use the contract below. Missing logs stay unavailable.

**Fixed recording publication:** the later user request adds manifest-verified sanitized packs under `recordings/`. They take precedence over same-ID private runs and work without `runs/`. Their external log links target the pack's committed GitHub files; in-app previews use the same opaque-ID API. A pack cannot be cancelled/recovered as a workload. Raw private log linking retains its existing behavior; future live-log changes are deferred. Projections omit private inputs/prompts, secrets and process ownership while preserving native identities/statuses and original artifact checksums. Missing/corrupt packs fail explicitly. See the [recording index](../recordings/README.md).

### Read-only scenario review

`lesson?scenario_id=photography|boardgames|dreamjob` returns `citizen-lessons/v1`: curated recording state, trace, interpreted-context inputs, exact operation source links and matching artifact links. The scenario allowlist supplies one demo ID; requests cannot choose a run/path. Missing/corrupt evidence never falls back. Planned scenarios return no trace or artifacts. The UI does not call history, readiness or execution endpoints during playback.

`demo-persona?scenario_id=...` resolves the curated lock against the installed distribution and revision, verifies the entire original row’s canonical hash and returns selected human-readable original fields. A missing source, changed revision or absent hash returns unavailable; no sampling or replacement occurs. An optional ignored hash-to-ID cache is only a hint and is reverified; it stores no row values. The browser preference schema stores stable navigation/layout IDs, never original profile data.

`recordings/guide-context/SCENARIO/RUN/` contains allowlisted offline projections of the same terminal native run. Its manifest binds every file hash to the unchanged original recording manifest. The reader rejects symlinks, unsafe names, changed bytes and a mismatching scenario/run. New configuration, lifecycle, UserSim setup/outcome and normalized-result projections exclude private source rows, simulator prompts, provider credentials and reasoning. These are additional projections, not new execution or changed historical results.

Retail original-answer review adds a separately hash-bound supplement under
`recordings/model-reply-review/SCENARIO/RUN/`. The lesson response exposes its
reviewed final model answers by exact condition and public turn, alongside the
historical application-delivered text and an offline review of applicable content
criteria. The browser never reads raw `runs/` paths or model prompts. Turn 2
remains application-generated; UserSim's later messages and original quality
judgments still refer to the historical delivered conversation. Original-answer
review neither rewrites that history nor reassigns its Helix scores. The old
replacement-text score is removed from the UI at the user's request.
The existing response schema and CLI/worker protocol versions are unchanged.

The diagram levels share stable component/operation IDs, but each lesson, conceptual block/action and technical library/operation owns its authored explanation. Selecting an operation preserves lesson position and the exact clicked title; no parent lesson facts or generic checklist are copied into every destination. Calling-code, configuration and result links are embedded where their purpose is explained. Architecture links belong to library pages. No generic source file substitutes for missing configuration or an unimplemented integration. Source metadata distinguishes committed bytes matching the recording, changed bytes and uncaptured references; opening a link never changes workload ownership.

`metadata?scenario_id=photography|boardgames|dreamjob` accepts only the selected scenario, never a run/path supplied by the caller. It returns `citizen-guide-metadata/v1` with the canonical `run_id`, availability notice, condition identities and registry-backed rows. Rows carry requirement/module/lesson IDs, expected filenames, availability, privacy, condition purpose/status and artifact descriptors. The six UI columns are **Module · Steps · YAML/JSON file · Status · Location · Apply to scenario**. Scenario/condition filters and module/file/status search operate on this response without executing a library.

The resolver reads only `recordings/captures/SCENARIO/RUN/manifest.json`, verifies its selected scenario/run, safe non-symlink nested file paths, hashes, condition namespaces and private-source/public-projection bindings. Public URLs require exact committed bytes; uncommitted files have no GitHub link. Private descriptors retain opaque identities/hashes and no host path or URL. Missing old-pack inventories return unavailable registry rows, with private availability unknown; they do not inspect raw runs or substitute another pack. A captured error can exist while execution failed, and a projection is not a complete runnable configuration.

Inline requirement references and Metadata consume this same response. Explicit condition references cannot fall back to baseline; the two run-owned Switchyard configuration/comparison summaries are separately identified aggregates. Multi-file references open Metadata at the matching requirement/condition. Native requests/results use explicit public-turn and invocation-sequence identities, so a confirmed application-only reply is not assigned a fabricated Fabric result. Playback, Metadata filtering and all teaching inspection make zero inference/deployment calls.

## Browser, worker and shared services

SvelteKit routes under `/api` map to the version-1 worker envelope `{version, id, method, params}`. Replies correlate the same ID with `result` or a bounded `error`. Worker messages are limited to 1 MiB; web request bodies to 64 KiB. Pydantic request models reject unknown fields. Stdout contains protocol messages; diagnostics go to local stderr/artifacts.

Read endpoints include `status`, `catalogue`, `runs?mode=live|demo`, `run?id=...`, `trace?run_id=...&episode_id=...`, `stories`, `sources`, `source?id=...`, `evidence`, `artifact`, `datasets`, `workbench-job?job_id=...`, `workbench-history` and `profiles`. Evidence/artifact requests bind run and optional episode IDs; an artifact ID is an opaque discovered identifier, not a filesystem path.

POST endpoints include `chat`, `runs`, `cancel`, `evaluate`, `dataset-browse`, `persona-sample`, `persona-lock`, `workbench`, `workbench-cancel` and `platform`. These delegate to shared services; runtime course tools remain a separate, read-only MCP surface. Inspect [actual worker dispatch](../src/learning_lab/worker.py) for canonical operation names.

## CLI and developer MCP

The CLI exposes `stories`, `datasets`, `personas browse|sample`, `evidence`, `artifact`, `source`, `workbench preview|start|job|cancel` and `platform status|action|job|conversation`, alongside the existing advisor/simulation/evaluation commands. JSON specifications use the same strict service models. Generation/Platform commands wait for their own job's terminal state; inspecting a saved job makes no inference calls.

`learning-lab platform conversation DEPLOYMENT --messages '["Find photography", "Any evening option?"]' --preferences '{"goal":"photography","budget_sgd":50,"days":[5]}'` owns one trusted session, awaits each bounded invocation and closes the session even after failure. These preferences match the native OpenShell teaching preset. Use this command or the long-lived UI/developer MCP service for a conversation; separate `platform action` processes cannot continue another process's trusted session.

`learning-lab-developer-mcp` starts a host-only FastMCP server with its own service lifecycle. It exposes developer orchestration/inspection, separate from the three course tools available to advisor runtimes. Starting another process does not acquire cancellation authority over a job owned by the running web worker; the UI or owning service must cancel it.

## Stories, sessions and conditions

Run requests preserve demo/live mode and direct/Relay/Fabric execution, and add a named story, locked source IDs, optional sampling seed, Deep Agents/Hermes harness, fixed/Switchyard model route, saved overlay/generated-data job references and comparison provenance. One to ten profiles and up to three public conversation turns are supported. Hermes requires Fabric. Generated-profile selection requires an explicit saved Designer job; source labels must identify generated data.

Stories are photography, baking, board games or the selected profile's goal. A comparison records its parent and reason, retains the source/story/locked IDs/seed and generated job, checks the frozen catalogue and original profile hashes, and uses fresh target memory and trajectory IDs linked by `pair_input_id`. Explicit comparison changes may select a harness, route, strategy, budget or approved scenario overlay.

An explicitly selected saved Designer scenario binds its typed learning goal and budget to the target's trusted `Preferences`, with `scenario_binding` labelled hypothetical in saved evidence. Its title may replace the named story. Availability remains narrative text; the application does not infer weekday constraints from that text. Added salary and favourite-brand columns remain context hypotheses and never become eligibility or tool policy.

Advisor chat has a three-turn cap. Startup, successful, failed and cancelled chat outcomes are retained under `runs/chats/<id>/chat.json` with `usage.json`; failure closes target memory. A saved failure is not replaced with a plausible reply.

Chat requests contain goal and optional explicit budget/day/area/prior-skill/category constraints, mode, runtime, harness, routing and session identity. Changing session configuration requires a new conversation. A model-visible request cannot relax trusted explicit constraints. A successfully completed transport/invocation is insufficient to declare the answer valid.

## Dataset and Designer interfaces

The original-data explorer accepts `hf-profile-only` or `ngc` for **Singapore NGC Extended only**. Queries contain offset/limit, source-field text search and optional age/area/occupation/education filters. Shared-service pages are bounded at 100 records. Source IDs are resolved against the chosen local distribution; callers cannot supply a filesystem path or arbitrary NGC resource.

The external guide uses a narrower server-only reader with three GET routes: `/api/local-datasets`, `/api/persona-options?source=…` and `/api/personas?source=…`. Its page limit is twenty (default ten); accepted filters are `search`, `age_min`, `age_max`, `planning_area`, `occupation` and `education_level`, with bounded `offset`/`limit`. `planning_area` maps to NGC's actual `district` column only within the shared adapter; the UI labels each source correctly. Options are source-wide location/education values and counts, not filtered counts. Unknown/repeated parameters, path/method injection, reversed ages and oversized limits fail before worker dispatch. POST is not exported. Responses disable caching. The persistent worker uses `--datasets-only`, allowing only `dataset_catalogue`, `persona_facets`, `browse_personas` and shutdown; it never initializes execution-state recovery. Filters/pages are read-only and make zero inference calls.

Sampling is without replacement over the filtered local corpus and returns the actual seed, exact rows, source IDs/revision, per-record hashes and a lock hash. Locking resolves one to twenty distinct source IDs. The simulation currently accepts a smaller per-run count. HF and NGC readiness are independent; missing Extended assets/behavioural fields fail clearly.

A workbench specification chooses `scenarios`, `columns` or `profiles`, source/selected IDs, a count (default five, up to twenty), optional sampling seed and up to eight custom fields. Each field has a safe name, type, description and applicable bounds/choices. Types are text, integer, decimal, boolean, enum and text list. Original and reserved provenance field names cannot be overwritten. No arbitrary code, executable expression or path is accepted.

Designer uses actual native structured columns in the isolated 0.10 environment. Requests freeze original JSON/hashes and source lineage. Results separate `profile`, `generated_fields`, optional `scenario`, generated identity and parent lineage. New profiles use a generated distribution and new UUID; an overlay retains the original profile. Independently validated saved results can become UserSim input without regenerating data.

Generation failures preserve artifacts and usage. In the separate workbench path, a recognised one-row SDK profiling failure can retain independently validated generated rows with an explicit profiling warning and unavailable statistics. It does not turn a failed generation/schema check into success or trigger a hidden retry.

The current retail-specific Designer runner instead normalizes undefined pandas Arrow output-token statistics to the SDK-supported missing numeric representation, serialized as JSON null. Native `DataDesigner.create` then completes its real profiling report. The compatibility receipt identifies the normalized statistics; generated rows and finite statistics are unchanged, generation is not replayed, and other profiling errors stop the job. Earlier failed reports are not rewritten.

## Matching, evidence and evaluation

The catalogue uses stable IDs, official URLs, capture dates, fee bounds, known extras, schedules and prerequisites. Missing facts are null. Matching enforces known budget/material/day/prerequisite/intake conflicts and rejects irrelevant goals; no-match is a supported outcome. Date-sensitive evaluation uses the saved run context where available.

The course search tool accepts weekday indices (Monday=0 through Sunday=6) or names such as `Saturday` and normalizes them before matching. Invalid weekday strings return an explicit error; they never relax availability. Trusted application or frozen-preset constraints still take precedence over model arguments.

A target response carries public text, session/thread identity and available tool/runtime evidence. Error strings, empty answers and malformed pseudo-tool output remain invalid. Native Relay scopes retain UUID/category/parent relationships; partial or missing events stay partial. Artifact reads allow fixed filenames/topologies, reject path traversal/symlink escape, redact credentials and bound payload size. Current local source excerpts identify their revision limits.

Retail may return an application-owned clarification before invoking Fabric when salary/partial decision context lacks budget or study days. Both native behavioural boundaries still apply. Such a response carries its application identity and confirmed decision (`agent_invoked: false`, `inference_calls: 0`), with no Fabric result or model proposal. Public turn numbers remain distinct from the sequence of actual native invocations; request/result/preference files contain only real invocations, while application decisions retain the bypassed turn’s public preferences. The next actual request acknowledges the exact confirmed clarification. Invalid native execution is never converted into this path.

For standalone retail requests with both public budget and study days, the application arms a required initial `search_courses` selection. The gateway sends an OpenAI named-function `tool_choice` and accepts only a valid structured call to that function with a nonempty goal before releasing the requirement. The selected harness still executes the real MCP call; application policy does not synthesize a result or establish native execution merely from the returned selection. Provider schemas/choice and actual native tool results are captured separately. The same rule applies to standalone fixed/routed comparisons; the managed condition does not enable it.

Tool execution policy and provider-visible schemas are separate boundaries. Fabric 0.6.1's Deep Agents global allowlist blocks non-catalogue execution but its pinned runtime still advertises eleven schemas internally. The shared Gateway's optional `allowed_tool_names` filters assistant-role provider requests to `search_courses`, `get_course_details` and `compare_courses` for local Fabric Deep Agents workloads and managed Deep Agents sessions. Other model roles keep their own protocol. Hermes retains its maintained catalogue discovery tools; it does not receive the Deep Agents function-name filter.

Each filtered call's usage record contains `tool_surface` with `source: application_allowlist` and the actual `received`, `exposed` and `withheld` names. When the four-round guard withdraws all tools, `exposed` is empty and `limit_reached` is true. Original native Relay events retain the adapter-side request. This ledger records the provider boundary without replacing native tracing, fabricating a tool execution or converting pseudo-tool text into a call.

Evaluation rows retain episode/turn/condition, criterion, status, reason, expected/actual and evidence. Pass/fail/error/not-applicable are distinct; missing structured constraints are not replaced with model tool arguments. Missing frozen snapshots never fall back to the current catalogue. Applicable deterministic rows are scored through the actual local Helix Evals SDK. This does not certify every factual sentence.

## Artifacts, budgets and external operations

Simulation artifacts live under ignored `runs/<run-id>/`; generation jobs under ignored `runs/workbench/<job-id>/`. Saved manifests identify configuration, models, code revision and exact inputs where recorded. Native UserSim outcomes, target history, Relay/Fabric evidence, evaluation rows and partial failures remain local.

Workloads have a 120-provider-attempt cap, a 1,024-output-token ceiling per call, four tool rounds per advisor reply and one active workload per worker. Count simulator, advisor, judge, summary and Designer roles separately. Cancellation preserves completed, failed and cancelled attempts; unknown usage remains unknown.

The requested retail comparison pool has an explicit application-owned HTTP-429 recovery policy: wait 30 seconds before the first retry and 60 seconds before the second, then stop. Each attempt consumes the shared budget. All attempts and waits share the original 300-second model-request deadline; successful tool rounds are not repeated. A received `Retry-After` can lengthen a wait up to 60 seconds; a longer requested wait stops for review. Other errors are not retried. Default gateways, baseline, simulator and judge calls retain one attempt; SDK/provider retries remain zero. The gateway ledger records each attempt, logical request identity, retry decision, planned/actual wait and selected rate-limit response headers. Header provenance identifies the HTTP hop, which can be LiteLLM rather than the upstream provider.

Platform operations explicitly select a local or remote connection and a supported SDK operation. Inspection does not register/deploy/invoke. The deployed inference bridge requires the active run's admission lease and routes through that run's gateway. OpenShell enforcement requires native runtime/policy evidence beyond a checked-in intent file. [Compatibility](sources.md) and [verification](verification.md) state the actual supported/environment-tested combinations.

`sessions_recover` is an explicit recovery action for the retained failed session and its original Platform scope. It stops that session's owning deployment, requires native sandbox cleanup proof and confirms SDK session closure before releasing the guard. A missing runtime or deleted Platform record alone is insufficient. The service chooses the receipt path under its saved job directory and reuses it across retries; callers cannot supply a different sandbox, gateway or receipt path. Missing proof and unknown replacement identities keep the session blocked.

The native OpenShell package uses an explicit hash-checked public photography/S$50/Saturday preset and read-only catalogue, with the official encrypted OpenShell credential store. It does not accept an arbitrary new preferences payload as though the frozen deployed story had changed. The separate Docker environment delivers authenticated per-session preferences. A dynamic OpenShell callback would require resolving the [external-driver compatibility limit](sources.md#compatibility-workarounds); that path is not enabled.

`sessions_create` and `invoke` optionally accept `story_reference: {run_id, episode_id, condition_id}` in their arguments. All three are canonical UUIDs; caller-supplied provenance labels are rejected. The service resolves the original episode's structured preferences and first public input from saved events, records their lineage and input hash in the Platform job, and strips the reference before calling the SDK. The first invocation must reuse those exact inputs. Later turns retain the reference and original preferences; changing it or modifying the source inputs requires a new managed condition. This reference does not copy simulator persona data or previous target memory, and does not establish an identical deployed catalogue/configuration.

## Historical output retention

The [private output archive policy](output-housekeeping.md) separates active or unresolved work from superseded records. Archived raw records retain their original identities and statuses. Recovery verifies checksums into a new directory; it does not install a recording pack, reopen a session or rewrite the retained worker protocol.


## v0.3.0 read-only review additions

`GET /api/journey/execution` accepts `scenario_id`, optional `condition_id` and
optional `public_turn` (1–3). The shared JourneyService dispatch exposes the same
`execution` action to compatible developer callers. It returns
`citizen-guide-execution/v1`, validates that the condition belongs to the explicitly
selected recording, and reads hash-verified public capture data only. Public DTOs
include native hierarchy/timing, approved tool facts, separate condition usage,
correlation limits, coverage and an optional owned local Phoenix link. They never
read private model payloads for the browser. An application-only turn has no
fabricated native agent subtree; condition-wide usage remains labelled as such.

For the four ordinary retail conditions, `public_turn` selects the condition's
own saved conversation. A `turn-linked` response requires a matching captured
Fabric request/result, that turn's retained native tool UUIDs and native parent
links to a unique request root. Turn 1 shows its programme-details subtree and
Turn 3 its alternatives-search subtree; Turn 2 is application-only. Missing,
ambiguous or shared roots remain explicitly `condition-only`, rather than being
assigned by timestamp or list position. Condition totals, gateway accounting
and Phoenix time ranges continue to cover the complete condition.

The existing Metadata v1 contract gains additive producer, consumer, direction,
purpose, source_schema, representation and shared-condition descriptions. The
selected condition defaults to baseline unless navigation supplies a condition.
Grouping requires identical bytes plus matching semantic role/schema.

`recordings/review-context/SCENARIO/RUN/` is an additional immutable supplement.
Its manifest binds each sanitized managed configuration to scenario/run/condition,
source artifact hash, original recording manifest and capture manifest. It does
not rewrite either older pack. The reader rejects unsafe paths, symlinks, altered
bytes and mismatched provenance. Public links require the exact committed bytes.

Phoenix startup, import and stop are explicit local CLI operations in a separate
locked environment. Viewing the guide performs no import or lifecycle mutation.
A local receipt identifies the owned process and imported projects. Availability
requires that same process identity and a loopback listening socket. Historical
conversion uses deterministic IDs and original timestamps; partial records retain
missing parents/end times and never become invented complete execution. Unknown
usage is not zero usage. Richer filtered advisor payloads stay in ignored local
storage, with no credentials, private UserSim prompts, source records or reasoning.


## Published evidence link reliability · 2 December 2026

Evidence artifact `url` values open readable, revision-pinned repository file
pages (`github.com/OWNER/REPO/blob/COMMIT/PATH` on public GitHub). This restores
the user's preferred reading view and supersedes the earlier raw-host choice.
Source-code links keep their line anchors. Recording artifact `github_url`
retains its canonical GitHub permalink, and `preview_url` retains the run-scoped
local reader. These fields remain separate for existing API consumers. Other
repository hosts keep their existing blob route. No worker/CLI protocol version
changes or automatic raw-content fallback.

The URL helper accepts an exact commit hash, validates repository/path syntax
and escapes literal path characters. Existing callers retain their manifest and
committed-byte checks. No network probe runs during ordinary guide inspection;
the explicit audit is read-only and does not invoke models, jobs or imports.
