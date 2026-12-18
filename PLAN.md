# Building Citizen Apps with NeMo — Master Plan

## Authority and current state

**18 December 2026 · Active delivery · v0.4 browser simulation.** The first
milestone is a complete [local browser simulation](docs/local-simulation.md)
using an original Nemotron Persona SG profile and a fresh UserSim session.
Evan's team owns the subsequent `sa-gps` deployment and can reuse the same
worker and browser API. The three fixed recordings and their Integration Map
lessons remain separate. The application release number stays at `0.3.0`
until a fresh signed-in `sa-gps` run verifies the shared deployment.

- **Prepare experiments offline.** The [Python generator](scripts/generate_experiments.py)
  drafts situations (S), learner behaviours (L) and advisor strategies (A) with
  the configured design model. The script validates the references to registered
  probes (R). Each case binds to an original persona (P) at simulation start.
  Review cases offline and publish a versioned pack. The authored starter pack
  includes cases across eight probe types and has a [review index](docs/experiment-cases.md).
- **Run a session.** A single **Simulate** button resolves the selected radio
  option, Free flow, Random case or Find a related case, and submits one job.
  The hosted worker executes one simulation at a time while signed-in teammates
  configure and queue their own sessions independently. Use a default of three
  public turns with a ceiling of ten. Case preparation and evidence inspection do
  not start a run. Payment and enrolment actions in the agentic probe use a mock.
- **Inspect what happened.** Display progress, chat and an automatic report with
  the nine steps as an evidence index. Keep deterministic checks, the evidence
  judge, and UserSim's native outcomes separately attributable. Browser access
  lasts for the page that started the session. Retain run state and the safe
  report projection in PostgreSQL, and retain private detailed artifacts in the
  run store for backend inspection and recovery.
- **Verify locally and hand over.** Exercise selection, probe paths, cancellation,
  owner isolation, report failure and the page lifetime boundary. Verify a
  native run through the local browser, including its evidence and cleanup.
  Provide Evan's team with the [hosting contract](docs/hosted-handoff.md) and
  configuration placeholders for the later shared deployment. Keep issue #1
  open for signed-in browser acceptance.

## Previous hosted checkpoints · historical

**17 December 2026 — H1–H4, Local implementation verified; external acceptance open: v1.0 hosted foundation.** The user
approved a working remote execution backend while reserving the complete
browser **Simulate a Session** workflow for v2.0. Preserve the recorded guide,
all three immutable recording packs, laptop startup and isolated SDK versions.
The recoverable `e450927` baseline, tracked-file hashes and `main` identity are
saved under `.private/history/2026-12-17-hosted-v1-e450927/`.

Delivery order and verification gates:

H1 is verified and published as `6a9816e`, H2 as `8b2400c`, and H3 as
`a54d095` to both `origin/dev` and the NVIDIA-hosted `gitlab/dev`. H4's
owner-protected results, optional bounded OTLP summary, operator-only Phoenix
reference and hosting-team contract pass local integration and full regression
checks. The earlier GitLab Auto DevOps build/test jobs did not start because
they lacked an eligible runner. Tagged company runners now execute the custom
CI checks: pipeline `91820058` passed Python and browser checks, but web setup
failed before tests because its slim Node image lacked a CA bundle for the uv
download. A narrow CI package fix is awaiting runner verification.
Registry-pullable image digests and live remote execution remain unverified;
H4 external acceptance is open. The application version stays 0.3.0.

**17 December 2026 — recorded-only handoff correction.** The user confirmed
that photography, board games and retail are fixed teaching recordings and
must not be rerun as deployment smoke tests. The signed-in company
[issue #1](https://gitlab-master.nvidia.com/boonpingl/persona-simulation-lab/-/issues/1)
asks for a new live browser simulation capability; its recorded-guide
milestone is only partial progress on that issue. Hand Evan the existing
portable H1–H4 code and the recorded read path as-is. Verify hosted page
delivery, evidence inspection and source-dataset browsing without creating a
job, model call or OpenShell sandbox. Registry artifacts and mounted original
datasets still need hosting-team verification. PostgreSQL, SSO, the execution
worker, model endpoints and remote OpenShell are dependencies of the deferred
live path, not prerequisites for viewing the recordings. Leave issue #1 open,
retain the `0.3.0` application declaration and do not claim v1.0 release or
live acceptance from the hosted guide.

- **H1 — Builds and hosted URLs:** inspect pipeline `88174325`, repair verified
  failures, support a native build-time URL prefix, configurable runtime origin
  and a remote Python transport, and publish SHA-linked non-root images with a
  Compose reference. Preserve local stdio defaults.
- **H2 — Data and runtime configuration:** configurable persistent roots,
  explicit dataset preparation/validation, mounted secret files, role-specific
  endpoints and offline capability readiness; no startup downloads or inference.
- **H3 — Execution backend:** authenticated internal HTTP interfaces, verified
  platform SSO identity, PostgreSQL queue/ownership/leases, one active execution,
  durable cancellation and conservative restart recovery. Remote OpenShell must
  not depend on the web host's Docker socket. Browser execution writes remain
  disabled; approved developer smoke tests are separate explicit commands.
- **H4 — Evidence and handoff:** owner-authorized saved results/traces/artifacts,
  configurable remote OTLP and operator-only Phoenix, isolation/restart/privacy
  checks, release artifacts and measured operating guidance. Promote application
  declarations to `1.0.0 · Developer review` only after backend acceptance passes.

Commit and push each verified round to both `origin/dev` and `gitlab/dev`, keep
`main` unchanged, and keep private data and deployment secrets outside Git.
The application team provides portable software and runtime contracts; the
hosting team owns Kubernetes integration. No Helm charts or Kubernetes
manifests are requested. Issue #1 remains open for its deferred v2.0 browser
simulation acceptance criteria. Existing recorded results do not prove the new
hosted execution path. Record actual checks, failures and unavailable external
verification in `docs/verification.md`; never infer completion from configuration.

**2 December 2026 — W9, Complete for developer review:** the user requests original saved
MiniMax, Mistral and Nemotron answers in the retail UI instead of the
application-rendered replacements, and correction of the misleading 24/24
presentation. Publish only reviewed final answer text in a new hash-bound
supplement; preserve immutable recordings, original proposals, application
deliveries and the fact that UserSim continued from those historical deliveries.
Keep Turn 2 explicitly application-generated. Evaluate saved original answers
offline where supported, with the exact scope and actual results; never assume
a model passed the old delivered-response checks. The user's subsequent
correction removes the historical 24/24 result from the UI entirely; existing
recording files remain unchanged. A further review keeps routing to MiniMax
fixed, Mistral fixed and automatic selection; execution also retains the original
fixed-model run. Hide the two separate Nemotron diagnostics from ordinary review
selectors and make all four standalone conditions' turn controls consistent.
The repeated Turn 1/3 view is fixed through matched Fabric identities, captured
tool UUIDs and native parent links; condition-wide evidence stays explicitly
labelled where a join is absent.
Keep conditions isolated and
preserve native failures, unknown measurements and UserSim judgments. Baseline
`56ef5fa` is recoverable under
`.private/history/2026-12-02-original-retail-replies/`. No inference, scenario
reruns, deployment, Phoenix changes, SDK upgrades or unrelated UI changes are
included. Verify, publish to `dev`, and refresh only the owned guide.
Candidate gates pass: 169 Python tests, 82 frontend tests, Svelte diagnostics,
build, six focused browser cases and all 54 lesson/view pages. Original-answer
checks report Nemotron 10/11 (237-word Turn 3), with MiniMax fixed, Mistral fixed
and Automatic each 11/11; the historical replacement-text score is not shown.
Independent preservation/privacy and turn-attribution reviews report no blockers.
Implementation `50189b6` is pushed to `dev`; only the owned port-5193 guide was
refreshed. Actual production browser inspection passes in both views, including
all twelve condition/turn API combinations, exact committed supplement links,
original-reply scores and the reduced selectors. Phoenix retains the same
process identity and byte-identical service/import receipts. All 305 retained
native files and the full pre-round audit prefix retain their hashes; the
35-file staged credential/diff scan passes. The documentation-only completion
records these results. `main` remains unchanged.

**2 December 2026 — W8, Complete for developer review:** the
user found the raw-content destination hard to read and explicitly requested
normal GitHub views. This supersedes W6's raw-host navigation choice. Restore
revision-pinned `github.com/.../blob/...` links through the shared evidence URL
helper; preserve exact-byte guards, code anchors, local previews, recording
packs and W7's Phoenix date ranges. Baseline `ac8e488` is saved under
`.private/history/2026-12-02-readable-github-links/`. Verify the actual readable
Designer pages and all lesson/Metadata URL expectations. Change no teaching
content, graph, layout, dependencies or execution data. Publish to `dev` and
refresh only the owned guide; keep `main` and Phoenix unchanged.
The initial four-case browser run passed; a repeat remote check and a bounded
ordinary-versus-Code-view comparison reproduced GitHub 503s. Keep normal file
pages as explicitly requested, preserve those failures, and do not claim that
changing the URL restores continuous GitHub availability.
Implementation `d90e114` is pushed to `dev`, and the owned guide is refreshed.
Both actual production Designer links opened readable GitHub HTML with HTTP 200
on their single final visits. All six lesson/Metadata payloads contain zero
raw-host URLs; Phoenix dates and import ownership remain unchanged. Earlier
503s remain recorded separately. The commit containing this entry closes the
documentation-only publication record.

**2 December 2026 — W7, Complete for developer review:** the user
reported zero traces on Phoenix's project page. Read-only API and browser checks
confirm all 94 spans / ten trace groups / nine projects are present, with original
22 November timestamps excluded by the selected Last 7 Days filter. Preserve
those timestamps and the existing import. Carry fixed historical bounds in the
guide's condition links and document the project-list range. Sessions remain
zero because the records contain no session IDs. Baseline `4931bcb` is saved under
`.private/history/2026-12-02-phoenix-range/`. Change only links, focused checks and
supporting documentation; no Phoenix restart, reimport, inference or fabricated sessions.
Implementation `96ea00c` is published to `dev`; only the owned guide was refreshed.
All eight rendered guide anchors, nine condition project views and ten trace
detail views passed actual browser inspection. The fixed project-list range
shows all ten trace groups, and all 94 imported span identities/times remain
unchanged. Phoenix itself was not restarted. The commit containing this entry
records the documentation-only completion.

**2 December 2026 — W6, Complete for developer review:** audited every current guide navigation
link, including lesson, component, operation, condition and Metadata targets.
Record unique targets separately from repeated placements. Distinguish invalid
paths/anchors, HTTP errors, transient GitHub viewer failures, authentication and
unverified checks. Fix lab-controlled failures within this scope, preserve
recording bytes and report before/after counts. The reported Designer projection
exists at the linked commit; successful fresh retrieval does not dismiss the
user's captured GitHub error. Baseline `5cb56c4` is recoverable under
`.private/history/2026-12-02-link-audit/`. Preserve the W5 graph, teaching content,
SDK versions and execution state. Publish the verified round to `dev`, keeping
`main` unchanged; inspection must never execute models or deployments.
Implementation `bc903ab` is pushed to `dev`. All 438 unique rendered links passed
the final running-page checks: 35 persistent GitHub viewer failures now use
verified direct evidence files, with 339 evidence targets hardened in total.
All 230 internal Metadata actions reached their intended scoped destinations.
The dated verification record retains first failures, retries and the unrelated
date-sensitive Python test failure; these results do not guarantee external
service availability. The Git commit containing this completion entry records
the documentation-only closeout.

**2 December 2026 — W5, Complete for developer review:** improved only Integration Map spacing,
orthogonal route directness, highlighted flow animation, line-kind distinction
and label presentation. The user reviewed all nine steps in both views plus the
two overview states. Preparation keeps its separate meaning with long dashes;
request/response stays solid. Selected paths animate; reduced motion and overview
remain static. Labels lose their borders and stay beside their own lines.
Recoverable baseline: `c01883f`, under
`.private/history/2026-12-02-graph-readability/`. Preserve genuinely customized
saved layouts, existing titles/body text, recording evidence and SDK versions.
All 60 scenario/view/step-or-overview states and representative managed,
dragged, saved and narrow layouts passed. Implementation `ce0c10c` is pushed to
`dev`, and the refreshed production review page passed actual Chromium inspection.

**Last amended: 2 December 2026. This is the single active delivery plan.** The [canonical North Star](docs/project-goals.md) remains unchanged. It defines why the project exists; this file defines what happens next and how progress is tracked.

**Previous round — W4, Complete for developer review:** the v0.3.0 implementation addresses all 48 review corrections with the original titles preserved. The approved body style, condition-scoped evidence/navigation, orthogonal diagrams, Metadata provenance/consolidation, in-app execution viewer and local Phoenix historical import are technically verified and published on `dev` in `6ec971e64552e21ae5463e5f0c375f0c247dd7ea`. No scenario reruns or existing SDK upgrades occurred. The [dated feedback register](docs/ux-review-spec.md#27-november-2026-feedback-148--v030) retains every request, approved writing reference and implementation result. Baseline `7974db4`, all 389 retained native files, immutable recordings and the complete pre-round audit are protected by `.private/history/2026-11-27-v030-baseline/`. Current results are in the [verification receipt](docs/verification.md#v030-developer-review--27-november-2026). Earlier delivery/status entries below describe their dated checkpoints, not user acceptance of W4.

The user is developer zero and a one-person development team. The guide must teach enough background to understand a mechanism, make an engineering decision, inspect how that decision becomes effective configuration and interpret an actual result. Quiet, coherent teaching and precise code review take precedence over product lists, repeated tables and decorative proof links.

The implemented baseline is commit `19b26b82f8e61ab02ab3a317bf58cb9feb13eac0` on `dev`. All three scenarios have their own existing recordings. Scenario 2 completed its application checks while retaining a UserSim helpfulness disagreement. Scenario 3's baseline/evaluation/managed condition completed, but its requested Gemma/GLM routing comparison failed; the separate Nemotron diagnostic does not verify that pool. The full new capture pass, comprehensive UX revision and Metadata tab below are **not implemented** in that baseline.

The user approved explicit clarification and response validation after a prompt-only correction failed, then authorized working non-Nemotron replacements for the timed-out Gemma/GLM comparison pool. During their absence, the user delegated error-resolution decisions and suspended popup checkpoints; resume their popup-and-wait preference when they return. Earlier failures, approvals and source checkpoints remain in the amendment record and verification history, rather than competing current plans. Recoverable baselines remain under ignored dated history.

**Current delivery:** backend checkpoint `99914ca` and guide/publication checkpoint `c96d904` implement W1–W3. Selected demos are photography `94e49df8-7dfa-445b-9614-d79e31f2c024` (9/9, 28/28 captures), board games `aa445222-7127-41f0-a451-685874bf343c` (11/11, 31/31) and retail `8ce3ace2-0bb4-46f7-898c-795bc7da4794` (24/24 baseline, all five comparison conditions, durable Helix job, managed deployment, 181/181 captures). Every scenario confirmed cleanup. The 402 sanitized public files and separate companion/capture manifests are checked in; raw sources, analysis and proposals remain private. Native UserSim flags and model-proposal failures remain visible and are not relabelled as passing model behaviour.

The redesigned teaching guide and Metadata tab passed their actual three-demo browser review, including all 54 lesson/audience pages, exact code/configuration/evidence links, 51/51/198 inventory rows and zero inference/deployment during inspection. The user review gate remains open; technical verification is not user acceptance. This completion entry is included in the final verified `dev` check-in; `main` is unchanged.

## Where requirements and progress live

- **This master plan:** scope, order, dependencies, current statuses, work-item checklists, amendments and completion references.
- **[Detailed UX specification and feedback register](docs/ux-review-spec.md):** the full Step 2 specification, all nine lessons, every workflow and selection level, both audiences, labels 1–31 and later teaching clarifications. It is a subordinate specification, not a competing delivery plan.
- **[Configuration and evidence inventory](docs/configuration-evidence-inventory.md):** the six-column scenario-aware audit, existing private/public records, missing captures, future capture contract and Metadata requirements. It is a subordinate specification, not an independent schedule.
- **[Architecture decisions](docs/decisions.md):** consequential choices and reasons. Dated earlier decisions remain history; they do not override a later explicit amendment here.
- **[Verification record](docs/verification.md):** checks actually performed, outcomes, failures and evidence. It must not describe queued work as implemented.

If a delivery summary omits detail, the linked specification still applies. A short chat response does not silently replace a detailed requirement. New user instructions take precedence; reconcile them into the affected requirement and this amendment log before subsequent implementation. Do not create another active plan for each interaction. Update current walkthrough/API documentation when its corresponding implementation changes, rather than claiming planned behavior already exists.

## Lifecycle and implementation discipline

The normal lifecycle is **Draft → Agreed → Queued → Implementing → Verified → Complete**. These are tracking states, not extra permission gates.

- **Draft:** a proposal with unresolved decisions; no claim of agreement or implementation.
- **Agreed:** the user has established the scope; preserve its detailed requirements.
- **Queued:** agreed work with its dependencies and next action identified.
- **Implementing:** code, documentation or an authorized run is actually being changed/executed; record partial results honestly.
- **Verified:** the identified acceptance checks have actual evidence; publication or final integration may remain.
- **Complete:** all required work and verification are finished, completion evidence is recorded and the verified round is committed/pushed to `dev`.
- **Blocked** records a concrete impediment and the next resolving action. **Superseded** identifies an explicitly replaced requirement and its replacement; do not delete its provenance.

Before a round, read this plan and the relevant specification, preserve a recoverable baseline and change only that round's scope. During work, update the relevant checklist and distinguish baseline facts from new results. Before completing, inspect the final diff, run appropriate checks, record evidence and commit/push to `dev`, keeping `main` unchanged. Identify completion commits directly or through the Git commit containing the completion entry; never invent a commit ID or test result. Markdown is read by the implementing agent; there is no automatic executor or scheduler attached to this file.

## Delivery ledger

| ID | Workstream | Status | Dependency | Implementation / completion reference |
| --- | --- | --- | --- | --- |
| W0 | Repair saved planning and progress tracking | Complete | None | [Saved and pushed in abbb6d2](https://github.com/syseeker/persona-simulation-lab/commit/abbb6d23e78d14decc73e48e5a5dd69dc9829a9d); [verification](docs/verification.md) |
| W1 | Complete captures, fix execution and rerun S1–S3 | Complete | W0 | Fresh selected S1/S2/S3 passed with complete captures and cleanup; source `99914ca`, sanitized publications/bindings `c96d904`; [verification](docs/verification.md). |
| W2 | Comprehensive teaching UX revision | Partial; user review pending | W1 | Core redesign is implemented. The [append-only audit](docs/audits/2026-11-22-integration-audit.md) retains unfinished UserSim teaching (4) and managed component-proof scope (A9); technical coverage does not establish all teaching requirements or user acceptance. |
| W3 | Add the Metadata tab | Verified with usability finding open | W1 and W2 | Shared resolver, requested table and current inventories are verified; private-original navigation (5) and user acceptance remain open. |
| A1 | Correct audit findings 1, 2, 3 and 6 | Complete | Read-only audit of `a4a5f73` | [Implementation 4881f79](https://github.com/syseeker/persona-simulation-lab/commit/4881f79166c5b751ecb5200c82391c53a1cc41cb) is pushed to `dev`; [original and full updated reports](docs/audits/2026-11-22-integration-audit.md) include the publication receipt. Findings 4/5/A9 and user acceptance remain open. |
| W5 | Integration Map spacing, flow and labels | Complete for developer review | W4 baseline `c01883f` | [Implementation ce0c10c](https://github.com/syseeker/persona-simulation-lab/commit/ce0c10cc14521d117b9ba0371ae9bfac7e42e2e7); [verification](docs/verification.md#integration-map-readability--2-december-2026). All 60 map states and the refreshed production page passed; `main` unchanged. |
| W6 | Guide link reliability and full navigation audit | Complete for developer review | W5 baseline `5cb56c4` | [Implementation bc903ab](https://github.com/syseeker/persona-simulation-lab/commit/bc903ab48e916a765747bf8723150675fbc6b2c8); [verification](docs/verification.md#guide-link-audit--2-december-2026). All 438 rendered targets and 230 internal Metadata actions verified; 35 persistent viewer failures mitigated. |
| W7 | Keep historical Phoenix traces visible | Complete for developer review | W6 baseline `4931bcb` | [Implementation 96ea00c](https://github.com/syseeker/persona-simulation-lab/commit/96ea00cc18646d972354b78a4e0ae5865be9d024); [verification](docs/verification.md#historical-phoenix-date-filter--2-december-2026). Nine project views, ten trace details and all 94 retained spans verified. |
| W8 | Restore readable GitHub evidence pages | Complete for developer review | W7 baseline `ac8e488` | [Implementation d90e114](https://github.com/syseeker/persona-simulation-lab/commit/d90e114d87ba9ff89e880e83f2df8e4e82236e10); both final production Designer visits returned readable HTTP 200 HTML. Earlier intermittent 503s remain recorded. |

### A1 — Scoped audit corrections

The user authorized storing the full read-only audit and correcting only outstanding items **1, 2, 3 and 6**, then reproducing the report with updated statuses. The original report must remain intact; append new findings, evidence and updated assessments. This report is an audit record, not another active plan. Preserve the prior scope and detailed specifications.

- [x] Preserve a recoverable `a4a5f73` source baseline and save the original audit in full.
- [x] Show both input and checked-reply directions through Guardrails for board games and retail learning.
- [x] Represent recorded retail managed Guardrails at the host caller boundary while preserving standalone placement and saved layouts.
- [x] Persist and validate the selected routing condition against the selected scenario and recording, including reload and legacy preference handling.
- [x] Archive verified superseded output with ownership/reference checks, original paths, hashes and restore verification; remove verified stale PID files, preserve live/unknown resources and correct obsolete wireframe wording.
- [x] Verify focused behaviour, read-only navigation, archive integrity, unchanged recordings/dependencies and frozen-baseline diff; append the complete updated report and verification.
- [x] Commit and push the verified round to `dev`; keep `main` unchanged. Implementation: `4881f79166c5b751ecb5200c82391c53a1cc41cb`; the subsequent documentation completion commit contains the appended publication receipt.

Newly identified stale Q&A answers also describe the implemented guide as an inert wireframe with no recordings or dataset access. Correcting those specific false statements belongs to item 6's obsolete wording cleanup; preserve unrelated Q&A content, structure and styling. No new UserSim feature, private-file browser, scenario execution or SDK upgrade is authorized by A1.

Verification: 50 focused Python tests, 45 web unit tests and all 39 browser cases
passed, including the three current-demo reviews and installed HF/NGC browsing
with zero skips. Both archive manifests and 389 retained native-file hashes were
rechecked. The original audit prefix is unchanged. The report appends A8 (stale
Q&A, corrected), A9 (managed component-proof scope, open) and A10 (layout-reset
timing, corrected); it does not erase the original findings. Earlier checked W2
items below record the prior implementation checkpoint; the current ledger and
audit identify remaining gaps instead of treating those checkmarks as acceptance.

### W0 — Repair saved planning and progress tracking

- [x] Inspect the saved plan, current source and baseline Git state; distinguish chat requirements from implemented work.
- [x] Preserve and hash-check a recoverable copy of the affected existing documents before editing.
- [x] Save one master plan, full UX/feedback specification and complete scenario-aware capture inventory.
- [x] Add current documentation precedence/verification notes without rewriting historical findings.
- [x] Check local documentation links, archive integrity, final diff scope, staged paths and credential/private-content exposure.
- [x] Commit/push the documentation repair to `dev` and record its completion reference: `abbb6d23e78d14decc73e48e5a5dd69dc9829a9d`.

Acceptance: a future agent can find the agreed scope, detailed Step 2 requirements, all artifact gaps, delivery order, current state and plan lifecycle from the repository alone. Application code, datasets, SDK versions, recording bytes and workload ownership remain unchanged. This round does not perform W1–W3.

### W1 — Complete captures, fix execution and rerun S1–S3

Historical intermediate checkpoints below preserve their original scope and test counts; the ledger and current delivery above identify the selected final result.

Implementation progress (22 November): native Fabric request/result/preferences, real MCP discovery, physical Relay/Hermes settings, UserSim model roles, Designer runtime/provider/profiling, local/durable Helix definitions and managed operation captures added. The shared 51-requirement registry distinguishes capture/privacy/execution and checks condition identity, file hashes and invocation pairing. Gateway/provider schema and proxy mounted/runtime inventory captures are implemented. Offline full-suite checkpoint: 362 passed; subsequent focused proxy/routing/boundary checks also passed. This is implementation evidence, not new scenario acceptance. Requested-pool fixes now use candidate-specific reasoning controls and the common 1,024-token ceiling. A separate fixed GLM full-conversation access condition will complement the fixed/routed comparison without forcing a routing decision. The 120-attempt workload cap remains shared. Source-preserving image builds and owned retail-proxy refresh are recorded privately. No new demo has been promoted.

Fresh execution progress: photography `ef458680-c5d8-485b-ae80-dee9c548f39e` passed 9/9 checks, 28/28 captures and cleanup (5 calls). Board games `0ec94035-7c8a-4f47-8b00-2931550eee63` passed 11/11 checks, 31/31 captures and cleanup (10 calls); this fresh run has zero UserSim quality failure flags, unlike the retained historical warning. New sanitized packs/companions exist locally but are not selected or published. Retail `abda202e-19b7-47b1-b86d-ea2810ae9e98` baseline scored 18/20 and was cancelled with exact-resource recovery/native absence confirmed at 07:49 UTC on 22 November. The real unsupported advice and conditional-assurance false positive were reviewed separately. New criteria score those preserved answers 19/24, without changing any original file. The first focused policy replay `0a180c3a-db84-48dd-83b6-a463c17f3c67` failed 20/24 despite the updated instructions being loaded: invented financing advice/budget and overlong replies remained. Seven calls and native cleanup are recorded; no later conditions started. The user approved an explicit application clarification/source-summary boundary and pre-display validation after that failure. Native proposal quality and delivered-response evaluation must remain distinct. No new retail demo, UI change or Metadata tab has been promoted.

Focused correction checkpoint: `432298cd-39ce-480b-8fd4-56ea67692cea` passed 24/24 delivered-response checks with seven calls, all native boundaries/audits and cleanup. Three real native proposals remain separate; two still exceeded the selected model-proposal word rule. Application delivery is enforced, not relabelled as model compliance. The full offline suite passes 496 tests. This fresh-memory, saved-public-input replay is not a full Designer/UserSim/routing/managed scenario. Preserve it and both failures; rerun required scenario conditions against the final code before selecting demo IDs.

Committed-source reruns (`b17cc50`): photography `7e226459-2839-46ed-96e2-afee20d390fd` passed 9/9 checks with 28/28 captures, five calls and cleanup. Board games `9ffa9783-8b6d-44f1-aa4c-0f780ee516e3` passed 11/11 with 31/31 captures, ten calls and cleanup, while retaining one native UserSim helpfulness failure about weak next-step guidance. Retail `79d937c4-23c6-4d4f-a3b1-4eb98f557185` passed its 24/24 baseline and completed its durable Helix job. Its first `fixed-candidate` call (`google/gemma-4-31b-it`) timed out after 300,005 ms, with no upstream HTTP response, returned model identity or tool execution. Overall status is failed after 19 admitted calls; cleanup is confirmed. Later conditions remain `not_run`. Captures are 63/72, reflecting failed/unstarted operations. Authenticated NVIDIA `/v1/models` returned HTTP 200 and listed both requested IDs; this establishes catalogue access, not successful model serving. No new demo is selected.

- [x] W1.1 Implement one shared artifact inventory/manifest contract, using the audited [capture requirements](docs/configuration-evidence-inventory.md). Retain existing captures and add applicable missing ones. Identify configuration source, native effective settings, application projection and execution result separately. Bind artifacts to scenario/run/condition/turn, producer, schema, privacy and availability; the UX and Metadata tab will consume this shared definition.
- [x] W1.2 Diagnose/fix actual failures before full reruns: requested non-Nemotron NIM access and realistic tool-enabled requests through LiteLLM/gateway/Fabric, request compatibility and bounded deadlines, Designer profiling/capture issues and any remaining harness/evaluation/deployment defect. Small endpoint probes do not establish scenario completion. Preserve the failed Gemma/GLM pool; the user authorized working non-Nemotron replacements. Do not substitute Nemotron for that pool, weaken criteria or simply raise limits to hide failures.
- [x] W1.3 Classify Scenario 2's no-match, native judge disagreement, prior development failures and any new real defects separately. Preserve legitimate no-match behavior and the separate blocked Guardrails test; do not force every native judge result to agree with application assertions.
- [x] W1.4 Execute fresh S1, then S2, then S3 under the existing ownership, budgets and compatible-environment boundaries. Generate all applicable new missing captures and continue generating the existing/private records. Keep S3 baseline, requested routing conditions, diagnostic and managed deployment individually attributable. Preserve native warnings/failures and raw private evidence.
- [x] W1.5 Verify capture coverage, real application outcomes, native component evidence, evaluation scope and exact-resource cleanup. Publish sanitized immutable packs/companions. Pin the new verified demo IDs explicitly for each scenario; retain old recordings and avoid a latest-directory fallback.
- [x] W1.6 Record actual verification and commit/push the verified round on `dev`.

Acceptance: each scenario has a new independently attributable demo recording with all applicable captures, successful required integration behavior and confirmed cleanup. S3 must verify the user-approved non-Nemotron comparison pool (the later inventory-choice amendment permits replacing Gemma/GLM); a successful Nemotron diagnostic is insufficient. An externally unresolved condition stays failed/incomplete with its blocker recorded and cannot be promoted as a successful replacement demo. Never relabel old evidence or hide a failure.

No YAML file is required merely because the inventory requests reviewable settings: serialize the actual Python configuration where appropriate. Private existing copies are not missing captures and can be exported offline if useful. A failed profiling step retains failure evidence, not a fabricated report. Unused Designer/Helix/Guardrails/Switchyard/optional UserSim post-loop or collector paths remain unused according to the selected preset. Secrets and private source/prompts never enter public packs.

### W2 — Comprehensive teaching UX revision

- [x] W2.1 Implement all [detailed UX requirements and feedback](docs/ux-review-spec.md), including labels 1–31 and later clarifications; no Fabric-only or Step 3-only review gate.
- [x] W2.2 Separate lesson, conceptual block/action and technical library/operation identities and content ownership. Author Simplified and Detailed explanations for their respective audiences. Remove repeated whole-lesson facts, circular teaching links, generic checklists/status filler and misleading configuration/log references.
- [x] W2.3 Teach all nine lessons with actual scenario-specific decisions, native/library boundaries, inputs, effective configuration and interpreted outcomes. Correct turn/condition scoping, tool-result interpretation and baseline/managed placement differences. Use new verified W1 evidence; missing records remain explicit.
- [x] W2.4 Apply the recorded introduction/card/status changes. Preserve unrelated styling, typography, panel resizing, layout saving/restoration, dataset browsing and read-only ownership behavior.
- [x] W2.5 Review all 27 scenario/lesson combinations in both views and every selectable block/action. Verify exact titles, distinct teaching value, code/settings/result links, accessibility/reduced motion, saved selection, layout and zero inference/deployment during inspection. Present all nine lessons together for developer review.
- [x] W2.6 Record verification and commit/push the verified round on `dev`.

Acceptance: the developer can understand a mechanism, identify the design decision, inspect the configuration that implements it and interpret the actual result without assembling repeated fragments from multiple pages. The detailed linked specification is mandatory scope, not optional elaboration.

### W3 — Add the Metadata tab

- [x] W3.1 Add the requested fifth tab while preserving the existing four. Generate its table from W1's shared artifact definition and selected-demo manifests; do not maintain another independent handwritten inventory.
- [x] W3.2 Show exactly these columns: **Module · Steps · YAML/JSON file · Status · Location · Apply to scenario**. Support scenario/module/status filtering and purposeful file links. Distinguish source input, effective native configuration, projection, output, private/not-public, missing, failed and not-used states.
- [x] W3.3 Bind rows to the matching scenario and condition. Show private availability without exposing secrets, raw private prompts or arbitrary filesystem reads. Keep browsing read-only; do not add future live-log behavior.
- [x] W3.4 Verify table/manifests/teaching-panel agreement, filters and exact locations, then record checks and commit/push on `dev`.

Acceptance: a developer can find a module's configuration and results for the selected scenario and determine what was configured, captured or unavailable. A file's existence does not imply successful execution.

## Amendment record

- **22 November 2026 — Consolidation:** the user identified that successive chat proposals were not tracked durably and requested an immediate fix. This master and its two linked specifications consolidate those requirements. Earlier chat summaries remain discussion provenance; they are not separate active plans.
- **22 November 2026 — Delivery order:** execution/capture fixes and fresh demos first (W1), full retained UX specification second (W2), Metadata third (W3). Defining the shared artifact contract belongs at the start of W1; it does not move Metadata UI implementation ahead of the execution work.
- **22 November 2026 — Scope retention:** the full UX critique applies to every lesson/workflow/selection in both views. All nine lessons are reviewed together. A scheduling summary cannot discard labels 1–31, the detailed teaching specification or the scenario-aware capture audit.
- **22 November 2026 — Current round boundary:** W0 is documentation consolidation/verification/publication only. W1–W3 remain queued, not executed, and their prior authorization remains recorded.
- **22 November 2026 — Implementation start:** the user explicitly instructed implementation to start. W1 is active from the published `916a9a9` baseline. W2/W3 retain their full scope and follow W1; this amendment supersedes the earlier W0-only round boundary.
- **22 November 2026 — Stop on errors:** the user subsequently instructed that errors/blockers be brought to them instead of continuing through scenarios. This supersedes the earlier unattended continuation instruction. After preserving evidence and completing safe cleanup, ask for direction before fixes or later conditions/scenarios. W1 is currently waiting at the retail baseline failure; the complete W2/W3 specifications remain retained.
- **22 November 2026 — Focused correction authorized:** the user replied “yes. let review and fix issue.” Review/fix the actual unsupported advice and evaluator false positive, add missed-check coverage and make orchestration stop after failed validation. Preserve the cancelled run and validate corrections independently. New errors/blockers still require stopping and asking; W2/W3 have not started.
- **22 November 2026 — Response enforcement authorized:** the focused prompt replay failed and execution stopped. The user chose “Add clarification and response validation (Recommended).” Add an explicit application-owned clarification/source-summary boundary, validate actual returned facts and response length, preserve native model proposals/violations, and acknowledge actual delivered context in subsequent requests. A passing public delivery does not establish native proposal compliance or improved model quality. Verify this focused change before further scenario execution.

- **22 November 2026 — Hosted-model diagnostics and inventory choice:** after the committed-source S3 run stopped at the first Gemma timeout, the user asked about remote serving. Read-only inventory checks establish endpoint/catalogue access only. The user approved bounded direct-endpoint probes followed by LiteLLM comparisons, and explicitly permits any working non-Nemotron NIM pool, including other model families. This supersedes the earlier requirement to use Gemma/GLM specifically. Preserve the failed pool and label the newly selected inventory; compare fixed/routed policies within the same verified pool. Do not call a small serving probe a completed scenario, silently change baseline/support models, or exceed existing workload limits.

Selected replacement pool: MiniMax `minimaxai/minimax-m3.1-flash` (efficient policy role) and Mistral `mistralai/mistral-large-4-1t-a52b` (capable policy role). Both completed bounded direct tool loops and matching LiteLLM loops with a controlled tool result. MiniMax proxy requests took 1,575/879 ms; Mistral took 10,108/5,572 ms. Application temperature remains zero. MiniMax uses chat-template low reasoning; Mistral uses high (the hosted endpoint rejected none). Fixed/routed deployments have identical per-model settings, retries remain disabled and all output ceilings remain 1,024. The owned retail proxy alone was refreshed; baseline/support models are unchanged. Four other direct candidates timed out at the 60-second probe deadline; Gemma 3 plain chat returned 404 despite its catalogue entry. These diagnostics establish basic serving only. Full retail acceptance and new demo promotion remain pending.

The pre-rerun Fabric configuration conflict is corrected with the user's approval: `build_config` omits the shared reasoning value for comparison aliases while retaining baseline/Hermes settings. Actual path check `e1e99623-ced9-4079-bd89-270942c5b24d` passed both fresh-memory first-turn conditions inside rebuilt OpenShell: MiniMax made three model calls, Mistral two, each returned native course facts and confirmed cleanup. All five provider-bound requests omitted a shared reasoning field and returned the expected model identity. The full offline suite passed 512 tests, including installed-adapter request forwarding. This verifies the corrected first-turn path, not the complete retail scenario. Resume the full retail run against the committed correction; any new blocker still requires a checkpoint.

- **22 November 2026 — Comparison Fabric correction authorized:** the user explicitly approved removing our builder's shared `reasoning_effort: none` only for comparison aliases, verifying actual Fabric → gateway → LiteLLM execution, then resuming the retail rerun if it passes. This is a defect in our application configuration builder, not established evidence of an upstream Fabric defect. Preserve baseline and Hermes settings, SDK versions, prior records and the stop-on-new-blocker rule.
- **22 November 2026 — Upstream throttling checkpoint:** the approved correction and two native path checks passed and were pushed as `eeb1969`. The resumed full retail run stopped after an upstream 429 during the first fixed MiniMax condition. All attempted resources were cleaned up. Proposed next action is explicit configurable request spacing and safe rate-limit-header capture, then only the failed MiniMax replay. No automatic retry, full rerun or later condition proceeds before the user's direction. Before immutable publication, also retain the routing verification/access/coverage fields currently omitted by the ordinary recording projection; full capture packs already preserve them.

- **22 November 2026 — Bounded 429 recovery authorized:** the user explicitly permitted waiting 30 seconds, then 60 seconds if rate limiting persists while collecting evidence. This supersedes the earlier no-automatic-retry rule only for HTTP 429 on the selected comparison-model calls. Implement at most two application-owned retries, each admitted/accounted separately, preserving failed attempts and any safe provider wait metadata. SDK/provider retries remain disabled; baseline/support defaults and the 120-call/1,024-token/total-request-deadline limits stay intact. Stop on exhausted recovery, longer provider-required waits or other new failures. First verify the failed MiniMax condition with saved public inputs/frozen facts in fresh memory; avoid repeating successful preparation merely to diagnose throttling.

- **22 November 2026 — UserSim review note retained for W2:** while W1 collection continued, the user requested saving detailed questions about persona/behaviour/probe inputs, custom authoring, the meaning of assistant, trajectories/Parquet, in-loop versus post-loop evaluation, report outputs and future Sim2Real diagnostics. Preserve them in [UX-US01](docs/ux-review-spec.md#usersim-questions-to-revisit-during-w2). Check the supplied upstream `main` references against the installed version during W2. This note does not change current collection or authorize new probes/evaluation/reporting/live experiments in W1.

- **22 November 2026 — Native-output checkpoint:** after the live 30-second recovery passed, fresh S1/S2 completed. Full retail then stopped on HTTP-200 malformed tool-call text in baseline turn 2, with no public budget yet and no comparison execution. Preserve the fourteen-call failed run and confirmed cleanup. The existing clarification currently follows a valid agent result. A pre-agent clarification branch was proposed for explicit user direction; do not implement it or rerun before that reply. No automatic retry is authorized for invalid answer content.

- **22 November 2026 — Early clarification approved through MCQ:** the user selected clarification before model/tool execution for missing budget/study days, followed by a focused test and resuming S3 if it passes. Keep the opening programme-information request runnable without spending constraints; clarify affordability/option-selection context before further model/tool work. Retain three public turns, native Guardrails and confirmed delivery; record the application-only turn explicitly without inventing a Fabric invocation, Relay event or model proposal. Preserve the failed native run and existing caps/SDKs. A recoverable hashed baseline is under ignored `.private/history/2026-11-22-early-clarification/`.

- **22 November 2026 — Interactive error checkpoints:** on each further genuine error, preserve evidence, complete safe cleanup, open one or more multiple-choice popup questions, and wait for the user's submitted answer before fixes or subsequent execution. The popup returns asynchronously: do not treat its tool acknowledgment, silence or elapsed time as the user's choice. Do not repeat the pending question in ordinary chat or immediately finalize as if it had been answered. Keep the current approval active for this correction.

- **22 November 2026, 18:43 SGT — Temporary autonomous repairs:** the user is away for approximately 90 minutes and explicitly suspended MCQ decision checkpoints during that absence, authorizing repair decisions on their behalf. Diagnose and resolve errors instead of bypassing them; retain failures, verify fixes and continue the agreed W1→W2→W3 implementation. Record decisions and actual results here and in verification. Preserve caps, private-data boundaries, compatible SDK environments and immutable evidence. This instruction supersedes the immediately preceding checkpoint rule during the stated absence; resume interactive questions when the user returns. It does not authorize false success, skipped required work or unrelated changes.

- **22 November 2026 — Overlap independent authoring during live verification:** the focused pre-agent test passed and full S3 resumed. To use the delegated work period effectively, W2 content/selection repair and W3's read-only capture reader may proceed independently while live verification runs. Final demo binding, evidence interpretation, publication and acceptance still depend on W1's actual results. This overlaps implementation work without bypassing failures or claiming later acceptance. A separate hashed UI/backend baseline is retained under ignored `.private/history/2026-11-22-teaching-ux/`.

- **22 November 2026 — Managed comparison evidence repair:** the next full run passed all comparison conditions but failed at managed delivery because our Intake reader decoded only the first MCP text block. During the authorized absence, repair the reader to preserve every returned comparison item, retain exact native identity and frozen-fact/cardinality validation, then verify the failed managed path and the whole scenario. The original 42-call failure and cleanup records remain unchanged. This is an application evidence-projection defect, not a provider or Helix serving failure.

- **22 November 2026 — Require retrieval before standalone retail recommendations:** full `b6699b6f` exposed a real omitted search, not missing telemetry. Its final diagnostic model returned HTTP 200 and repeated clarification despite current budget S$3,000/weekend preferences. During the delegated absence, require the first provider response of that standalone retail invocation to select structured `search_courses`; the maintained harness must still execute the actual MCP call. Release the requirement after validated selection, retain four tool rounds and the shared workload cap, and reject ignored/malformed selections. Defaults, support roles, photography, board games and the separate managed path remain unarmed. Preserve the 35-call failure; no automatic content retry or substituted tool result is introduced.

## Preserved architecture and scope boundaries

Preserve the existing four tabs and add only the requested Metadata tab in W3. Keep unrelated styling, typography, adjustable inspector, dataset browsing, one Simplified map and one Detailed map. Keep the scenario selector visible with a collapsible summary, one curated demo per scenario and no run-history selector. Entering the map, switching levels or resetting layout shows the whole architecture; explicit interaction focuses the relevant operations. The alternating journey timeline and its three phase bands remain without horizontal scrolling. W2 changes only the specified teaching content, selection/reference behavior and necessary supporting metadata/tests.

The existing guide resides in `web/` on SvelteKit/Svelte Flow. Preserve shared Python services, the version-1 worker, CLI, developer MCP and isolated compatible SDK environments. The restricted `--guide-only` worker remains distinct from legacy recovery. Playback/inspection never infer or deploy. The immutable [v0.2 source archive](docs/history/v0.2/INDEX.md), v0.1 evidence and previous recording packs remain history.

## Nine common journey stages

1. **Choose a test persona:** inspect, sample and lock an exact source record, separating public HF profile-only mode from Singapore NGC Extended.
2. **Create a situation:** authored constraints in photography/board games; source-seeded Designer hypotheses in retail learning, with original/derived lineage.
3. **Build and connect the agent:** Fabric configuration, selected Deep Agents or Hermes adapter, persistent memory, course MCP and model access.
4. **Run the application:** a bounded UserSim conversation over one persistent selected harness. Public messages and private simulator context stay separate.
5. **Investigate execution:** inspect the same saved turn/request, attributable native Relay events, course facts and role-labelled call ledger.
6. **Evaluate behaviour:** transparent application assertions in the first two presets; Helix Evals and explicit managed jobs introduced in scenario 3.
7. **Optimize model routing:** retain fixed access in photography/board games; inspect real Switchyard/LiteLLM decisions and separately named comparisons in retail learning.
8. **Configure behavioural safeguards:** application restrictions in photography; native Guardrails introduced through a separate policy demonstration in board games and reused in retail learning.
9. **Deploy with controlled access:** standalone OpenShell in the first two presets; Helix-managed OpenShell in scenario 3. Contain the application, selected harness and course tools throughout the conversation.

These are teaching positions, not nine public turns, mandatory SDK calls or automatic reruns. Controls apply during execution even when their explanation is later in the guide. Navigating never changes execution ownership or starts inference. Persist stable stage IDs and migrate earlier seven-stage indexes by their original meaning.

## Progressive scenario presets

- **Photography:** one public beginner/Saturday/S$50 request, Fabric/Deep Agents, fixed Nemotron via LiteLLM, read-only course MCP, Relay, application-owned assertions and standalone OpenShell. No Designer, Switchyard, native Guardrails or Helix dependency. Preserve unknown material fees and personal eligibility.
- **Board games:** two public turns, Fabric/Hermes, the same fixed model, an authored situation and standalone OpenShell. Preserve the honest no-match when the follow-up asks whether video-game design is the same as learning to play board games. Add a separate native Guardrails policy probe; the legitimate conversation remains allowed. No Designer, Switchyard or Helix.
- **Retail learning:** three public turns, Fabric/Deep Agents, Designer-generated hypothetical preferred-brand/salary columns, Switchyard with LiteLLM, Guardrails and Helix evaluation/managed operations. Salary S$2,500–3,499 stays private until turn 2; the explicit S$3,000 budget, weekends and shorter-study preference arrive in turn 3. Brand ambitions motivate learning; tools do not search jobs or establish employer requirements. Six months/S$20,000 remains hypothetical.

Helix is a control plane spanning agent operations, evaluation, experiments and hardening, not just a scorer. Only actually connected capabilities can count as implementation. Native Guardrails decisions, application assertions and OpenShell enforcement are different records. The suite demonstrates these capabilities progressively; they are reusable configuration choices, not scenario-specific application forks.

For a routing-policy comparison, hold the harness, public inputs and catalogue fixed and use a fixed candidate from the same approved MiniMax/Mistral pool. Fixed Nemotron versus that pool also changes inventory and must be labelled accordingly. The original Gemma/GLM failures remain historical evidence; their replacement was explicitly authorized. Confirm exact available NIM IDs and the pinned experimental integration's supported semantics. Harness comparisons use a fixed model and common inputs; different stories cannot establish harness quality.

## Implemented baseline before this change program

The entries below describe work already implemented before W0. They are not completion claims for W1–W3, and historical review wording does not override the current ledger.

1. **Wireframe and housekeeping delivered:** nine-stage UX, progressive presets and verified private output archives. The user then authorised implementation. Preserve archives and unresolved ownership records.
2. **Shared foundation implemented, review pending:** versioned preset metadata, strict execution contract, source locking, public-only advisor context, persistent Fabric runtime, budgets, cancellation/recovery, portable sources and run-scoped local artifacts.
3. **Photography implemented, review pending:** native standalone OpenShell contains the persistent Fabric/Deep Agents application and MCP. One real UserSim turn, fixed LiteLLM access, Relay and transparent saved-response assertions; no Designer, Switchyard, native Guardrails or Helix operation. See [verification](docs/verification.md) for the completed run, preserved failures and limits.
4. **Board games implemented:** two public UserSim turns over persistent Fabric/Hermes, native MCP no-match, native Guardrails input/output checks and a separate negative probe, Relay and standalone OpenShell. Curated run `938bdb3f-568e-442e-889f-fed046edf5a0` passes 11 application assertions and cleanup; native UserSim flags and failed development conditions remain visible. Photography regression `7b4ae74b-f497-4834-a370-f5dea223c862` passes 9 assertions and cleanup.
5. **Retail learning implemented, requested-pool comparison incomplete:** run `8542330d-d6df-494e-8509-d81a5841d69e` has actual Designer lineage, three public turns, request-level disclosure audits, 20/20 native Helix-scored criteria, a completed durable job and a cleaned-up managed OpenShell session. Requested Gemma/GLM conditions timed out; the separate reachable-Nemotron comparison completed with native Switchyard decisions. Overall run status remains failed. See [retail integration](docs/retail-integration.md) and [verification](docs/verification.md).

Use reusable application packages with compatible harness-specific environments where necessary. Do not bake persona rows or scenarios into images, restart a harness per turn, copy private memory into managed deployment or silently fall back from OpenShell. Preserve the existing recorded Docker ingress and external-driver limitations as historical evidence, not new architectural requirements.

## Evidence and documentation continuity

Code links resolve allowlisted identifiers and repository-relative paths; logs use opaque artifact IDs. An unimplemented adapter shows an explicit unavailable state rather than an invented code path or native decision. Keep current working-tree references separate from the revision of any recording. Playback and inspection make zero inference calls.

The user subsequently requested `dev` from GitHub `main`, with each completed round committed and pushed. Fixed sanitized recording packs are checked in under `recordings/`, with scenario-specific GitHub log permalinks and interpreted proof facts in the panel. Separate manifest-verified companions add configuration/lifecycle/normalized-result projections from each matching run without changing immutable packs. Preserve private failures and originals outside Git. All three scenarios have independent packs; partial verification stays visible. Future live-log linking is deferred; keep `main` unchanged until requested.

Update the current README, [walkthrough](docs/learning-guide.md), architecture, contracts, decisions and [verification](docs/verification.md) together. The [output housekeeping policy](docs/output-housekeeping.md) covers private archives and recovery; these are separate from the immutable public v0.1/v0.2 source archives. Raw profiles, conversations and traces remain outside Git.


## Review-runtime amendment · 23 November 2026

The reported review-server import overlay was investigated and the exact owned
port-5189 Vite process restarted after preserving its log/PID and hashed source
baseline. Browser rendering at the shared URL was checked for all three scenarios,
both map levels, Detailed operations, five tabs and reload. The [append-only A11 record](docs/audits/2026-11-22-integration-audit.md#a11--review-server-error-overlay-and-readiness-check--23-november-2026)
retains the failed HTTP-only readiness assumption and diagnostic cancellations.
No application source, recordings, SDK versions or scenario execution changed.
This completed runtime-recovery round is identified by the Git commit containing
this entry; developer acceptance and findings 4, 5 and A9 remain open.


## W4 amendment · 27 November 2026 · v0.3.0

The user explicitly requested implementation of the approved plan, both execution
viewers and richer local-only historical advisor traces. Their final correction
freezes all original step/component/operation titles; the approved body voice
does not authorize unrelated content changes. Phoenix supersedes the earlier
collector exclusion for this round only.

- [x] Preserve recoverable source baseline and hash all protected native/public evidence.
- [x] Append the distinct feedback 1–48 register and approved nine-step body reference.
- [x] Rewrite and review all lesson/concept/action/library/operation bodies.
- [x] Apply first-page changes, preferred-name display and v0.3.0 review badge.
- [x] Implement condition/turn context, deployment selector, readable graph routes and Metadata provenance.
- [x] Explain evaluations, judges, Designer outputs, policy probes and five routing comparisons with measured usage.
- [x] Implement read-only in-app execution viewer and isolated local Phoenix historical import.
- [x] Verify all 94 historical spans, privacy, idempotence and zero model/deployment execution during inspection.
- [x] Review all 54 lesson/view pages and reachable selections; run relevant automated/browser/archive checks.
- [x] Append actual verification/audit outcomes; scan final diff and staged data; commit/push verified round to dev. Implementation: `6ec971e64552e21ae5463e5f0c375f0c247dd7ea`.

Selected demos and SDK pins remain unchanged. The application now displays
v0.3.0 · Developer review; protocol/storage/recording versions retain their own
identities. Main remains unchanged. Current checks: 759 Python tests, 69 web unit
tests, 42 browser cases, zero Svelte errors/warnings, production build, Ruff,
documentation/archive integrity and actual Phoenix read-back/browser review.
Four final focused browser cases and the dragged-sandbox geometry case also
passed. The final staged-content scan found no private-data/credential exposure;
publication to origin/dev was verified, with origin/main still at
`b49cd85b506848e2d3ac64372387b7c9408adb33`. This checklist is implementation tracking,
not a new approval gate or UX acceptance.


## W5 amendment · 2 December 2026 · Integration Map

Scope: the four graph requests in UX-20261202-G01–G04. Application release remains
v0.3.0. Preserve all nine titles and bodies, source profiles, SDK versions and
recording evidence. Baseline `c01883f` is recoverable locally before this round.

- [x] Widen local corridors without resizing cards; reduce unnecessary bends and
  prefer nearby label space over routes around the drawing.
- [x] Restore highlighted direction markers, keeping overview and reduced-motion
  states still. Distinguish preparation with long dashes and requests with a
  solid line; share those styles with the legend.
- [x] Remove label borders, keep labels close to their own path and keep path
  geometry unchanged when labels are toggled.
- [x] Preserve saved layouts containing moved blocks and their viewports. Exact
  preceding default positions adopt the new spacing and refit; custom layouts
  change only through an explicit Reset layout.
- [x] Verify all 60 scenario/view/lesson-or-overview states plus managed boundaries,
  representative header dragging, saved/reloaded layouts and narrow sizes.
- [x] Finish regression/documentation/preservation checks and staged-content scan;
  commit and push the verified round to `dev`, keeping `main` unchanged.
- [x] Refresh only the owned review server at port 5193 and inspect the actual
  production page. Leave Phoenix and recorded execution untouched.


W5 publication: implementation `ce0c10cc14521d117b9ba0371ae9bfac7e42e2e7` was
pushed to `origin/dev`. Remote `main` remains
`b49cd85b506848e2d3ac64372387b7c9408adb33`. All 15 staged implementation files
passed the scope/credential scan. Actual Chromium inspection of the refreshed
production server on `http://127.0.0.1:5193/` verified the new graph behaviour,
matching source links, six API GETs, zero writes and zero page errors. Phoenix
remains available and unchanged. This documentation-only completion commit
records publication; developer acceptance remains open.


## W6 amendment · 2 December 2026 · Guide link reliability

- [x] Preserve recoverable `5cb56c4` baseline and inventory all five tabs, all
  scenario/view lessons, components, operations, conditions and Metadata links.
- [x] Separate link placements from unique targets and HTTP resources; distinguish
  valid Git paths from successful remote file-page rendering.
- [x] Reproduce GitHub 503 unicorn errors, preserve first attempts and retries,
  and check external resources and actual Phoenix project data.
- [x] Route published evidence directly to exact revision-pinned GitHub raw files;
  retain existing hash guards, source-code line anchors, canonical `github_url`
  metadata and local preview APIs. Do not edit immutable recordings.
- [x] Verify all 526 proposed raw evidence resources against committed bytes;
  pass 154 focused Python, 71 web unit and all 53 browser cases with opt-ins.
- [x] Investigate the broader Python result: 789 passed, one pre-existing
  date-sensitive baking-course test fails after its 1 December closing date.
  Baseline/current match; leave unrelated catalogue/test bytes unchanged.
- [x] Check documentation, preservation, staged content and publish to `dev`.
- [x] Refresh only the owned guide; repeat the production UI inventory, verify
  actual final link targets and internal Metadata navigation, and report final
  checked/broken/resolved/remaining counts. Keep `main` and Phoenix unchanged.

W6 publication: `bc903ab48e916a765747bf8723150675fbc6b2c8` is pushed to
`origin/dev`. The refreshed port-5193 guide passed the same 1,383-state inventory
with 3,583 anchor placements and 438 unique targets. Final HTTP/hash checks
verified all targets, with zero remaining or unverified. All 230 internal
Metadata actions passed their authored requirement/condition checks, across
70 distinct destinations. Earlier 503/429 responses remain in the private audit;
three final GitHub viewer resources passed a low-rate cooldown retry. No models,
deployments, imports or unrelated UI changes were made. `main` remains
`b49cd85b506848e2d3ac64372387b7c9408adb33`. The following completion commit
changes documentation only. Developer acceptance remains open.


## W7 amendment · 2 December 2026 · Historical Phoenix visibility

- [x] Preserve recoverable `4931bcb` baseline, complete audit prefix and import receipt hash.
- [x] Reproduce zero counters with Last 7 Days and verify all nine projects,
  94 original spans and ten trace groups through read-only APIs.
- [x] Confirm an absolute historical range displays all traces in the actual
  Phoenix project page; distinguish absent session IDs from missing traces.
- [x] Add fixed recorded bounds to existing condition/project/trace links,
  including managed and application-only-turn inspection.
- [x] Verify focused regressions and actual condition links without import,
  database writes, inference or Phoenix restart.
- [x] Recheck protection hashes and staged content; publish to `dev`, retain
  `main`, and refresh only the owned guide as needed.

W7 publication: `96ea00cc18646d972354b78a4e0ae5865be9d024` is pushed to
`origin/dev`. The owned port-5193 guide now emits recorded fixed dates. Browser
checks passed all eight rendered anchors, nine project targets, ten trace detail
views and the all-projects page with ten visible trace groups. Phoenix remains
the same owned process, with all 94 original records and the import receipt
unchanged. Code tests, independent response comparison and the seven-file
publication scan passed. The subsequent documentation-only completion preserves
`main` and records the production results; it does not assert user acceptance.


## W8 amendment · 2 December 2026 · Readable GitHub evidence

- [x] Save recoverable `ac8e488` baseline, protected hashes and full audit prefix.
- [x] Restore the shared helper's readable, exact-commit file-page destination;
  preserve every existing hash/path guard and interface field.
- [x] Verify current lessons/Metadata and retained artifact outputs contain no
  raw-host URLs; validate every referenced commit, path and source line.
- [x] Record 116 Python passes and the initial four-case browser pass, preserving
  the later external 503 failures and final readable Designer visits separately.
- [x] Check documentation, protected records and staged content; publish to
  `dev`, preserving `main` and all unrelated UI/execution data.
- [x] Refresh only the owned guide and verify actual production links; leave
  Phoenix and its historical date ranges/imports unchanged.

W8 publication: `d90e114d87ba9ff89e880e83f2df8e4e82236e10` is pushed to
`origin/dev`. Both production Designer links returned readable GitHub HTML with
HTTP 200 on one visit each, matching their exact public hashes. Six complete
lesson/Metadata API payloads contain no raw-host URLs. Code anchors and Phoenix
historical ranges remain valid; the Phoenix process/import receipt are unchanged.
The 14-file publication scan, protected hashes and complete audit prefix passed.
The following documentation-only completion preserves `main` and the earlier
external-failure evidence without claiming uninterrupted GitHub availability.
