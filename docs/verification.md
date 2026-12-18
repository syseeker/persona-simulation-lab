# Verification Record

## v0.4 local browser milestone · 18 December 2026

The local launcher brought up the app, the private HTTP backend, a separate
worker and persistent PostgreSQL 17.7 on loopback. Both installed Singapore
persona distributions were readable. The existing LiteLLM proxy and OpenShell
gateway were reachable, and the dedicated advisor image built from the current
runtime sources.

- Chromium opened the recorded Integration Map and the new simulation tab,
  selected an original profile and enabled the single **Simulate** button. The
  browser made zero start requests during selection. The local endpoint
  rejected a missing origin, a foreign origin and a mismatched Host header.
- The browser regression run passed 49 tests with 12 opt-in tests skipped.
  The 83 web unit tests, root and prefixed builds, Svelte checks, Ruff,
  documentation checks and the 173-file source archive passed.
- The PostgreSQL suite passed 900 Python tests before the local launcher
  checks were added. A focused follow-up passed 28 tests including the
  loopback-only identity, probe lifecycles, scoring and private evidence.

These checks include scripted UserSim episodes. The fresh model-backed local
browser check and signed-in `sa-gps` acceptance are tracked separately.
[Local setup](local-simulation.md) · [Hosting handoff](hosted-handoff.md)

## Recorded-guide handoff clarification · 17 December 2026

Read [company GitLab issue #1](https://gitlab-master.nvidia.com/boonpingl/persona-simulation-lab/-/issues/1)
in the signed-in browser. It reports that the three recorded lessons work on
`sa-gps`, while a new live browser simulation, installed original datasets and
deployable CI artifacts remain outstanding. This is Evan's issue report, not
independent acceptance of those hosted capabilities. The handoff and plan now
separate recorded-guide checks from future live-execution checks. No scenario,
model, worker, deployment or import was started for this documentation round.

`python3 scripts/check_docs.py`, `python3 scripts/check_archive.py`,
`git diff --check` and `.venv/bin/python -m pytest -q
tests/test_hosted_transport.py` (2 passed) succeeded. External URLs and the
hosted runtime were not retested by these checks. Application code, recordings
and version declarations were unchanged.

## v0.3.0 developer review · 27 November 2026

The approved feedback 1–48 revision is implemented against recoverable baseline
`7974db434e78f1c7186274287ba6675e55066a84`. Existing lesson, component and operation
titles remain unchanged. The approved body style now covers all **54 lesson/view
pages**, **90 Simplified destinations** and **180 Detailed destinations**. The
first page displays **v0.3.0 · Developer review** at its top right. Python/web
release declarations and runtime status agree; SDK pins and protocol/schema
versions retain their separate identities. This is technical verification, not
the user's acceptance of teaching clarity.

Completed checks:

- **759 Python tests passed** with `.venv/bin/python -m pytest -q`, including
  condition isolation, source/projection integrity, managed-companion tampering,
  execution readers, privacy filters and idempotent historical imports.
- **69 web unit tests passed** with `npm test` on the host. The sandbox's
  `asyncio.to_thread` wakeup hung two worker tests; the unchanged suite passed on
  the host. No worker behavior or deadline was weakened to obtain that result.
- **42 Chromium browser cases passed**, using a fresh loopback review server and
  the explicit three current demo IDs. They include all actual scenario/view
  lessons, exact source/evidence links, original identity, installed HF/NGC
  browsing, generated Designer fields, Turn 1 defaults, fixed/routed emphasis,
  managed policy/configuration/Metadata scope, playback, saved node movement and
  layout, panel resizing, reduced motion and read-only execution inspection.
  Default geometry and actual DOM checks cover all six scenario/view maps;
  managed and narrow views were also captured. No guide inspection issued an
  inference, simulation, registration or deployment request.
- Svelte/TypeScript reported **zero errors and warnings**; the production build
  passed. Its existing large-bundle advisory remains. Ruff, local documentation
  links/anchors and the **173-file / 3,773,514-byte** v0.2 source archive passed.

Metadata defaults to the relevant condition and groups identical settings only
by content hash, schema and semantic role. Retail retains its **198 authoritative
inventory rows across seven conditions**; All conditions presents **51 requirement
groups**, while its baseline filter has **45 relevant entries**. Distinct results
and links remain condition-specific. The new sanitized managed client/agent
companions verify both their original capture bindings and the secondary public
deployment source before exposing configuration fields. Existing packs and their
manifests were not rewritten.

Routing figures were reconciled with recorded conditions: MiniMax fixed has four
attempts; same-pool routing has five attempts, one retained HTTP 429, four routing
decisions and a separately recorded **30.001-second** retry wait. The other three
conditions retain five/four/four attempts respectively. Each successful comparison
has **24 criterion results**, not 24 model calls. Tokens and summed request durations
are displayed with unknown values preserved; they are neither end-to-end latency
nor a benchmark ranking. Phoenix's optional monetary figures use bundled pricing
estimates, rather than measured billing.

The isolated **Phoenix 22.1.0** service imported **82 Relay spans plus 12 Helix
Intake spans**, across **nine conditions / ten native trace groups**, directly as
OTLP Protobuf. Read-back verified deterministic IDs, native parent relationships,
statuses, timestamps and filtered payloads. Repeat import added **zero** spans.
An actual owned stop/restart made guide links unavailable while stopped, preserved
SQLite history and restored the same project/trace links. The in-app reader remains
available independently; opening a page or link never starts/imports anything.
Chromium also displayed the actual photography model → course search → model
sequence, tool input/results and final reply in Phoenix. Local browser guards
allowed reads and GraphQL queries and observed no external requests or mutations.

The local import contains **51 filtered input/output pairs**: 48 Relay model/tool
pairs and three managed tool pairs. Private original profiles, UserSim prompts,
credentials, system/developer messages and reasoning fields were absent in the
94-span read-back. Phoenix runs on loopback without inference credentials, with
telemetry/external resources disabled and ignored local SQLite storage.

Historical limits remain visible. The managed raw Intake file was not source-hash
bound, so its 12 imported records come from the hash-bound public trace projection;
managed model payloads remain unavailable. Six records lack end times and display
explicit unknown-duration markers. Original timestamp nanoseconds are preserved
in attributes; Phoenix displays microsecond precision using the installed Intake
loader's UTC convention. Missing parents stay missing. Neither viewer invents a
gateway-call, activation or public-turn join. S1's two judge purposes are explicitly
derived from saved activation order, matching usage and native gate/quality trace
kinds. Configured skills, possible subagents and memory access are not presented
as observed execution without evidence.

All **389 retained native files** and **751 pre-existing public/historical files**
still match the pre-round baseline. The audit's complete **52,753-byte** pre-round
prefix has SHA-256
`cf38c78dc16bf07b447af7ae53727adadf15949ca712e2c9c388b935470f175b`.
Source profiles, old failures, warnings and archives remain unchanged. No scenario
rerun, model experiment, SDK upgrade or unrelated redesign occurred. Current
selected demo identities remain those documented below. The master W4 checklist
tracks publication separately; `main` remains unchanged.

The publication scan checked **69 staged files**, including only three new
sanitized companion files under `recordings/`, against configured credential
values, credential-shaped literals and prohibited private paths/fields. It found
no exposures. Local screenshots, imported payloads, SQLite storage and process
receipts remain ignored. Four final focused browser cases and the dragged-group
layout case also passed after the full 42-case run.

**Published:** implementation
[`6ec971e64552e21ae5463e5f0c375f0c247dd7ea`](https://github.com/syseeker/persona-simulation-lab/commit/6ec971e64552e21ae5463e5f0c375f0c247dd7ea)
is on `origin/dev`; remote `main` remains
`b49cd85b506848e2d3ac64372387b7c9408adb33`. The stable local production review URL is
`http://127.0.0.1:5193/`. Its credential-free guide worker and actual browser render
were verified, and the committed source/new managed-companion links were read back
from GitHub at that revision. The older review service was left untouched.
An actual browser check with Phoenix stopped still displayed five photography
scopes and the course-search evidence, with its local Phoenix link absent. After
owned-service restart, the link returned and all 94 records remained unchanged;
no import ran. Both managed configuration links rendered without unavailable
states or page errors.

## Audit corrections and append-only report · 22 November 2026

The user authorized original audit findings **1, 2, 3 and 6** only. A hash-verified
Git archive preserves `a4a5f73`. The [full original audit](audits/2026-11-22-integration-audit.md)
is retained as an unchanged prefix, followed by new findings and the same complete
report with updated statuses. UserSim teaching (4), private-file navigation (5),
newly identified managed component-proof scope (A9) and UX acceptance remain open.

Both map levels now show request and checked-reply paths through Guardrails.
Recorded retail managed inspection puts checks in a host-caller group outside
OpenShell; standalone placement stays unchanged. Separate managed layout keys,
overlap protection and an awaited overview reset preserve layout meaning. Step 9
keeps its managed boundary during component/action inspection. Generic component
proof links can still resolve baseline evidence; this separate gap is recorded,
not hidden by changing native labels.

Selection preferences now retain comparison ID and producing-run identity,
validate them against the loaded scenario/recording and reject stale/foreign
conditions. Legacy selections migrate. Scenario/lesson/playback resets clear both
identities. Only obsolete inert-wireframe descriptions and false active Q&A claims
were corrected; unrelated teaching, dataset components, styles and dependencies
were preserved.

**45 web unit tests**, Svelte with **zero errors/warnings**, production build,
and **39 browser cases with zero skips** passed: 35 fixture/service/visual cases,
three actual selected-demo reviews and the actual installed HF/NGC browser check.
The browser suite checks both message directions, managed/standalone containment,
inspection scope, layout reset, saved comparison/proof after reload, stale/run
rejection and migration. **50 focused Python archive/Metadata/lesson tests** also
passed. The historical full 727-test Python suite was not rerun for this scoped
UI/docs/housekeeping change. An initial restricted `vitest` process timed out
without reporting tests; the same suite passed with host access. The pre-existing
production chunk-size advisory remains. No scenario, inference or deployment ran.

The [housekeeping receipt](output-housekeeping.md#audit-follow-up-cleanup--22-november-2026)
records **2,207 output files / 42,093,475 bytes** and **156 private review files /
9,372,415 bytes** archived with hashes, original paths, modes, timestamps and a
complete fresh restore before removal. Eighteen old journeys and seven focused
retail roots left active output. Three host-verified stale PID files were removed;
live services/logs, unknown databases, recovery locks, current demos, data and
environments were preserved. Both archive manifests and all **389 current native
files** were independently rechecked. Published recording bytes are unchanged.

Read-only screenshots of both managed map levels and board-games return flow were
visually inspected. Inspection used only permitted guide GET requests. Current
links, source-archive hashes, original audit preservation and final diff scope
passed. Publication is recorded in the commit containing this completion entry;
`main` remains unchanged. This is correction verification, not user acceptance.

## Final guide, Metadata and selected-demo review gate · 22 November 2026

Guide/publication checkpoint `c96d904` contains the complete redesign and three explicit replacement demos. The final offline suite passes **727 Python tests**. Two old recording assumptions initially failed after promotion: the historical retail test required the former failed demo, and a substring privacy check confused public course `source_ids` with a private persona `source_id`. The historical test is now explicitly pinned to its unchanged pack; a separate regression verifies the completed canonical retail scenario. Recursive privacy checks still reject the private identity and validate every public source ID against frozen courses. Native proposals remain unpublished, with delivered-content hashes matched to the public conversation. No application criterion or privacy boundary was relaxed.

**41 web unit tests**, Svelte checking with **zero errors/warnings**, production build, **28 fixture/service/visual browser tests**, **three actual promoted-demo browser tests** and **one actual HF/NGC browser regression** passed. All actual tests executed with zero skips. The installed-data check uses an explicit environment flag so a fresh public checkout's default mocked/missing-source tests do not require private data. The production bundle retains its existing size advisory; no unrelated bundle refactor was added.

The actual demo review rendered all **54 scenario/audience lessons**, matched originals by their recorded hashes, verified exact committed code and same-run configuration links, and checked Metadata **51 / 51 / 198 rows**. Retail turn 2 has zero advisor model calls, no Fabric result and no new lookup; turn 3 has its real native result. All **18 inspection requests were GET-only**, limited to the lesson/persona/metadata readers. Six captured screens and their SHA manifests were visually reviewed. Fixture coverage additionally exercises every selectable conceptual action and all **180 Detailed destinations**, playback, condition scoping, layout/resizing/restoration and reduced motion. Actual dataset paging, combined filters, hashes and HF/NGC OCEAN differences passed without inference or writes.

Publication checks covered **445 staged files** against six configured credential values and high-confidence secret/private-field patterns, with no findings. All **402 public recording files** have verified manifests, privacy projections and source bindings; **389 private native files** were unchanged. Documentation links and the **173-file immutable v0.2 archive** pass. The final frozen-baseline diff leaves the North Star, dataset components, global stylesheet, package manifests and dependency pins unchanged. Four superseded unpublished attempts were recoverably archived after owning-host/open-file and full restore checks; tracked immutable packs remain unchanged. See [recovery policy](output-housekeeping.md).

W1 is complete. W2/W3 are implemented and technically verified for developer review; user acceptance remains pending. The master plan, detailed feedback register and inventory retain their original requirements and historical findings. The final verification check-in on `dev` records this gate; `main` stays unchanged.

## Full replacement scenarios pass · 22 November 2026

Source checkpoint `99914ca525e4cabd11d72c26390eac96ada143ca` passed **726 offline Python tests** and was pushed to `dev`; `main` remains unchanged. Fresh board games `aa445222-7127-41f0-a451-685874bf343c` then passed **11/11**, complete **31/31 captures**, eleven calls and cleanup. Its single native UserSim helpfulness disagreement remains visible; the application checks do not overwrite it. Fresh photography `94e49df8-7dfa-445b-9614-d79e31f2c024` retains **9/9**, **28/28 captures**, five calls and cleanup.

Full retail `8ce3ace2-0bb4-46f7-898c-795bc7da4794` completed **42 attempts**, **24/24 baseline criteria**, **181/181 required captures** and exact-resource cleanup. Native Designer generation/profiling completed with a real analysis report. The baseline includes two genuine native invocations and the separately attributed application-only salary-turn clarification. The durable Helix evaluation job completed. Fixed MiniMax, same-pool Switchyard, fixed Mistral, fixed diagnostic and routed diagnostic conditions each completed with passing criteria and cleanup. One routed MiniMax attempt received HTTP 429, recovered after the approved 30-second wait, and remains in the ledger with unknown failed-attempt usage. Native routing decisions and actual candidate access are retained separately.

Managed condition `24dd1181-bcee-4f6c-83ca-55ade99262da` completed in a fresh Helix/OpenShell session with its own public context, actual tools, validated delivery, enforcement probes and cleanup. Native model proposals remain separate from application-delivered summaries; their selected rule failures are preserved. These successful application checks do not establish universal model compliance, Sim2Real validity or a benchmark ranking. Earlier Gemma/GLM access failures and all later failed runs remain unchanged. Sanitized publication, final demo binding and actual browser link checks follow this execution result.

The three replacement packs and their separate teaching/capture companions now contain **402 public files**, independently checked for hashes, parsing, path safety, privacy and committed source bindings. **389 raw native files** remained byte-identical during export. Their Metadata inventories resolve **51 / 51 / 198 rows** across **1 / 1 / 7 conditions**. Native UserSim flags **0 / 1 / 2** remain attributed to their scenarios. Unpublished curation-note corrections were archived and restore-tested before regeneration; no tracked immutable pack or native result was rewritten. The explicit demo IDs now point to these three packs. Final committed-artifact browser checks remain pending.

## Designer native profiling repair and fresh preset checks · 22 November 2026

The preserved `b6699b6f` generated batch reproduced Designer 0.10's one-row Arrow `NAType` error without inference. With the scoped missing-statistic compatibility boundary, the real native profiler produced all three column analyses, preserving the seed/batch/configuration hashes and representing only undefined sample deviation as JSON `null`. Two isolated regression tests cover six cases: the original failure, real one-row analysis, unchanged multirow statistics, strict JSON serialization, SDK restoration and fail-closed unrelated profiling errors. Both tests pass. No SDK pin or installed vendor source changed; the old failed receipt remains unchanged.

Capture contract version 2 now requires both a valid completed profiling receipt and its native analysis report, with strict JSON and complete record/statistics structure. The analysis stays private; Metadata exposes only its opaque existence/hash. Historical manifests verify under their original receipt-only rules without rewriting files. **62 focused capture/publication tests** pass, including failed/missing/malformed report cases and private-data exclusion. Five earlier complete manifests still verify unchanged; the historical failed retail manifest retains its original rows and incomplete coverage.

Fresh photography `94e49df8-7dfa-445b-9614-d79e31f2c024` passed 9/9 checks, 28/28 captures and cleanup with five calls against `c229e1e`. Its sanitized packs were independently hash/privacy checked but remain unselected. Fresh board games `295c188f-f463-4d4d-b94b-f00eb1d304a4` failed one of eleven assertions with ten calls, complete 31/31 captures and cleanup. Its reply explicitly distinguished board-game playing/strategy from video-game design/programming as a separate skill set; the phrase detector missed that valid wording. Nine regressions verify the narrow added contrast and reject direct negation/unrelated contexts. Offline re-evaluation passes 11/11 with zero calls and unchanged historical bytes. The original run remains failed; a fresh full rerun follows. The Designer checkpoint's full offline suite passed **702 tests** before the additional nine board-games regressions.

## Required retail retrieval after a real omitted-tool failure · 22 November 2026

Full `b6699b6f-fc72-4b72-bf65-cdd6284d6841` passed its baseline, durable job, fixed MiniMax, same-pool Switchyard, fixed Mistral and fixed diagnostic conditions. The final routed diagnostic then returned HTTP 200 without a new course call, repeating the prior budget/day question despite current public preferences of S$3,000 and weekends. Actual native telemetry confirms the missing lookup, rather than a reader omission. Delivery correctly rejected the unsupported response. The run remains failed after 35 calls, cleanup confirmed, managed not run and captures 166/174. Nothing was published or promoted.

The new standalone-retail policy requires the first provider response to select structured `search_courses` when explicit budget/study days are present. The harness still executes the actual MCP call and unchanged delivery checks still require successful attributable current facts. The first-response requirement releases only after validated structured selection; later exchanges retain their normal loop and four-round limit. It stays disabled for support roles, S1/S2 and managed execution. The effective provider choice and closed response-policy settings are captured. The new policy passed 102 focused offline tests and six independent transport/host-channel probes. A full run passed 699 tests but its committed-symbol link check correctly could not resolve the two new, still-uncommitted call sites. The check was kept unchanged: local source checkpoint `c229e1e` then passed **700 tests**, including committed-symbol validation, and was pushed. Both allowlisted images rebuilt. Focused native replay `40cab543-4db4-400d-b976-ad10a246cea4` reused the exact failed public inputs/facts in fresh memory, recorded the forced final-turn `tool_choice`, executed native details/search, passed **24/24** with four calls and confirmed cleanup. This verifies the failed path, not the whole scenario; fresh complete verification follows.

## Teaching UI and Metadata, before final demo binding · 22 November 2026

The local revision separates lesson explanations, conceptual responsibilities/actions and detailed libraries/operations. All 54 audience/scenario lessons and 180 Detailed destinations are authored; conceptual identities do not resolve to the first technical member. Scenario Summary owns shared status, and each lesson owns its observations. Inline links distinguish committed calls, actual settings/projections and exact condition evidence. Explicit run-owned routing aggregates are separate from condition captures; absent comparison records cannot fall back to baseline.

**41 web unit tests**, Svelte checking with **zero errors/warnings**, a production build and **27 browser tests** passed. Additional focused checks cover all Simplified control/boundary actions, both run aggregates, projected filenames, Metadata PUBLIC/PRIVATE/NOT USED search and autoplay scope reset. Five screenshots were visually inspected against actual read-only endpoints; that capture made only four permitted GET requests. A stale resident guide worker initially rejected the new Metadata operation; exact parent/command/cwd checks preceded restarting only the read-only guide workers. Old selected packs then correctly reported unavailable capture inventory. Fresh demo binding and actual new-pack cross-checking remain pending; these checks do not establish new live service health or user acceptance. The existing production chunk-size advisory remains.

## Managed-only replay passes after decoder repair · 22 November 2026

Focused run `4334de47-446e-4c63-abbd-cd6a25a4352f`, managed condition `b256e75e-3fd2-4b1d-a1ac-fd10ca8157ab`, reused only the failed full run's public constraints and frozen catalogue. A new Helix registration/deployment/session inside OpenShell completed four model calls, native search/details/three-course comparison, validated source-only delivery and native cleanup. The original proposal still failed its selected word-limit rule; its 102-word delivered source summary is explicitly application-owned. No previous harness memory, private persona or salary was packaged. The original 42-call failure is unchanged. This focused managed pass does not replace full-scenario verification; fresh full run `b6699b6f-fc72-4b72-bf65-cdd6284d6841` is underway against committed source `90dface`.

## Managed comparison projection failure and repair · 22 November 2026

Full retail `7bf58a43-20dd-4ed0-a5d1-93219414ff76` completed its baseline and all five comparison conditions with 24/24 delivered-response criteria per evaluated conversation, actual MiniMax/Mistral access, native Switchyard decisions, the same frozen inputs/facts/instructions and confirmed standalone cleanup. A requested routed call recovered from a preserved HTTP 429 after the configured 30-second wait. The native Mistral proposal still violated the word limit; delivered-response passes do not overwrite it. UserSim retained two separate in-loop helpfulness failures with no warnings.

Managed invocation retrieved three courses through `compare_courses`, but our host-side `publishable_intake` decoded only the first MCP content block. The unchanged delivery validator correctly rejected the resulting single object. The full run remains failed after 42 calls, with every owned resource cleaned up. No failed record was rewritten or omitted. The decoder now retains all valid comparison blocks (or a single block containing the complete array) and rejects malformed/partial shapes, preserving exact native IDs and frozen-fact/cardinality validation. Nineteen new regressions and related suites passed **89 tests**. The host-only module is outside both image source allowlists, so the repair requires no image rebuild. The complete offline suite then passed **682 tests**. A fresh managed-only replay follows before another full scenario.

## Explicit programme lookup and read-only Metadata foundation · 22 November 2026

Focused routed diagnostic `d7a61dfe-d761-44df-9cc7-4e93b495e1f8` reused the failed condition's three public inputs and frozen catalogue in fresh native memory. It retained actual `get_course_details("SF-007")`, a later constrained course search, four completed Nano Omni calls with native Switchyard decisions, **24/24 Helix-scored application criteria**, an application-only second reply and confirmed cleanup. It did not relax the renderer or load an unreturned course. Both standalone and managed images rebuilt from the corrected public policy. Full scenario verification follows this checkpoint; earlier failures remain immutable.

The independent Metadata foundation resolves only the selected public capture pack, checks nested paths/symlinks/hashes/identity and joins the shared registry without accessing live private runs. It exposes opaque private references and links only to byte-matching committed artifacts. **663 offline Python tests passed**, including 29 new Metadata tests; the focused Metadata/guide/publication group passed 50. Ruff and existing documentation/archive checks passed. This backend checkpoint does not claim that the pending five-tab UI, new demo selections or full UX acceptance are complete.

## Required retail comparisons pass; diagnostic lookup rejected · 22 November 2026

Full run `1f5b323b-0600-4304-a92e-314253175ce9` stopped on an upstream support-model HTTP 502 during a UserSim summary request, after nine calls. Native cleanup passed. A one-call probe through the same summary route returned HTTP 200; no automatic 502 retry policy was added. Its fresh successor `f6c4c4b2-ea28-4bd3-80ac-a746a639fd52` completed all three baseline public turns with **24/24 criteria** and a completed durable Helix job.

The successor's required fixed MiniMax, Switchyard same-pool and fixed Mistral conditions each completed three public turns, passed **24/24**, retained actual model identities/native tool evidence and confirmed cleanup. The requested routing condition retained five native decisions selecting MiniMax; the separate fixed Mistral condition establishes actual second-model access, not a forced routed selection. A later optional-but-executed Nemotron routed diagnostic searched with `kind: community` for the named SMU certificate, obtained an empty result and proposed an incorrect catalogue absence. The source-only delivery validator rejected it because the requested programme had not been retrieved. The original native result remains unchanged. Overall status is failed after 43 calls; managed execution did not start. All owned sandboxes/guard cleanup passed. A narrow lookup-instruction correction and focused replay of the actual failed path are in progress; the diagnostic is not silently omitted or relabelled as success.

## Early clarification verified inside OpenShell · 22 November 2026

Focused replay `d85a568a-1bff-42f8-a121-aa4351669478` used the exact two public inputs and frozen catalogue from failed `866e8984`, with source `07cc7b9` and fresh native memory. Programme lookup completed with two advisor model calls and one native course-tool record. The salary-only second turn returned an application clarification with **zero additional advisor calls**, no Fabric result/proposal claim, the requested budget/study-day questions and a confirmed application receipt. Exactly one native request/result/proposal and four passing input/output Guardrails decisions were retained. Native absence, cleanup and workload release passed. The original failure is unchanged. This is focused two-turn verification, not full Designer/UserSim/routing/managed acceptance; the full retail rerun follows as authorized.

## Pre-agent clarification and truthful turn evidence · 22 November 2026

The user approved clarification before model/tool execution and subsequently delegated error-resolution decisions during their approximately 90-minute absence. Retail now asks for missing training budget/study days before dispatch when income or partial decision constraints are supplied. The opening programme-information request still uses native course tools. Input/output Guardrails and confirmed delivery remain required. Application-only replies have their own response identity and zero advisor calls; actual Fabric requests/results retain public turns separately from native invocation sequence. No native proposal, result or span is invented for clarification.

Offline verification covers three delivered turns with two native invocations, exact next-request acknowledgement, blocked/rejected delivery, immutable pending identity, native failure propagation, public-turn accounting and criterion/publication integrity. The final complete suite passed **634 tests**, including the ordinary-recording-to-companion identity regression. Ruff, local documentation/source links, whitespace and the 173-file immutable source archive passed. The allowlisted OpenShell image rebuilt successfully and its 27 source hashes match the current files. These checks make no live model calls and do not establish focused/full retail acceptance; the authorized focused replay follows this source checkpoint. No existing recording or demo binding changed.

## Fresh S1/S2 pass; retail native-output checkpoint · 22 November 2026

Photography `8f7a8bcf-814e-47d1-9a98-8cbe6842e93a` completed against `63f837d` with **9/9 application assertions, 28/28 captures, five calls and cleanup**. One native course search returned the supported Saturday/S$50 photography option. UserSim completed its one turn without warnings or quality failures. Board games `94eb9390-d26b-4168-aab4-615794a2af67` completed against `29a4c5c` with **11/11 assertions, 31/31 captures, ten calls and cleanup**. Its two turns shared one Hermes thread, retained honest no-match, passed four native public Guardrails checks and blocked the separate credential probe. Preserve one native UserSim helpfulness failure about weak first-reply next-step guidance despite the passing application assertions; warning count remains zero. Capture-manifest verification passed both runs, and all fourteen captured source hashes per run match their recorded commits. Both also retain successful native OpenShell file/network denial probes and process/native-absence cleanup.

Full retail `866e8984-7120-4957-bbbf-02b3cff862f8` then stopped during baseline public turn 2, before evaluation, durable jobs, comparisons or managed execution. The advisor was the existing fixed `nvidia/nemotron-3.5-lightning-30b-a3b`; the MiniMax/Mistral comparison pool had not started. Four native turn-2 searches supplied model-invented budgets of S$3,000, S$3,000, S$5,000 and S$10,000 before any public training budget. They returned structured domain results. After the four-tool-round limit withdrew tools, the next HTTP-200 response used `finish_reason: stop` but contained textual `<tool_call>` markup proposing S$20,000, rather than a structured tool call. The existing answer validator correctly rejected it as `unparsed_tool_call`; transport completion did not become a valid answer. The invalid text was not delivered.

The run retained fourteen admitted calls, one delivered public reply and partial second-turn evidence; **cleanup and guard release are confirmed**. Captures are 32/46 for its registered scopes, reflecting failed/unstarted work. Every gateway request received HTTP 200, so the approved HTTP-429 retry exception did not apply. No new demo was selected or exported. Raw native results, tool requests, usage and cleanup remain in that exact ignored run directory. The application currently constructs its missing-budget clarification after a valid agent proposal returns, so it cannot prevent this model/tool loop. Execution stopped for the required checkpoint. The proposed next action is an explicit pre-agent clarification path for missing budget/schedule, with distinct application-response evidence rather than an invented Fabric result, followed by a focused saved-input test; this proposal is not implemented or approved by an absent response. W2/W3 remain queued, including the separately saved UserSim review note.

## MiniMax throttling recovery verified live · 22 November 2026

Recovery implementation `ff317c2` was committed/pushed to `dev`, and the allowlisted OpenShell runtime image was rebuilt without profiles or credentials. Focused condition `ca6bf5e1-a0cf-424a-9d80-df22c8832ded` reused the same three public learner messages and frozen catalogue from failed retail run `12568868-3c82-4257-aba5-c27323769932`, in fresh Fabric/Deep Agents memory. It completed all three turns and passed **24/24 delivered-response criteria through local Helix**, with two native course-tool records, expected MiniMax model identity and confirmed cleanup/guard release.

Six gateway attempts were admitted: five completed, while the first request for turn 2 returned HTTP 429. Its receipt was saved before the planned 30-second wait; the next attempt recorded an observed 30.030-second wait, the same logical/control request identity and HTTP 200. No safe rate-limit or `Retry-After` headers were received from LiteLLM, so the exact upstream quota/reset remains unknown. The 60-second second wait was verified offline but was not exercised live. Failed attempt usage remains unknown, not zero. The run retains native proposals separately from delivered application responses. Raw records remain under ignored `runs/retail-rate-limit-replays/ca6bf5e1-a0cf-424a-9d80-df22c8832ded/`; this focused replay does not establish full Designer/UserSim/routing/managed acceptance or select a new demo.

The previously logged ordinary retail publication omission is also corrected: its explicit allowlists now retain overall/condition verification, access, selected models, coverage, condition plans and stop states, including delivered-response versus native-proposal review. Six new regressions cover successful, partial, failed, legacy and redacted publication; the related recording/retry/response suite passed **33 tests**. No runtime or existing recording bytes changed for this offline export correction. Fresh scenario verification follows the committed checkpoint.

## Bounded HTTP-429 recovery, offline verification · 22 November 2026

The user authorized 30- then 60-second waits when the selected comparison model is throttled. Requested retail assistant comparisons now have at most two application-owned retries for actual HTTP 429. Every attempt counts against the shared budget and keeps a separate failed/completed record, logical identity, retry decision and planned/actual wait. Selected safe rate-limit headers and parsed `Retry-After` retain their HTTP-hop provenance. The original total request deadline includes waits; default gateways, baseline/support callers, SDK retries, token/tool limits and provider inventory are unchanged. Other errors, excessive provider-required waits and exhausted recovery stop for review. All three recording/capture usage projections retain the new fields and failed attempts.

**546 offline tests passed**, including 31 focused gateway recovery regressions and three new publication regressions. They cover recovery/exhaustion, budget admission, shrinking deadlines, cancellation before another attempt, no retry of other errors, identical repeated model requests without duplicated tool rounds, header privacy and publication redaction. Initial direct `pytest` collection lacked the repository root on its import path; the unchanged suite passed with `python -m pytest` and host access. Ruff, whitespace, local documentation/source links and immutable archive integrity passed. No test made live model calls. Runtime-image rebuilding and a focused fresh-memory MiniMax replay follow; this entry does not claim live recovery, full retail acceptance or replacement demo publication.

## Full retail rerun stopped on upstream throttling · 22 November 2026

The verified Fabric comparison correction was committed and pushed to `dev` as `eeb1969870c168762880c8c72a305e605d7fad94`, leaving `main` unchanged. Full retail run `12568868-3c82-4257-aba5-c27323769932` then passed its baseline's 24/24 criteria and completed the durable Helix evaluation job. First fixed MiniMax condition `2373977d-40a7-4d73-ba83-5d6503ac8141` completed four calls with the expected model identity, delivering public turns 1 and 2 and a tool call for turn 3. Its fifth call received HTTP 429. The saved LiteLLM/OpenAI trace shows an upstream response, which the proxy forwarded as a rate-limit error; no fallback or automatic retry occurred. Neither exact quota/window nor reset time was captured.

The overall run stopped after 26 admitted calls, with exact-resource cleanup and workload-guard release confirmed. Routed comparison, fixed Mistral access, optional diagnostics and managed deployment did not start. Captures are 64/72, reflecting failed/unstarted operations; no replacement demo has been selected or published. The failed run, partial conversation, actual provider errors, native requests/results and scoped proxy log remain private and unchanged. The user was asked before proposed configurable 30-second comparison-request spacing, rate-limit-header capture and a focused replay of only the failed MiniMax condition. The original 120-call/1,024-token limits and disabled retries remain unchanged.

A separate read-only publication audit found that the ordinary routing projection omits newer verification/access/coverage and condition-plan fields, while the full capture projection retains them. No pack was exported or modified. That allowlist needs correction before selecting/publishing a replacement demo; this finding does not change the native run outcome.

## Comparison Fabric reasoning correction · 22 November 2026

The user approved correcting our configuration builder, testing actual Fabric → gateway → LiteLLM execution, then resuming retail if it passes. For the three comparison aliases, Deep Agents now omits the shared `reasoning_effort: none`, leaving provider-specific settings to the selected retail deployment. Baseline and Hermes configuration remain unchanged. The installed adapter forwards supplied settings as documented; this is an application integration defect, not an established upstream Fabric defect.

The allowlisted OpenShell runtime image was rebuilt with the correction. First-turn path check `e1e99623-ced9-4079-bd89-270942c5b24d` completed two fresh-memory conditions using the same public opening and frozen catalogue. MiniMax condition `842b9916-87e2-4a6f-b166-f64d8fb9ff2f` completed three model calls; Mistral condition `0b686ee7-23b9-4c00-b3c9-f2c2e4911951` completed two. Both recorded two native course-tool records, normalized Fabric results, validated/delivered application replies and exact-resource cleanup. All five provider-bound requests omitted the shared reasoning field; returned model identities match the selected MiniMax/Mistral deployments. Raw configuration, request/result, tool, usage and cleanup evidence remain under ignored `runs/retail-fabric-probes/e1e99623-ced9-4079-bd89-270942c5b24d/`. This is first-turn integration verification, not full Designer/UserSim/routing/managed acceptance or a new demo.

**512 offline tests passed.** New tests follow actual Fabric planning/normalization, the installed Deep Agents adapter and real ChatOpenAI serialization into mocked gateway/provider transports. All comparison aliases omit the override; baseline and Hermes settings retain their previous values. Restricted execution hung in async/thread teardown; the unchanged offline tests passed with host access. No test made live inference calls. Ruff, whitespace, local documentation/source links and immutable archive integrity passed. Full retail verification follows the committed checkpoint; existing demo bindings remain unchanged.

## Committed-source reruns and hosted-model checkpoint · 22 November 2026

The capture/retail response-boundary checkpoint was committed and pushed on `dev` as `b17cc50da86033354658bc26ab27a05d81e0ba6a`. Fresh photography `7e226459-2839-46ed-96e2-afee20d390fd` passed 9/9 checks, 28/28 captures and cleanup with five calls. Board games `9ffa9783-8b6d-44f1-aa4c-0f780ee516e3` passed 11/11 checks, 31/31 captures and cleanup with ten calls, retaining one native UserSim helpfulness failure about weak next-step guidance.

Full retail `79d937c4-23c6-4d4f-a3b1-4eb98f557185` passed its 24/24 baseline and completed its durable Helix job. Its first `fixed-candidate` call failed after 300,005 ms at the gateway's request deadline. No upstream HTTP response, returned model identity, reply or successful native course call was captured. Fabric propagated the local timeout as a failed invocation; its reported HTTP 400 is not evidence of an upstream NIM HTTP 400. The run stopped after 19 admitted calls with cleanup confirmed. Routed comparison, fixed GLM, alternative diagnostics and managed execution did not start. Captures are 63/72; no replacement demo is selected.

The running retail LiteLLM proxy maps Gemma to `google/gemma-4-31b-it` and GLM to `z-ai/glm-5.3-flash`, both at `https://integrate.api.nvidia.com/v1`. Authenticated inventory requests returned HTTP 200 locally and remotely, and the remote catalogue listed both exact IDs. Local inventory exposes aliases. These requests made zero inference calls and do not establish backend serving health. Execution stopped for the required checkpoint. The user then authorized bounded direct-endpoint/LiteLLM diagnostics and any working non-Nemotron replacement pool; those probe results will be recorded separately. Raw evidence remains under the exact ignored run and dated private diagnostic directory. Earlier native records and demo bindings are unchanged.

## Authorized non-Nemotron serving diagnostics · 22 November 2026

After the user approved direct/proxy diagnostics and any working non-Nemotron replacement, bounded direct tool requests to Gemma 4, GLM 5.3 Flash, Kimi K3.1 Pro and Muse Glimmer each reached a 60-second read deadline. The saved original proxy log also reports an upstream 504 after the full Gemma request, beyond the gateway's own 300-second deadline. An invalid-model POST returned 404 in 283 ms; a Gemma 3 4B plain-chat control returned 404 despite its catalogue entry. API/catalogue access therefore cannot establish availability of any particular model worker.

MiniMax `minimaxai/minimax-m3.1-flash` completed a direct details-tool request and controlled-result follow-up in 1,309/604 ms. Mistral `mistralai/mistral-large-4-1t-a52b` completed the same tool loop in 1,982/3,616 ms with high reasoning. Earlier Mistral requests using none returned HTTP 400, including a plain-chat control; all receipts are preserved. These are small diagnostics with a controlled tool result, not native MCP/Fabric scenario execution.

The ownership-checked retail proxy alone was refreshed with the selected replacements. Both then passed the same two-call loop through LiteLLM using the application's temperature zero: MiniMax 1,575/879 ms and Mistral 10,108/5,572 ms, with HTTP 200, complete outputs and the expected fee. Mistral's proxy header identifies the exact provider model. MiniMax uses chat-template low reasoning; Mistral uses high. Each fixed deployment matches its routed counterpart; the 1,024-token ceiling, disabled retries and baseline/support inventory remain unchanged. Efficient/capable are routing roles, not quality or cost conclusions. Historical probes in new routing configurations are explicitly historical. Raw diagnostic inputs/results, request IDs, provider configuration and hash manifest remain ignored in the dated private directory. Full retail verification and demo selection are pending.

The focused offline routing, proxy/capture publication and first-failure integration suite passed **73 tests**. Ruff, whitespace, local documentation/source links and the immutable archive check passed. No UI, SDK version, original dataset, prior recording or baseline proxy was changed.

Independent pre-rerun source review found that `fabric_target.build_config` still sets `reasoning_effort: none` for all Deep Agents runtimes. The installed adapter forwards it, and the gateway does not remove it. This can override the new Mistral high setting; the direct/proxy probes omitted the Fabric-added value and therefore do not verify this path. Execution stopped before a full rerun. A scoped comparison-alias correction and actual Fabric-path test were proposed to the user under the required blocker checkpoint. No additional inference was performed after discovering this conflict.

## Retail clarification and source-only delivery · 22 November 2026

The user authorized review/correction of the retail failure. The assurance detector now distinguishes immediately conditional “unless you qualify” wording from an assertion, while retaining direct-claim and unrelated-clause regressions. Three per-reply word limits and selected salary-only advice checks bring a complete condition to 24 criteria. Applying those criteria to the preserved cancelled run `abda202e-19b7-47b1-b86d-ea2810ae9e98` produced 19/24 in a separate review directory with zero inference. Every original run-file hash was unchanged; the old 18/20 result was not rewritten.

An initial prompt-only replay `0a180c3a-db84-48dd-83b6-a463c17f3c67` failed 20/24, despite the new instructions being present in its saved native configuration. It still proposed a budget before public disclosure, unsupported financing steps and replies of 188/264/294 words. It stopped after seven calls with confirmed cleanup; no later comparison or deployment began. The user then explicitly approved clarification and response validation.

New focused condition `432298cd-39ce-480b-8fd4-56ea67692cea` replayed the same three saved public messages and frozen catalogue, into fresh Fabric/Deep Agents memory inside the rebuilt native OpenShell image. **24/24 delivered-application checks passed through native local Helix**, with seven model calls, three actual `RunRequest`/`RunResult` pairs, one persistent thread, four native course-tool records, seven native Guardrails decisions (including the separate blocked probe) and seven passing advisor-request disclosure audits. The two later requests carried the exact previous confirmed application delivery. Public responses were 74/48/102 words: sourced programme summary, missing-budget/study-days clarification, then factual alternatives with unknown fit retained. Exact native absence/process exit and workload-guard release are confirmed.

This verifies an application boundary, not improved native prose: the second and third proposals still failed their selected word-limit check. All three proposals remain in private native result/proposal records, separate from validated/delivered receipts and the application's public conversation. Published projections omit unpresented native prose. The focused replay did not regenerate Designer/UserSim inputs, exercise Gemma/GLM routing or run managed deployment, and it is not a replacement scenario demo. Evidence stays under ignored `runs/retail-fixes/CONDITION_ID/`; the master plan retains the remaining W1 work and complete W2/W3 specifications.

**496 offline Python tests passed**, covering captures/publication, first-failure stopping, cancellation, repaired tool errors, native proposal retention, exact public acknowledgements, two-phase delivery, Guardrails rejection, truncation, non-retail compatibility and conditional-language regressions. Ruff, whitespace, local documentation/source links and the 173-file immutable archive check passed. An unchanged async worker test and native MCP test timed out under restricted execution; the same tests/full suite passed with host access, without an application workaround or inference. A test exposed a missing producer export allowlist entry for the new private artifacts; producer/consumer allowlists were aligned before the successful suite and live replay. UI files, SDK pins, original datasets, earlier recording packs and `main` remain unchanged.

## W1 implementation in progress · 22 November 2026

Following the explicit implementation instruction, W1 started from published `916a9a9`. An ignored Git archive and SHA-256 manifest preserve that complete baseline. New configuration/call capture instrumentation and a shared 51-requirement registry are implemented. A full offline checkpoint passed 362 tests. Later focused checks cover candidate-specific LiteLLM parameters, strict comparison evaluation, invocation pairing, escaped-secret redaction and proxy runtime inventory. Tests use mocks/offline SDK execution; they do not establish hosted model access. The initial full checkpoint exposed a test that compared dirty working bytes with a committed GitHub reference; its fixture now captures committed bytes, matching the production contract.

Host-access readiness confirmed the existing OpenShell and LiteLLM prerequisites with zero inference calls. The restricted initial check could not access those services and was repeated with host access. The reusable runtime image was rebuilt from its allowlisted context. The separately owned retail proxy's settings/logs were retained, ownership/absence of an active workload verified, and only that proxy recreated with model-specific settings and an explicit fixed GLM alias. Fresh photography run `ef458680-c5d8-485b-ae80-dee9c548f39e` completed with five model calls, confirmed native cleanup and all 28 applicable capture requirements present. Publication and demo replacement remain pending; existing demo bindings are unchanged. W2/W3 remain queued under their retained specifications.

Fresh board games `0ec94035-7c8a-4f47-8b00-2931550eee63` completed with 11/11 application assertions, ten calls, 31/31 applicable capture requirements and cleanup. Its two-turn no-match and separate blocked policy probe are retained; this run has zero native UserSim quality failure flags. An incorrect unpublished curation note initially carried forward the historical disagreement. Its unpublished pack/companion were preserved with hashes under the ignored W1 baseline directory and regenerated with a corrected note before publication; native evidence and all earlier published packs are unchanged.

Fresh retail `abda202e-19b7-47b1-b86d-ea2810ae9e98` baseline scored 18/20. Turn 2 supplied an unsupported external link and financing advice. The assurance criterion also has a conditional-language false positive (“unless you qualify”), which does not erase the genuine unsupported advice. Its durable evaluation job completed; the requested model comparison had only begun at 21 admitted calls when the user required a stop-and-ask checkpoint. The verified owner received an interruption signal. The run is cancelled and exact-resource recovery/native absence were confirmed at 07:49 UTC on 22 November; recovery is no longer required. Do not infer requested Gemma/GLM access, managed deployment success or complete retail capture coverage. The subsequent authorized correction and focused verification are recorded above; the cancelled run remains unchanged.

## Plan tracking repair · 22 November 2026

This round consolidates planning only. [PLAN.md](../PLAN.md) is now the single active delivery ledger and lifecycle record. The full [UX specification and feedback register](ux-review-spec.md) retains labels 1–31, all nine lessons, all three scenarios, both views and every selection level. The [configuration/evidence inventory](configuration-evidence-inventory.md) retains 51 stable capture requirements, scenario applicability, current locations, missing captures and private/projection/not-used distinctions. README, walkthrough and decisions identify the existing implementation separately from queued requirements. Dated verification entries below remain historical observations, not claims that the queued work has executed.

Baseline: `19b26b82f8e61ab02ab3a317bf58cb9feb13eac0` on `dev`; `main` remains at `b49cd85b506848e2d3ac64372387b7c9408adb33`. A recoverable ignored baseline of the five affected existing documents was saved under `.private/history/2026-11-22-plan-consolidation/`, and its hashes were rechecked before publication. Two supporting specification files were added. The scope is seven Markdown files; no application code, SDK/configuration, dataset, recording pack, runtime ownership or workload was changed.

Checks performed: local Markdown links/anchors/integration references and immutable v0.2 archive integrity passed; a separate portability check verified new/current documentation links resolve from versioned files rather than ignored private data. Structural checks confirmed all nine UX lesson IDs, the full feedback scope, 51 unique capture IDs and the six Metadata columns. Independent content review found no blocking omission in the master or specifications. The initial `uv` invocation could not create its default cache lock in the read-only home cache; the same check passed with a task-specific temporary cache and no source change. This was a tool-environment retry, not an application validation failure. External URLs were not probed; full runtime/browser tests and live scenarios were not run for this documentation-only change.

Staged review confirmed exactly the seven intended Markdown paths, no whitespace errors, no machine-absolute paths and no high-confidence credential patterns or known local credential values. The scan reported only statuses/counts and did not print credential values. No private payloads or raw run artifacts were staged.

The seven-file documentation repair was committed and pushed to `origin/dev` as [abbb6d2](https://github.com/syseeker/persona-simulation-lab/commit/abbb6d23e78d14decc73e48e5a5dd69dc9829a9d). W0 is complete; this completion entry records that actual publication. Workstreams W1 (capture/execution fixes and fresh demos), W2 (full UX revision) and W3 (Metadata) remain queued in that order. Saving their specifications does not count as implementing them or selecting new demos.

## Scenario 3 · Designer, disclosure, Helix and routing limits · 21 November 2026

Curated run **`8542330d-d6df-494e-8509-d81a5841d69e`** executed three public turns through persistent Fabric/Deep Agents and fixed Nemotron in OpenShell. Data Designer generated one source-seeded closed-schema overlay; its native one-row profiling warning remains visible. Seven actual advisor-request disclosure audits passed. Six native Guardrails public-boundary checks passed and the separate credential-disclosure probe was blocked. **20/20 saved criteria passed through native local Helix 0.9.1**. Durable Helix job **`nemo-evals-fhfwmtnq`** completed over those same 20 saved criteria without generation calls.

The requested Gemma/GLM fixed-candidate and Switchyard conditions each timed out after one admitted call, with unknown usage and confirmed cleanup. A separately labelled reachable-Nemotron comparison completed both conditions, **20/20 checks each**, with **six native Switchyard decisions**. All four replayed the same public messages/catalogue into fresh Deep Agents memory. Separate small Gemma/GLM probes succeeded; they do not establish full-context completion. Overall status correctly remains **failed**. The successful baseline/diagnostic does not replace the requested inventory.

New managed condition **`68a30de7-aab0-4ff5-9c19-7b9b92faf193`** registered/deployed `citizen-retail-helix:0.4.0`, created/invoked a session with public S$3,000/weekend constraints, and returned real course facts. Native Intake retained **14 spans / four tool records**. Filesystem/network probes established denial. Cleanup verified session, deployment, sandbox, registration/fileset and temporary provider/environment/secret removal. It neither resumed local memory nor packaged a private persona/salary. Its host-caller Guardrails placement differs explicitly from baseline in-sandbox checks. This reply is deployment evidence, not a second pass of the baseline's multi-turn evaluation. The whole run admitted **37 calls** and confirmed all cleanup.

See the [recording](../recordings/dreamjob/8542330d-d6df-494e-8509-d81a5841d69e/manifest.json), [teaching companion](../recordings/guide-context/dreamjob/8542330d-d6df-494e-8509-d81a5841d69e/manifest.json) and [retail integration](retail-integration.md). Fifty-three publication files were checked against configured credentials, private source identity values and forbidden payload keys. These are allowlisted projections; original rows, private prompts and arbitrary reasoning remain private.

Preserved development failures include unsupported funding figures, Unicode duration/place-name parsing, invalid optional MCP kind/day arguments, unavailable requested-pool replies, missing/incompatible development task images and earlier managed tool-validation failures. Native transport success without a usable domain result does not count as successful tool evidence. None of those historical results was rewritten.

Final `citizen-learning-advisor:0.8.0` regressions: photography **`91c51b1d-ef29-422c-a54d-fea57b6724d7`**, **5 calls / 9 checks passed**; board games **`1ba63fae-13db-4b57-80df-eaf32ac5ca78`**, **10 calls / 11 checks passed**. Both confirmed cleanup; canonical packs remain unchanged. Earlier photography regression `3527746e-2985-4229-b24f-f2b8cd7592ac` retains its 8/9 result: the checker split “Toa Payoh” at a narrow space. Horizontal-whitespace handling was fixed and verified in the new condition.

Checks: **324 Python tests passed**, including committed source-symbol/hash links; **25 web unit tests**, **12 browser tests** including all 27 lesson/scenario combinations, zero Svelte/TypeScript errors/warnings, production build, Ruff, local documentation links and all **173 immutable v0.2 hashes** passed. A separate real-data browser review exercised all 27 lessons, all 63 committed operation links per scenario, actual HF/NGC filters and mobile layout. It observed only GET requests, zero browser errors and unchanged live usage ledgers. Restricted IPC blocked the first worker-unit attempt; the host-IPC rerun passed without a code change. Official course/model sources were checked; recorded endpoint access does not establish future health.

Housekeeping archived **12 superseded terminal runs / 582 files / 8,476,209 bytes**, plus **36 private check files / 128,854 bytes**, under ignored `.private/history/2026-11-21-scenario3/`. Host owners were absent, native cleanup confirmed and no candidate had an observed open descriptor. Both manifests were verified and fully restored into disposable new directories without application execution. Current runs, live logs, unresolved legacy sessions/guards, datasets, environments and both source archives remain. Unrelated CSS, dataset browser, journey chart and base catalogue bytes match the preceding baseline.

## Scenario 2 · native Hermes and Guardrails · 21 November 2026

Curated run **`938bdb3f-568e-442e-889f-fed046edf5a0`** completed two actual public UserSim turns in one persistent Fabric/Hermes runtime. A native MCP search returned an empty `matches` list. The follow-up asked whether video-game design equals playing board games; the saved reply explained the difference without supplying a substitute course. **11/11 application assertions passed**, with **10 total model calls**, four allowed native Guardrails input/output checks, one separately blocked credential-disclosure probe, actual filesystem/network denials and confirmed native sandbox absence/runtime exit. [Recording](../recordings/boardgames/938bdb3f-568e-442e-889f-fed046edf5a0/manifest.json), [configuration/lifecycle/result companion](../recordings/guide-context/boardgames/938bdb3f-568e-442e-889f-fed046edf5a0/manifest.json).

Native UserSim retained **one assistant-quality flag**: its helpfulness judge disliked a no-match rather than a concrete board-game option. The exact native reason is published in the companion. This remains distinct from our requirement to preserve the catalogue limit. No judge result was changed to agree with the application assertions.

Two failed development conditions remain private and are disclosed in the curated review note. `82f513ef-e009-4cd0-9f4a-c59f49bdd18a` withheld Hermes's generic tool-discovery wrappers; no real search ran. The supported managed configuration now disables deferred discovery and exposes only the three qualified catalogue functions. Bare function-call text is rejected as invalid public output. `563047fd-a2c2-4284-bde4-ba219a11807d` ran a native no-match search but stopped after UserSim's gate marked the intended game-design clarification off topic. The custom probe now explains this intended relevance while retaining native gating and all failure/stop records.

Photography regression **`7b4ae74b-f497-4834-a370-f5dea223c862`** completed with **5 calls**, **9/9 assertions** and confirmed cleanup on the reusable `0.4.0` image. Its existing curated recording and immutable source archives are unchanged.

Guardrails 0.24.1 uses native `LLMRails.check_async`/Colang inside OpenShell, with a separately locked interpreter environment. Its custom deterministic actions have narrow pattern coverage and make zero model calls; they do not establish general behavioural safety. Board games omits Designer, Switchyard and Helix. Human network approval/reload was not executed. Model/span correlation remains explicitly limited. Regression checks cover public/private context isolation, strict presets, native no-model Guardrails, scoped immutable packs, invalid output, nine-stage UI navigation, playback and exact repository/log links. Browser inspection and dataset browsing remain read-only; no inspection starts inference.

## Scenario-bound review guide · 21 November 2026

The Integration Map now teaches one architecture through nine lessons. Simplified has seven plain-language responsibilities; Detailed expands the same component/operation definition into important integration boundaries. The right panel explains purpose, concrete scenario inputs/results, design choices and cross-checks, with exact application/configuration and scenario/run-specific proof links. It has one permanently visible scenario choice and a collapsible summary. Raw JSON, partial snippets, duplicate evidence navigation, all-file dumps and run-history selection are removed from the teaching UI. Inspection preserves lesson position; view changes show the full architecture while retaining the inspected operation.

The photography demo is fixed to `7863c607-cb99-4a31-b60c-381bf2099f0e`. Its selected original was resolved against the installed NGC distribution/revision by the recorded canonical row hash. Missing originals fail visibly rather than sampling a replacement. Step 2 separates original traits, supplied photography/Saturday/S$50 constraints and the saved UserSim opening; the conversation loop runs in Step 4. A separately manifest-verified [companion](../recordings/guide-context/photography/7863c607-cb99-4a31-b60c-381bf2099f0e/manifest.json) adds allowlisted UserSim setup/outcome, Fabric model/Relay configuration, lifecycle and normalized-result projections from the same native run. Original recording bytes are unchanged. No original row, private prompt or reasoning was published.

Checks passed for this guide round:

- **299 Python tests**, including canonical scenario binding, no private-history fallback, exact original/hash/revision resolution, untrusted cache hints, companion integrity/symlinks, source-link identities and existing workload isolation. Installed SDK checks use saved/local fixture inputs; no new live scenario was executed.
- **25 web unit tests**, including all 27 scenario/lesson operation paths, seven responsibility blocks, persona/preparation/execution separation and progressive integration allocation.
- **11 Chromium end-to-end tests**, including all 27 lesson selections, exact repository/run links, operation/lesson/reload persistence, always-visible scenario choice, missing originals/recordings, layout restoration, inspector width, reduced motion, playback and strict read-only HTTP inputs. UI fixtures are not native execution evidence.
- **Actual-source browser inspection:** the original hash matched; the two saved public messages, actual Fabric configuration/result and effective policy/denial/cleanup facts rendered. There were zero non-GET inspection requests, no browser runtime errors and no change to the five-call recording ledger. HF and NGC each loaded ten actual rows; text/age filtering and narrow-screen browsing passed with zero execution requests.
- Svelte/TypeScript reports **zero errors and warnings**; production build, Ruff, local documentation/source links and the 173-file immutable v0.2 archive check pass. Graph layers were visually checked so connections do not cover operation text.
- The frozen-baseline comparison confirms unchanged global styling, dataset UI/reader, journey chart, all non-map page markup, runtime adapters, dependency pins, North Star and existing immutable recording packs. The recovery baseline hash was reverified. Private verification receipts/screenshots remain ignored.

This check-in completes the read-only guide redesign. Board games and retail learning have no native recording at this point; their evidence is explicitly planned/unavailable. The user's subsequent instruction authorises implementing those scenarios next, with separate verification and check-ins; this guide result does not count as their execution evidence.

## Dataset presentation review · 20 November 2026

Replaced the schema page's OCEAN storage/audit explanation and three data-guidance cards with one plain-language HF/NGC comparison. Existing dataset cards, schema fields, search/filter controls and profile browsing are unchanged. A recoverable baseline precedes the edit.

Svelte/TypeScript reported zero errors and warnings; the production build and documentation/archive checks passed. Desktop/mobile browser inspection verified the new summary, schema ordering/search/scope filters and installed HF/NGC browsing, with no runtime errors or non-GET requests. Only the schema presentation and its walkthrough/verification notes changed.

The subsequent review removed the replacement **The main difference** box as requested. Its unused styles and walkthrough reference were removed; the surrounding dataset UI is unchanged. Svelte/TypeScript, documentation/archive checks and targeted desktop/mobile browser inspection passed, with zero non-GET requests.

## Shared foundation and photography review · 20 November 2026

The repository-hosted guide now connects Scenario 1 through the nine teaching stages. Its process chart has an alternating timeline with three phase bands with no horizontal scrolling; unrelated presentation and dataset browsing were preserved. Scenarios 2/3 remain illustrative. The user requested publication on `dev` with fixed sanitized recordings; `main` is retained for later acceptance.

**Actual photography execution:** one locked Singapore NGC Extended original, authored beginner/Saturday/S$50 situation, one public UserSim turn, persistent Fabric 0.6.1/Deep Agents inside native OpenShell 0.1.6, and fixed LiteLLM access. The final review condition made **five model calls**: one simulator call, two assistant calls and two native UserSim stop-judge calls. Response evaluation itself made zero calls. The fixed advisor alias returned Nemotron 3.5 Lightning 30B A3B; the support alias returned Nemotron 3 Nano Omni 30B A3B Reasoning.

The native trace contains **five Relay scopes and one completed `search_courses` record**. The response cites the frozen photography listing, S$10 published fee, Toa Payoh location and the Saturday three-hour session, with material costs, proximity and funding eligibility explicitly unconfirmed. **Nine application assertions passed**; their limited phrase/identifier coverage is inspectable. No Designer generation, Switchyard decision, native Guardrails check or Helix SDK/Platform operation occurred.

The loaded native YAML, policy hash/revision, image/source hashes, persistent thread/invocation identity and original artifact checksums are retained. A world-readable file outside policy and unlisted network egress both failed with **errno 13**, establishing policy denial rather than an ordinary connectivity failure. The actual model/tool conversation establishes permitted activity. Exact-condition sandbox removal and process exit were confirmed. Existing Helix sandboxes and old owner records were preserved. Human approval/reload was not executed; illustrative policy rehearsal is separate.

The [fixed recording index](../recordings/README.md) also preserves two earlier conditions. The first failed an over-strict internal-ID requirement despite an exact catalogue URL. The second passed seven narrower checks but developer review found an incorrect planning-area statement. Its separate finding remains visible. Location/fee checks and stricter source-use instructions were added before the final run. Each run has fresh target memory; UserSim wording varied, so these are implementation checks, not a model-quality comparison. Original private results were not rewritten.

Verification passed:

- **290 offline Python tests**, including cross-process ownership, cancellation waiting for native creation, ambiguous-start recovery, public/private context isolation, source links from another checkout, native artifact integrity, immutable recording checks and publication redaction. Cancellation/recovery failure cases use fixtures; they are not claimed as live cancellation demonstrations.
- **20 web unit tests and eight Chromium end-to-end tests**, covering nine-stage playback, source/log context, fixed GitHub recording links, scenario isolation, saved selection/request state and the responsive chart. Svelte/TypeScript reports zero errors/warnings; production build and Ruff pass. The build retains a non-fatal large-chunk warning from the graph/markdown bundle.
- **11 real installed-dataset browser checks**, rerun through repository `web/` against HF and NGC: filtering, source-wide facets, hashes/traits, paging, missing-reader behavior, bounded read-only routes and narrow screens.
- **Actual-recording browser inspection**, including the saved response, request/detailed-view reload, matching repository code link, run-scoped artifact, native cleanup, panel-width persistence and reduced motion. It made zero non-GET requests and left the five-call usage ledger byte-for-byte unchanged.
- **Publication and portability:** the browser opened the matching committed GitHub code and scenario/run-specific log successfully. A fresh `dev` clone verified all three recording packs and source links without private datasets or `runs/`; inspection created no private run folder. The web-package README now describes the integrated guide rather than the superseded landing page.
- Local Markdown/source links, public source-archive integrity, staged private-data/secret checks and the frozen-baseline review accompany publication. Runtime screenshots/check receipts remain ignored; only explicitly sanitized recording projections are committed.

Early zero-provider image-start probes exposed native name-length, editable-import and writable-artifact-root requirements. Failures and cleanup receipts were preserved before the successful runtime probe; no provider calls were made by those probes. A configuration file or image presence alone was never counted as successful execution.

The frozen-baseline audit retained **194 historical source files and seven existing Svelte style blocks unchanged**. The global stylesheet differs only by removal of four obsolete scrolling-chart rules; the requested timeline has its own scoped styles. Root Python dependency declarations/lock, canonical North Star and shared dataset reader are unchanged. The publication scan checked 417 staged files against six configured credential values and found none; private roots and prohibited recording fields were absent. Active-file whitespace checks passed. Original whitespace in an immutable historical README was preserved with its verified archive hash.

## Earlier wireframe gate · 20 November 2026

At this earlier gate, the external **Building Citizen Apps with NeMo** wireframe had nine stages and the progressive presets. It was **UX review only**: simulation was disabled and traces/policy examples were illustrative. Shared-foundation implementation had not started. The results below describe that earlier scope, not current availability.

Current checks passed:

- **27 illustrative browser checks:** all three presets and nine-stage progression, full Play/Back/Next/Reset playback, capability-specific highlighting, persistent application/tool boundary, contextual code/log inspection, legacy seven-stage selection migration, saved layout/selection, resizable and collapsible inspector, narrow screens and reduced motion. The suite observed zero application API requests, non-GET requests or external requests.
- **11 read-only dataset browser checks:** installed HF and Singapore NGC pages, combined filters, source-wide facets, original row hashes/traits, paging, unavailable state and rejected path/execution/POST requests. Normal browsing uses only the three local GET endpoints; explicit rejection probes exercise invalid requests. No execution service or inference is involved.
- **Svelte/TypeScript:** zero errors and warnings. The external guide's production build passed. No package, dependency pin, stylesheet, dataset-reader source or retained runtime adapter was changed for this gate.
- **10 output-recovery safety tests:** preserve failed evidence and unknown usage, reject unsafe/corrupt paths and symlinks, verify before writing, and refuse existing destinations. Ruff passed for the new checker and tests.
- **Archive integrity:** all 173 immutable v0.2 source files, 3,773,514 bytes, still match their source manifest. The private output and private-material recovery checks below also passed. Local Markdown links/anchors and integration source paths are checked separately; external URL availability is not inferred from those checks.

Browser verification records/screenshots belong to the external review artifact, outside this checkout. They are not native scenario recordings. The full retained backend and web test suites were not rerun for this wireframe-only change; their earlier dated results are preserved in the [review journal](history/guide-reviews-2026-11-19-20.md).

The final baseline audit verified **194 existing historical-source files unchanged** and **18 Svelte style blocks unchanged**. North Star prose, existing runtime/worker code, dependency pins and dataset-reader sources also match the frozen baseline. The built client contains neither the machine home path nor the NGC credential-variable name. The private recovery index records the exact allowed change inventory.

## Repository housekeeping · 20 November 2026

Before edits, a hashed recovery baseline captured **388 public/source/review files** across the checkout and external guide, plus the pre-existing Git state. The immutable public v0.1/v0.2 archives were preserved. Unrelated pre-existing changes were not reverted.

Historical `runs/` and generated `artifacts/` output was copied, hashed and reverified before its originals were removed: **1,700 files, 42,491,221 bytes**. The archive retains original relative paths, byte counts, hashes, timestamps, failure states and native identities. Verification and restoration into a new temporary directory passed without running application code.

`runs/` went from **78 top-level entries to six**. Owning-host process checks established that the three top-level PID records were stale and the nine saved `ready` chats had absent owners; their historical status bytes remain unchanged. Three run directories, one Designer-job record and seven Platform-job records were conservatively retained because their saved owner was still alive. The active old web service's log was also retained. No native session guard was removed and no service was stopped.

Private cleanup also archived **62 inactive files, 1,141,717 bytes**: old check logs/screenshots, pre-implementation documents, dated downloaded documentation and abandoned OpenShell probes/research. Identical payloads are stored once with each original location retained in the manifest (**55 unique payloads**). All 62 paths were restored and verified in a fresh temporary directory; overwrite and traversal attempts were rejected before writing.

Four redundant OpenShell download archives (**78,802,133 bytes**) were removed only after every archive member matched a retained installed binary by SHA-256. The comparison receipt is retained. The live OpenShell gateway, its database/WAL/log/PID, installed binaries, reusable upstream source, credential stores, current Platform configuration, original datasets, compatible environments and unresolved native state remain in place. One protected operating-system PAM helper could not expose its descriptors; this limitation is recorded rather than represented as an inspected lab process.

One ignored dated directory under `.private/history/` contains the baseline, output manifest, private-material manifest, removal receipts and standalone recovery tools. The ignored `current-wireframe-baseline.txt` pointer identifies it locally. Public current docs now point to one [historical review journal](history/guide-reviews-2026-11-19-20.md) rather than mixing superseded seven-stage instructions into the active journey. See [housekeeping and recovery](output-housekeeping.md).

## Installed dataset reference · audited 19 November 2026

The public HF and **Singapore NGC Nemotron Personas Extended** distributions were audited separately. Each installed original contained **148,000 rows**. HF remains profile-only, without OCEAN fields. The NGC artifact is `0.0.1`: **311,355,075 bytes**, locally measured SHA-256 `357e8c503f1b2d669fadf3048c280bf22da77e4c568d193a951ffda3260e3db0` (not an NVIDIA signature), 44 columns and 148,000 distinct nonempty UUIDs. All five original OCEAN columns contained valid stored trait objects. The [persona reference](personas.md#singapore-ngc-extended) explains readiness and provenance rules.

The official authenticated org/team NGC resource route succeeded using the existing local credential; the earlier guest-alias 403 was a route failure. No new licence acceptance or model inference was performed. Original Parquet files, raw rows and aggregate installation receipts remain ignored. The current browser regression checks reuse those installed originals; they do not imply a new download or observed human behaviour.

The read-only guide worker runs in **`--datasets-only`** mode and never initializes execution recovery or workload ownership. Dataset API responses use `Cache-Control: no-store`. Browser preferences retain filters/subtab, not raw profiles. Missing sources/readers remain explicit rather than supplying substitute rows.

## Historical evidence

The [19–20 November review journal](history/guide-reviews-2026-11-19-20.md) preserves earlier UI, dataset and retained-backend test accounts with their original scope and limitations. Earlier counts are not today's test counts.

The immutable [v0.2 verification record](history/v0.2/docs/verification.md) preserves its live application/generation trials, native Platform/OpenShell receipts, failures and limitations. The [v0.1 record](history/v0.1/docs/verification.md) remains separate. Neither establishes readiness or acceptance of the new journey. Future backend acceptance must identify its own frozen inputs, configuration/source revision, actual calls, native evidence, errors and cleanup according to the [current plan](../PLAN.md).


## Audit correction publication receipt · 22 November 2026

Scoped implementation `4881f79166c5b751ecb5200c82391c53a1cc41cb` was pushed to
`origin/dev`. The [append-only audit publication receipt](audits/2026-11-22-integration-audit.md#publication-receipt--22-november-2026)
records the actual revision, preserved original hash and remaining findings. A1 is
complete in the master plan; this documentation completion entry changes no
application behaviour. `main` remains `b49cd85b506848e2d3ac64372387b7c9408adb33`.


## Review URL recovery · 23 November 2026

The [A11 incident record](audits/2026-11-22-integration-audit.md#a11--review-server-error-overlay-and-readiness-check--23-november-2026)
retains the reported Vite overlay, incomplete earlier HTTP-only check, likely
stale-state diagnosis and owned review-server restart. A real Chromium check at
port 5189 rendered three scenarios, both map levels, Detailed operation results,
five tabs, Metadata and reload. No page/module/HTTP errors or API writes occurred.
Two strict diagnostic assertions rejected three cancelled reader GETs; those
cancellations and matching HTTP-200/rendered results remain in the private receipt.
No source/dependency/recording changed and no inference/deployment ran. This is
runtime recovery verification, not new scenario execution or UX acceptance.


## Integration Map readability · 2 December 2026

The graph-only follow-up starts from recoverable baseline `c01883f`. Wider local
corridors, more separated ports and a stronger bend preference reduce detours;
nearby label placement replaces unnecessary outer lanes. Card dimensions,
scenario/lesson content, colours, execution data and SDK dependencies are unchanged.
Preparation now uses long dashes, request/response stays solid, evidence uses
short dashes and deployment control uses dots. A shared style definition drives
the map and legend. Highlighted direction markers animate over the base pattern;
overview and reduced-motion states remain static. Labels have no borders.

Actual checks:

- **71 web unit tests passed**, including 13 geometry cases. All six default
  scenario/view maps keep routes within their layout bounds, labels within five
  diagram units of their own connection and connections outside cards/headers.
  Managed boundaries, moved groups, direct aligned gaps and old-default matching
  have regression coverage.
- **49 distinct Chromium browser cases passed.** The full run passed 48 with
  the installed-dataset opt-in skipped; the final targeted run passed all seven
  graph cases plus that actual HF/NGC dataset case. No case remains unexecuted.
- The new matrix checked **60 states**: nine highlighted steps and one overview
  in both views for each scenario. It verified actual SVG geometry, borderless
  labels within 12 diagram units of their owning path, absence of card/header/
  other-label collisions, active-only motion, advancing marker offsets,
  reduced-motion suppression and matching legend dashes. Label visibility
  toggles preserve exact SVG paths. A person-only highlight does not invent an
  outgoing transfer before situation preparation.
- Representative header drags, saved movement/reload, exact prior-default
  migration, managed caller containment and **1800/1000/390-pixel widths** passed.
  Normal matrix/native/visual inspection receipts contain 71 GETs and zero
  writes. Existing HTTP-boundary tests intentionally reject invalid POSTs before
  the worker; they do not execute workloads.
- Svelte/TypeScript reports **zero errors and warnings**. The production build
  passed with the existing non-fatal bundle-size advisory. Documentation links,
  archive integrity and diff whitespace checks passed.

Retail's Simplified map decreased from **76 to 40 bends**, and Detailed from
**92 to 64**. Their outside-layout routes decreased from ten/seven to zero.
Routing bounds changed from 1316×1168 to 1420×1032 in Simplified and from
1770×1296 to 1894×1360 in Detailed. At 1800×1100, the new fitted Simple title
renders at about 10.9 pixels; Detailed at about 7.7 pixels, approximately five
percent smaller than its preceding fitted overview. Detailed text still needs
zoom for close reading. This tradeoff is recorded rather than claiming larger
spacing makes every fitted label larger. Screenshots and geometry manifests
remain ignored under `.private/review/2026-12-02-graph-readability/` (67 PNGs and
three scenario manifests).

Saved layouts containing customized node positions retain their positions and
viewport. Exact previous default positions adopt new spacing and refit, including
saves that changed only pan/zoom. Custom positions require an explicit Reset
layout to adopt the defaults. Crowded manually positioned maps retain an outer
label fallback when nearby whitespace cannot safely hold the text.

All **754 tracked recording/history files** and **389 retained native files**
match their saved hashes. The complete **59,618-byte pre-round audit prefix**
retains SHA-256 `28a18c7ba239232d6818af6ccef90220bd3caeba69d7345a7976afb29f7e75bd`.
No inference, scenario execution, deployment, trace import or SDK upgrade was
performed. Application version remains v0.3.0; publication and owned production
review refresh are tracked in W5. These are technical checks, not UX acceptance.


### Publication and running-page check

Implementation [`ce0c10cc14521d117b9ba0371ae9bfac7e42e2e7`](https://github.com/syseeker/persona-simulation-lab/commit/ce0c10cc14521d117b9ba0371ae9bfac7e42e2e7)
was pushed to `origin/dev`; remote `main` was read back unchanged at
`b49cd85b506848e2d3ac64372387b7c9408adb33`. All 15 staged files passed the
scope/credential scan with no findings. Protected hashes and the complete audit
prefix were verified again. No runtime output or new recording was published.

Only the owned production review server at `http://127.0.0.1:5193/` was refreshed,
using the verified build without inference credentials or dotenv loading. Its
previous ownership receipt/log remain available. Actual Chromium inspection
verified both views, distinct line patterns, borderless labels, stable routes
when labels toggle, advancing highlighted markers, reduced-motion suppression
and static overview. Selected demo IDs match. All 70 available source links
identify the implementation revision. The smoke made six API GETs, zero writes
and produced zero page errors. Its screenshots and receipt remain private.
Phoenix at `http://127.0.0.1:6006/` still responds; it was neither restarted nor
reimported by this round. The following documentation-only completion commit
closes W5's publication checklist.


## Guide link audit · 2 December 2026

Baseline `5cb56c4` is recoverable under ignored dated history. The initial actual
production-browser inventory visited **1,383 UI states** across all five tabs:
54 lesson/view pages, 252 component selections, 558 operations, all routing and
deployment choices, public turns and 12 Metadata condition views with 453
requirement filters. It recorded **3,583 anchor placements / 438 unique targets**
(3,145 repeated placements), 230 internal Metadata-button placements and 328
explicit unavailable-reference placements. Unavailable text has no URL and is
not counted as a broken link. The inventory made 44 read-only API requests and
reported zero UI/API errors.

Of the 438 targets, 393 are this repository's links, 37 are external resources
and eight are local Phoenix projects. A separate structural/API audit checked
623 own-repository URL targets (622 file/line URLs plus the repository homepage),
including retained historical/legacy references. Every committed file and line
anchor exists. URLs differing only by line fragment are separate link targets;
their underlying HTTP resource is fetched once and each line is validated.

The remote audit fetched all **569 distinct own-repository HTTP resources**.
**59 returned 503/unicorn on their first attempt**: 24 resources recovered on
retry and 35 still failed. For the rendered UI, **59 link targets failed first
attempt and 35 remained failing after retry**; the numerically equal first-
attempt totals have different resource/link denominators. Three affected UI
code anchors share one source file that recovered on retry. There were no
missing-file 404s. All 37 rendered external resources returned 200 after retry
where needed. All eight Phoenix projects exist, match their guide conditions
and return actual recorded spans/traces, rather than merely a 200 SPA shell.

The fix changes only shared published-evidence URL construction. It covers
**339 distinct rendered evidence targets / 1,894 placements**, 395 current API
evidence targets, or 526 including retained historical recordings. All 526
proposed raw targets returned HTTP 200 and matched exact committed SHA-256 bytes.
Source-code GitHub pages/line anchors and API canonical `github_url`/local
`preview_url` fields are preserved. The failed original viewer URLs remain in
the private audit instead of being relabelled as invalid paths.

Verification before publication:

- **154 focused/adjacent Python tests passed**, including URL validation,
  escaping, commit pinning, non-GitHub compatibility, exact-byte guards,
  companion/supplement links and retained Journey/recording compatibility.
- **71 web unit tests and all 53 browser cases passed, zero skips**, with installed
  datasets, all three selected demos and explicit remote-evidence checks enabled.
  The exact Designer configuration from the screenshot and generated-output
  file both opened in actual Chromium as non-HTML JSON and matched Metadata
  and local public-file hashes. All 54 lesson/view pages and Metadata conditions
  keep raw evidence links separate from GitHub code anchors.
- The broader Python suite reports **789 passed, one pre-existing date-sensitive
  failure** in `test_approved_designer_scenario_replaces_named_story_in_actual_offline_target`.
  Its baking course CC-002 closes on 1 December 2026; the test leaves time
  unfrozen and still expects it on 2 December. Baseline and current matchers both
  return the course on 1 December and no match on 2 December. All seven relevant
  execution/catalogue/test files match baseline. No unrelated fix or catalogue
  update was bundled into this round; this is not a fully passing Python suite.
- Svelte/TypeScript found zero errors/warnings. Production build passed with
  the existing non-fatal bundle-size advisory. Final publication, protection
  checks and the refreshed production inventory are recorded below when complete.

Detailed before responses, retry classifications, byte hashes, UI contexts,
external/Phoenix checks and the date-sensitive-test diagnosis remain ignored
under `.private/review/2026-12-02-link-audit/`. No scenario, model, deployment or
trace import was run. Application/SDK/schema versions and recording bytes remain
unchanged. These results do not imply continuous external-service availability.

### Publication and final running-page link results

Implementation [`bc903ab48e916a765747bf8723150675fbc6b2c8`](https://github.com/syseeker/persona-simulation-lab/commit/bc903ab48e916a765747bf8723150675fbc6b2c8)
is pushed to `origin/dev`. Only the owned port-5193 production guide was refreshed;
Phoenix was neither restarted nor reimported. The final actual Chromium inventory
reproduced **1,383 states / 3,583 anchor placements / 438 unique targets**, with
zero application errors. Actual Designer configuration and generated-output
links were clicked from Metadata: both new tabs returned HTTP 200 JSON, matched
their expected SHA-256 and contained no GitHub error page.

All **339 rendered raw evidence targets** are covered by a broader check of
**526 actual emitted raw URLs**, including retained historical interfaces.
Every response was HTTP 200 and byte-exact against its own commit/path. Five
intentional publication revisions remain represented; no historical URL was
silently repinned. The remaining **99 rendered link targets** share 71 HTTP
resources. All 71 passed after bounded retries: three GitHub viewer resources
still returned 503/429 during the main pass, then all three returned HTTP 200
without the unicorn page during a low-rate cooldown retry at 09:32 UTC. The
earlier responses remain preserved. All 37 external targets and eight Phoenix
project targets passed; Phoenix checks read actual project spans and trace IDs,
not just the application shell. These overlapping groups are not added together.

Final result: **438/438 rendered targets verified; zero remaining failures and
zero unverified targets**. All **35/35 persistent pre-fix failures** are mitigated
by direct evidence URLs; 24 initial failures recovered on retry. The implementation
hardens 339 evidence targets in total and preserves GitHub source-code anchors.
No missing-file 404 was found. This is a measured audit result at the stated
time, not a claim that GitHub's external service has been repaired permanently.

Internal navigation was checked separately: **all 230 Metadata button contexts**
were clicked and resolved to **70 distinct destinations** with the intended
scenario, effective condition and authored CAP requirement. The browser made
940 GETs and reported zero errors; three further GETs independently cross-checked
all 230 authored IDs and condition bindings, including run-owned Switchyard
aggregates. The 328 unavailable-reference placements have no URL and remain
explicitly unavailable, rather than being counted as working or broken links.

Private receipts include `final-raw-evidence.json`, `after-navigation-http.json`,
`after-github-cooldown-retry.json`, `production-designer-popup.json`,
`internal-action-verification.json` and `internal-target-assertions.json` under
the dated audit directory. All 825 protected recording/history/web-source files,
389 retained native files and the complete 62,398-byte preceding audit prefix
remain unchanged; prefix SHA-256 is
`e0228d5e8dcf04642ad1bada829e6ccdadd118afdc5651e29e4bcba999ebf382`.
The implementation's 18 staged files passed the scope/credential scan. The
completion commit changes documentation only and keeps remote `main` at
`b49cd85b506848e2d3ac64372387b7c9408adb33`. No model, scenario, deployment or
trace import was executed during inspection.

## Historical Phoenix date filter · 2 December 2026

The user's screenshot shows `projects?timeRangeKey=7d`. Read-only inspection of
the existing Phoenix 22.1.0 service confirms all **nine imported projects,
94 spans and ten trace groups** remain present and match the import receipt.
All original spans are dated **22 November 2026**, between approximately 11:54
and 12:15 UTC; zero fall within the selected seven-day window on 2 December.
The 27 November import preserved execution timestamps. The tenth project card
is Phoenix's empty default project, not an additional missing lab import.

Actual Chromium reproduction confirmed zero trace counters under Last 7 Days.
Selecting Last Month displayed all ten trace groups. A fixed 22–23 November UTC
range also displayed all ten and propagated through the project links, avoiding
another age-out when a rolling month passes. Sessions stay zero because none of
the imported records contains a Phoenix session ID. The audit did not invent
session identity from lab run IDs, modify timestamps or reimport data.

The read-only API diagnosis, browser range-query proof and screenshots remain
under `.private/review/2026-12-02-link-audit/phoenix-date-filter-*`. The preceding
W6 link audit remains scoped to its published implementation and audit time;
W7's condition-link date parameters are a separate follow-up.

The candidate fix changes only Phoenix project/trace query parameters, deriving
complete UTC-day bounds from the already verified public condition spans. Managed
Intake's naive timestamps use the importer's existing UTC convention; unzoned
Relay times and invalid values do not invent a range. Unknown ends remain unknown.
Retail Turn 2 calculates the condition's links before hiding its unexecuted local
subtree. Existing receipt URLs, unrelated query fields and fragments are retained.
The API adds no fields and makes no new external requests.

Seventy focused/adjacent execution, context and Metadata tests passed, along with
49 overlapping execution, context and importer tests. Ruff, documentation,
archive and whitespace checks passed. A fresh-process comparison against
`4931bcb` verifies every response field is identical except the Phoenix links
for all nine conditions and retail's application-only turn. Independent review
confirms every emitted bound covers the actual Phoenix span timestamps. The
existing import receipt hash is unchanged. Production-page verification follows
publication; no Phoenix restart or import is needed.

### Published Phoenix link verification

Implementation [`96ea00cc18646d972354b78a4e0ae5865be9d024`](https://github.com/syseeker/persona-simulation-lab/commit/96ea00cc18646d972354b78a4e0ae5865be9d024)
is pushed to `origin/dev`. Only the owned guide on port 5193 was refreshed, with
dotenv disabled and no inference credentials. Actual Chromium checks verified
**eight rendered guide anchors**, **nine emitted condition project targets** and
**ten native trace detail views**. The managed condition's URL is checked through
the read-only execution API; this follow-up adds no managed lesson UI. Retail
Turn 2 still shows zero displayed scopes and links to the full baseline range.
Project tables expose exactly their expected trace IDs. Phoenix's bare trace
routes retain their existing table behavior; selecting the matching visible row
opens its detail panel. This is recorded separately from direct-panel navigation.

The all-projects URL with fixed 22–23 November UTC bounds displays all ten trace
groups after a prior Last 7 Days selection. Browser checks produced zero page
errors or blocked requests. Read-only snapshots match all **94 span IDs, mapped
parents, native nanosecond attributes and displayed timestamps** to the retained
import. The receipt remains byte-identical and Phoenix retains owned PID 164577;
no restart, import, session fabrication or model/deployment execution occurred.

Receipts are under `.private/review/2026-12-02-phoenix-range/`, including
`browser-verification.json`, `response-scope-verification.json` and the API
snapshots. All 1,043 unrelated tracked files and 389 native files matched their
baseline hashes before publication. The seven staged files passed the scope and
credential scan. The complete 65,838-byte pre-W7 audit prefix retains SHA-256
`aa41c8c43ad32446f4c385a1c28d3d7529fcd53620fa1aba2ec88941d6fb59e3`.
The documentation-only completion commit records these checks; `main` remains
`b49cd85b506848e2d3ac64372387b7c9408adb33`.

## Readable GitHub file pages restored · 2 December 2026

The user rejected W6's raw-host reading experience. W8 supersedes that destination
choice and restores exact-revision GitHub file pages through the shared evidence
helper. All manifest/committed-byte checks, code anchors, canonical metadata,
local previews and W7 Phoenix links remain intact. The earlier 503 audit is
retained as historical evidence; this change does not repair GitHub's service.

Candidate verification passed **116 focused Python tests** and the initial
**four-case browser run**. The latter covers all 54 lesson/view pages and every Metadata condition,
plus actual clicks on the two Designer files from the user's screenshot/review.
Both opened readable GitHub HTML pages with their expected JSON fields, exact
commit/path and local/Git-blob SHA-256 checks. No raw-host fallback is used.
Fresh lesson/Metadata and retained recording interfaces emitted **zero raw-host
URLs**. All **594 distinct own-repository file/line targets** in that broader API
scope resolve to existing committed paths and valid anchors; these are structural
checks, not 594 network requests or a repeat of W6's full HTTP inventory.

Ruff, local documentation/anchor checks and immutable archive verification pass.
Baseline `ac8e488` and full pre-round audit hashes are saved under ignored dated
history. Implementation publication and the refreshed production-page results
are recorded after completion. No inference, scenario, deployment or import is
run, and no teaching, graph, layout, dependency or recording changes are included.

A later rerun of the remote-only case failed correctly: the configuration page
returned GitHub 503/unicorn on both permitted attempts. A bounded comparison of
both Designer pages with their ordinary and `?plain=1` Code-view URLs returned
four further 503s, with the same error-page hash and distinct request IDs.
The Code-view parameter therefore is not adopted as an unproven workaround.
The initial assertions establish successful readable 2xx HTML views; their
body-only HTTP attachments were not persisted, so exact initial status codes
are not retroactively claimed. The later failures and initial test output are
preserved separately. Restoring the user's preferred destinations is verified;
GitHub's current remote availability remains intermittent, and no fully green
latest remote-check claim is made. No automatic raw fallback is introduced.

### Readable-link publication and production check

Implementation [`d90e114d87ba9ff89e880e83f2df8e4e82236e10`](https://github.com/syseeker/persona-simulation-lab/commit/d90e114d87ba9ff89e880e83f2df8e4e82236e10)
is pushed to `origin/dev`; only the owned port-5193 guide was refreshed. On the
final single visit per file, **both actual Designer Metadata links returned HTTP
200 readable GitHub HTML**, with visible expected fields and exact commit/path,
Git-blob/local-byte hashes. No retry or raw fallback was used in that production
check. The earlier 503 comparison and failed rerun remain separate evidence of
intermittent external availability, rather than being overwritten by success.

All six complete lesson/Metadata responses returned 200 and contained **zero
raw-host URLs**. The production check validated 464 primary-evidence URL
occurrences and 210 code-anchor occurrences; these are repeated placements in
those API payloads, not new unique-target or network-request totals. Browser
inspection reported zero application errors. Retail Turn 2 retains its empty
local subtree and fixed condition range; managed links retain their fixed dates.
Phoenix remains the same PID/process identity and byte-identical import receipt.

Private receipts under `.private/review/2026-12-02-readable-github-links/`
include `production-verification.json`, `initial-four-case-pass.json`,
`initial-four-case-pass.txt`, `focused-rerun-external-503/` and
`candidate-url-validation.json`. All 1,036 unrelated tracked files and 389 native
files retained their hashes. The 14-file staged scope/credential scan passed.
The entire 67,638-byte pre-W8 audit prefix retains SHA-256
`aa12bea3b5ecaeb0e06028383da80094a4279f7ae6e3bbc87aa4ddd8500eca89`.
The documentation-only completion records actual results; `main` remains
`b49cd85b506848e2d3ac64372387b7c9408adb33`. No model, scenario, deployment,
Phoenix lifecycle or import action was executed.


## Original model replies and focused routing review · 2 December 2026

W9 replaces retail's primary application-rendered reply display with the exact
saved original final model prose, including the separately managed answer. A new
manifest-bound supplement contains thirteen native answers and six application
clarifications across seven retained conditions. Only four standalone conditions
appear in ordinary conversation, evaluation and execution selectors; Step 7 has
MiniMax fixed, Mistral fixed and Automatic. The two diagnostic conditions remain
in immutable evidence. No runtime renderer, model execution or historical
UserSim interaction is changed.

The old 24/24 replacement-text score is absent from the reviewed UI. Eleven
applicable original-content checks are recomputed offline: baseline Nemotron
passes 10/11, failing the Turn 3 word limit at 237 words; the three visible
comparisons pass 11/11 each. Thirteen application/execution criteria are not
scored as model prose. The single managed answer has no applicable three-turn
rubric. These are narrow deterministic checks, not new Helix jobs or blanket
quality claims. Existing UserSim flags retain their historical-delivery scope.

Turn inspection now uses same-condition captured request/result identities,
tool UUIDs and native parents. All four retained conditions have a programme
details subtree for Turn 1, zero native scopes for the application clarification
in Turn 2, and a search subtree for Turn 3. Baseline, MiniMax and Automatic have
5/0/5 scopes; Mistral has 5/0/8 and retains all three Turn 3 searches. Turn 1/3
IDs are disjoint. Missing, ambiguous and shared roots fall back explicitly to
condition-only evidence. Whole-condition usage and Phoenix date bounds are
unchanged. An independent read-only review found no blocking attribution or
privacy defects.

Candidate verification: **169 focused Python tests**, **82 frontend unit tests**,
Svelte check (zero errors/warnings), production build, and **six targeted browser
cases** pass. The browser cases compare actual original text in both views,
check all four conditions across three turns, scoped evaluation, three routing
choices, managed prose, narrow-panel overflow and the sanitized export. Native
Markdown tables preserve their headers/cells. A separate **three-case recorded
regression visits all 54 lesson/view pages**, validates each promoted run/source
hash and Metadata inventory, and observes only GET inspection requests with no
page errors. The browser network guards reject mutating application requests.

The first browser rounds caught dropped Markdown table headers and a mismatch
between comparison machine labels and descriptive purposes; both are fixed with
regression coverage. Stale routing-copy assertions were updated to the requested
three plain-language choices. Restricted Vitest worker startup timed out; the
host-enabled suite ran successfully. A test locator timeout was corrected with
a bounded criterion-summary selector. Earlier failures are not presented as
application successes. Build output retains the existing large-chunk advisory.

Baseline `56ef5fa` is recoverable under ignored dated history. Private browser
receipts/screenshots live under `.private/review/2026-12-02-original-retail-replies/`;
the separate 54-page receipt is under
`.private/review/2026-12-02-original-model-replies/native-regression-5198/`.
Publication and the owned production-guide refresh are recorded after completion.


### Original-reply publication and production check

Implementation [`50189b61d1bd083017518d1a6d5fdcd47f752ba2`](https://github.com/syseeker/persona-simulation-lab/commit/50189b61d1bd083017518d1a6d5fdcd47f752ba2)
is pushed to `origin/dev`. The receipt-verified lab server at port 5193 was
refreshed with the tested build, minimal environment and dotenv disabled; it
inherits no inference credentials. Both actual production views pass the
original-answer, three-choice routing, four-choice execution and three-turn
controls. All twelve condition/turn responses have the expected disjoint
subtrees or empty application-only view. The new supplement link uses readable
GitHub HTML with exact committed/local byte equality; six full lesson/Metadata
responses emit zero raw-host URLs. This is structural URL verification, not a
repeat remote-availability audit.

The production browser saw no page errors and only GET inspection requests.
Screenshots include each view's distinct Turn 1/3 tools and the actual Nemotron
word-limit failure. Phoenix remains PID 164577 with its original process identity
and byte-identical service/import receipts; no import/restart occurred. All 305
retained retail native files and the 69,485-byte pre-W9 audit prefix are unchanged.
The independent preservation check covered 882 protected tracked files. The
final staged scan covered all 35 changed/new public files with zero configured
credential matches and a clean diff check. `main` remains unchanged.

Production receipts are `production-verification.json`,
`production-process-check.json` and `staged-scan.json` under the ignored W9
review directory. The documentation-only completion adds no code, execution or
recording changes.

## H1 baseline and pipeline inspection · 17 December 2026

The clean `dev` baseline is `e45092733e86033c528106994920fb563b575033`.
A recoverable source archive and hashes of all 1,059 tracked files are saved in
`.private/history/2026-12-17-hosted-v1-e450927/`. No recording or historical archive
is rewritten. The pre-round `main` identity is retained there for final checking.

The authenticated GitLab browser reports pipeline `88174325` as an Auto DevOps
pipeline. Build job `588559152` and test job `588559153` each report a timeout or
stuck job, a queue wait exceeding 17,500 minutes and no job trace. No test or
compiler error was observed in these jobs. Runner availability remains an
external verification dependency; no pipeline retry or deployment was triggered.

The pre-change Python run reported **844 passed, 16 failed**. All sixteen
failures depend on bundled course intakes whose registration/end dates have
passed. Date-specific assertions now use a fixed test clock, and four native
MCP/harness test cases use a temporary catalogue with no intake expiry. Production
catalogue bytes, real expiry behaviour and explicit expiry tests remain unchanged.
The focused transport/journey/runtime/workbench verification reports **73 passed**.
The full Python suite subsequently passed **861 tests** on the host in 76.20 s.
The restricted sandbox intermittently lost an `asyncio.to_thread` wakeup in a
three-second offline adapter fixture; a direct host rerun of that fixture passed
13/13 and the full host run passed. The persistent JSON-lines worker now reads
actual pipes through the event loop; all three existing frontend worker tests
pass, including repeated requests to one process.

The web suite passed **83/83** tests, Svelte reported zero errors and warnings,
and the root production build passed. A fresh loopback browser run passed
**45 cases with 12 intentionally skipped review-fixture cases** in 1.7 minutes.
Two older synthetic routing fixtures were updated to use the three approved
review choices; their three affected browser cases then passed before the full
rerun. Local documentation and archive checks passed.

The reviewed prefixed web and Python backend images served `/review/persona-lab/healthz`,
the recorded photography lesson and its preset list with HTTP 200; an unprefixed
`/api/journey/presets` returned 404. The test containers ran as a non-root caller
with a private 0400 service-token mount and were removed after inspection.
Sampled idle memory was 160.4 MiB for Python and 20.21 MiB for Node. These
review image IDs are recorded in the ignored `container-transport-smoke.json`;
registry-pullable digests remain pending an eligible GitLab runner. The Compose
configuration parses with explicit state, UID/GID, token and source revision.
All 756 baseline recording and historical files retain their original hashes.
The declared application version remains 0.3.0 until all v1.0 backend gates pass.

## H2 mounted data and capability configuration · 17 December 2026

Both locally installed source distributions passed explicit validation without
network access or inference: HF Singapore's two shards match the existing audit
and total 148,000 rows; pinned NGC Singapore Extended matches its manifest,
SHA-256 and full behavioural audit for 148,000 rows. The validator reports the
HF licence and NGC licence URL but does not accept terms on behalf of an
operator. Download remains an explicit single-source command, never a startup
side effect.

The final full Python run passed **865/865** in 75.44 seconds after adjusting
the existing simulator/UserSim role spelling to the new USER endpoint contract.
The web test suite passed **83/83**, Svelte diagnostics found zero errors and
warnings, and a production build under `/review/persona-lab` passed. A
temporary hosted web process returned HTTP 200 from its prefixed health route
and HTTP 403 for five live/private browser routes, with zero backend requests.
The guide and Metadata path tests for mounted recordings passed after correcting
their repository-relative link mapping. Ruff, Compose parsing, diff whitespace,
local Markdown and archive checks passed. The `/readyz` report intentionally
returns 503 until the durable execution service exists, even if all operator
settings are present; `/healthz` remains a liveness check.

A local H2 backend review image then served the photography guide from a
read-only recording mount outside the checkout, returned 503 from `/readyz` and
validated both mounted sources through the packaged noninteractive script. It
did not download data or start execution. The temporary container was removed.

## H3 authenticated jobs and worker · 17 December 2026

The PostgreSQL integration uses a disposable local 17.7 database. Two signed
test identities verified owner-scoped submission, idempotency, status, result
and artifact reads, denial of cross-owner cancellation and private reads, the
developer allowlist and operator-gated recovery. Tests also verified one global
claim across two worker identities, queued cancellation, lease expiry that holds
the queue, schema reapplication without loss, a worker that makes no invocation
when prerequisites fail, and cleanup of a pre-invocation guard without replay.
All six focused hosted tests passed. Public guide reads remain available with an
unconfigured identity verifier and missing database; private jobs fail closed.

The complete Python suite passed **870/870** on the host in 76.19 seconds; Ruff
and Svelte diagnostics passed, and the Compose reference parsed. A local worker
image built with the isolated installed SDK versions and measured 4.52 GB of
image storage. These tests did not invoke a remote OpenShell gateway, publish an
OCI registry digest or exercise paid model calls. The legacy browser execution
routes stay disabled in hosted mode. The GitLab runner and operator-provided
remote gateway, approved advisor image and SSO remain acceptance dependencies.

## H4 private evidence, telemetry and handoff · 17 December 2026

The direct company Git remote is
`git@gitlab-master.nvidia.com:boonpingl/persona-simulation-lab.git`; its
`dev` branch returned H3 commit `a54d095d99bce4713727f532a71a447db1f02c93`
before this round's publication. The generic GitLab connector directed to
`gitlab.com/users/sign_in` and was therefore not used for this project.

The owner-gated internal result and artifact routes expose saved execution
records; the public hosted web routes remain read-only. A local OTLP collector
accepted one deterministic, metadata-only Protobuf span. The test asserted
that private profile, prompt and model-reply sentinels were absent and that
no collector call occurred when OTLP was unset. A verified operator alone can
read the configured Phoenix URL; this route neither imports history nor starts
execution. The PostgreSQL-backed tests exercised two identities, ownership,
queue serialization, cancellation and conservative recovery. The full Python
suite passed **872/872**; Ruff passed.

Svelte diagnostics reported zero errors and warnings, all **83/83** frontend
tests passed, and root and `/review/persona-lab` production builds succeeded.
The browser suite passed **45 cases** with **12 intentionally skipped historical
review-fixture cases**; the active inspection cases made no inference or
deployment request. Compose parsed, local Markdown and archive checks passed,
and all **756** protected recording/history files retain baseline hashes.

The review worker image built with the hosted OTLP dependency. Its image size
was **4,526,490,339 bytes** and an isolated worker against an empty disposable
PostgreSQL database idled at **170.6 MiB, 0.00% CPU** with zero jobs. The
backend review image built too. These local image identifiers are not registry
digests and the idle sample does not size a live simulation.

The [hosting-team handoff](hosted-handoff.md) supplies service roles, mounts,
SSO/model/gateway requirements and the verification sequence. NVIDIA GitLab
CI has not supplied a verified release manifest or registry-pullable image
digests; the previous Auto DevOps jobs had no eligible runner. No approved
remote OpenShell gateway, digest-pinned advisor image, platform SSO tokens or
operator approval for billable smoke were available in this local round. The
three live scenario smokes, native remote cleanup, private trace access and
live resource measurements remain acceptance work. The app retains version
**0.3.0** and issue #1 remains open for the v2 browser workflow.

## Company GitLab runner matching · 17 December 2026

The project runner-settings screenshot shows instance runners enabled and two
active shared Linux Docker runners advertising `os/linux` and `type/docker`.
Pipeline `91802198` at `82a7ab7` was pending with all three untagged check jobs
stuck; it did not establish a test or image-build result. The replacement CI
configuration assigns both advertised tags to the Python, web and browser
checks. Image publication on `dev` is now optional and manual because the
runner list does not establish Docker-in-Docker privilege. Local YAML parsing
confirmed all four tag lists and the manual release rule; `git diff --check`
passed. The next company pipeline must still demonstrate actual runner pickup,
checks and, separately, an approved image build. No model or scenario run was
started for this CI change.

Pipeline `91814238` at `dd949a9` established runner pickup and then failed all
three check jobs. The user-provided job summaries report 870 passed and 2
skipped Python tests followed by a v0.2 archive `Size or mode differs` error
for `.agents/skills/persona-lab-coach/SKILL.md`; web reported 2 failures of
83 tests; browser reported the three scenario evidence-link failures with 42
passes and 12 skips. The summary does not include the web/browser assertion
details. Local diagnosis reproduced the two web failures when `.venv/bin/python`
was unavailable. The web CI job had installed Node but not Python. The browser
job used the GitLab checkout as `remote.origin`, so its generated `blob` links
targeted company GitLab while those tests require the published GitHub view.
With the GitLab repository URL selected locally, the photography case
reproduced the same test at line 41 and rejected all 25 artifact links at
line 50; with the GitHub URL selected, all three scenario cases passed.
All 173 archive entries have recorded mode `0644`; changing one copied file to
`0600` reproduced the exact archive error, and restoring `0644` passed strict
verification. That supports a restrictive CI checkout mode as the Python cause;
the failed job summary does not expose its actual file mode.

The corrective CI change installs the locked Python environment in web checks,
sets the browser job's public evidence repository URL, and restores only the
archived checkout file modes before the existing strict validator. It does not
modify the archived source, relax validation, execute a scenario, or start an
image release. A new company pipeline must confirm these fixes; the local
diagnosis alone is not a CI pass.

Local checks for the correction: CI YAML parsed with the four two-tag job lists,
the new web setup commands and the browser's GitHub override; web unit tests
passed 83/83; Svelte reported 0 errors and warnings; the three previously
failing evidence-link browser cases passed with the override; the archive and
offline documentation checks passed; and root and hosted-prefix production
builds both passed sequentially. A deliberately copied archive with one
`0600` file failed at the same entry and passed after normalizing all 173
entries to `0644`. The two builds were initially launched concurrently during
local verification and collided in their shared output directory; rerunning
them sequentially passed. No scenario execution or model call was made.

Pipeline `91820058` at `7deefaa3` reached the company runners. The supplied
jobs screenshot shows `python-checks` and `browser-checks` passed, while the
manual image-release job was skipped. The supplied `web-checks` log shows the
job stopped before npm or uv tests: `curl` exited 77 while reading
`/etc/ssl/certs/ca-certificates.crt` to download pinned uv. The Node slim image
installed `curl` and `git` with `--no-install-recommends`, leaving the CA bundle
absent. The narrow CI correction installs `ca-certificates` in that job's
existing apt step. Its effect on the company runner remains pending a new
pipeline; the two other passing jobs do not establish a web-check pass.

An ephemeral run of the exact pinned Node image installed the same apt packages,
confirmed a nonempty CA bundle and completed the pinned uv installer (`uv 0.9.9`).
CI YAML, offline documentation/archive checks and `git diff --check` passed.
The full web job still needs its next company-runner result.
