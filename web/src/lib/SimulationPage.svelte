<script lang="ts">
  import { tick } from 'svelte';
  import IntegrationGraph from './IntegrationGraph.svelte';
  import PanelDivider from './PanelDivider.svelte';
  import SimulationResults from './SimulationResults.svelte';
  import { componentById, liveMapId, liveMockMapId, operationById, simpleBlocks } from './lessonArchitecture';
  import { stages } from './content';
  import { renderMarkdown } from './markdown';
  import type { PersonaSource, ProfilePage, SourceRecord } from './profileTypes';
  import { apiPath } from './urls';
  import {
    activeSimulationOperations, mockSimulation, simulationRequest, SessionRequestError, terminalStatuses,
    type Capability, type EvidenceArtifact, type RunTicket, type SessionStatus, type SimulationMode
  } from './simulationSession';

  let { shown }: { shown: boolean } = $props();
  const modes: { value: SimulationMode; label: string; description: string }[] = [
    { value: 'free-flow', label: 'Free flow', description: 'Enter a goal for a natural conversation.' },
    { value: 'random-case', label: 'Random case', description: 'Draw from the approved experiments when you simulate.' },
    { value: 'related-case', label: 'Find a related case', description: 'Draw from the approved experiments that match your query.' }
  ];
  let mode = $state<SimulationMode>('free-flow');
  let goal = $state(''), related = $state(''), maxTurns = $state<number | undefined>(3);
  let source = $state<PersonaSource>('ngc'), persona = $state<SourceRecord | null>(null);
  let pickerOpen = $state(false), profileSearch = $state(''), profiles = $state<ProfilePage | null>(null);
  let profilePending = $state(false), profileError = $state('');
  let capability = $state<Capability | null>(null), capabilityError = $state('');
  let details = $state(false), labels = $state(true), graph = $state<{ fit: () => void }>();
  let inspected = $state<{ component: string; operation: string } | null>(null);
  let viewportWidth = $state(1400), wantedWidth = $state(540);
  let ticket = $state<RunTicket | null>(null), status = $state<SessionStatus | null>(null);
  let starting = $state(false), cancelling = $state(false), cancelRequested = $state(false);
  let startError = $state(''), readError = $state(''), capabilityRefresh = $state(0);
  let pendingAttempt: { signature: string; key: string } | null = null;
  const initialStatus: SessionStatus = { run: { status: 'queued' }, conversation: [] };
  const chosenCase = $derived(status?.case ?? ticket?.case);
  const mock = $derived(mockSimulation(status, chosenCase));
  const mapId = $derived(mock ? liveMockMapId : liveMapId);
  const operations = $derived(activeSimulationOperations(status, mock));
  const ended = $derived(!!status && terminalStatuses.has(status.run.status));
  const waitingForScore = $derived(status?.report?.status === 'pending' || status?.report?.status === 'running');
  const hasRun = $derived(starting || ticket !== null);
  const query = $derived(mode === 'free-flow' ? goal.trim() : mode === 'related-case' ? related.trim() : '');
  const validTurns = $derived(Number.isInteger(maxTurns) && maxTurns! >= 1 && maxTurns! <= 10);
  const canStart = $derived(!!capability?.enabled && !!persona && validTurns && !starting
    && !ticket && (mode === 'random-case' || !!query));
  const panelMin = 365;
  const panelMax = $derived(Math.max(panelMin, Math.min(770, viewportWidth - 360)));
  const panelWidth = $derived(Math.max(panelMin, Math.min(panelMax, wantedWidth)));
  const stageTitle = $derived(stages.find(stage => stage.id === status?.run.stage)?.title);
  const progressLabel = $derived.by(() => {
    const event = status?.events?.at(-1);
    return event?.stage === status?.run.stage ? event?.label ?? stageTitle : stageTitle;
  });
  const blockTitle = $derived.by(() => {
    const id = inspected?.component;
    return id && (componentById[id]?.title ?? simpleBlocks(liveMapId).find(block => block.id === id)?.title);
  });
  const selectedOperation = $derived(inspected && operationById[inspected.operation]);
  const pageActivity = new Set<AbortController>();

  function makeRequestController() {
    const controller = new AbortController();
    pageActivity.add(controller);
    return controller;
  }
  function dropController(controller: AbortController) { pageActivity.delete(controller); }
  function clearRun() {
    ticket = null; status = null; starting = false; cancelling = false; cancelRequested = false;
    pendingAttempt = null; readError = ''; startError = ''; inspected = null;
  }
  function pageEnded() {
    for (const controller of pageActivity) controller.abort();
    pageActivity.clear();
    clearRun();
    persona = null; profiles = null; profilePending = false; profileError = ''; pickerOpen = false;
    goal = ''; related = ''; profileSearch = ''; maxTurns = 3; mode = 'free-flow';
  }

  $effect(() => {
    void capabilityRefresh;
    if (!shown || capability) return;
    // Fetch on first entry and on explicit retry, never as part of recorded playback.
    const controller = makeRequestController();
    capabilityError = '';
    simulationRequest<Capability>('capabilities', controller.signal)
      .then(value => { if (!controller.signal.aborted) capability = value; })
      .catch(error => { if (!controller.signal.aborted) capabilityError = message(error); })
      .finally(() => dropController(controller));
    return () => { controller.abort(); dropController(controller); };
  });
  $effect(() => {
    if (shown) void tick().then(() => graph?.fit());
  });
  $effect(() => {
    const current = ticket;
    if (!shown || !current) return;
    const controller = makeRequestController();
    let timer: ReturnType<typeof setTimeout>;
    async function poll() {
      try {
        const value = await simulationRequest<SessionStatus>('status', controller.signal, {
          run_id: current!.run_id, session_key: current!.session_key
        });
        if (controller.signal.aborted) return;
        status = value; readError = '';
        if (!terminalStatuses.has(value.run.status) || ['pending', 'running'].includes(value.report?.status ?? '')) {
          timer = setTimeout(poll, 1400);
        }
      } catch (error) {
        if (controller.signal.aborted) return;
        const errorText = message(error);
        if (error instanceof SessionRequestError && [401, 403, 404, 410].includes(error.status)) {
          clearRun();
          startError = errorText;
          return;
        }
        readError = errorText;
        timer = setTimeout(poll, 2800);
      }
    }
    void poll();
    return () => { clearTimeout(timer); controller.abort(); dropController(controller); };
  });

  function message(error: unknown) {
    return error instanceof Error ? error.message : 'The live request could not be completed.';
  }
  function chooseSource(event: Event) {
    source = (event.currentTarget as HTMLSelectElement).value as PersonaSource;
    persona = null; profiles = null; profileError = ''; pickerOpen = false;
  }
  function profileName(record: SourceRecord, index?: number) {
    const row = record.profile;
    const name = [row.first_name, row.middle_name, row.last_name]
      .filter(value => typeof value === 'string' && value.trim()).join(' ');
    return name || (index !== undefined ? `Profile ${index}` : 'Selected profile');
  }
  function profileSummary(record: SourceRecord) {
    return [record.profile.age ? `Age ${record.profile.age}` : '',
      record.profile.occupation, record.profile[record.source === 'ngc' ? 'district' : 'planning_area']]
      .filter(value => typeof value === 'string' && value.trim()).join(' · ');
  }
  async function readProfiles(signal: AbortSignal, params: URLSearchParams): Promise<ProfilePage> {
    const response = await fetch(apiPath(`/api/personas?${params}`), { signal, cache: 'no-store' });
    const value = await response.json().catch(() => null);
    if (!response.ok || !value) throw new Error(value?.error || 'The selected persona dataset is unavailable.');
    return value as ProfilePage;
  }
  async function loadProfiles(offset = 0, random = false, search = profileSearch) {
    if (profilePending || hasRun) return;
    const controller = makeRequestController();
    profilePending = true; profileError = '';
    try {
      const params = new URLSearchParams({ source, offset: String(offset), limit: random ? '1' : '6' });
      if (!random && search.trim()) params.set('search', search.trim());
      const firstPage = await readProfiles(controller.signal, params);
      if (controller.signal.aborted) return;
      if (random) {
        if (!firstPage.total) throw new Error('No original personas are available in this source.');
        const index = Math.floor(Math.random() * firstPage.total);
        if (index) params.set('offset', String(index));
        const result = index ? await readProfiles(controller.signal, params) : firstPage;
        if (controller.signal.aborted) return;
        if (!result.records[0]) throw new Error('The sampled profile is unavailable. Try another draw.');
        choosePersona(result.records[0]);
      } else { profiles = firstPage; }
    } catch (error) {
      if (!controller.signal.aborted) profileError = message(error);
    } finally {
      if (!controller.signal.aborted) profilePending = false;
      dropController(controller);
    }
  }
  function choosePersona(record: SourceRecord) {
    persona = record; pickerOpen = false; profiles = null; profileError = '';
  }
  function openPicker() {
    pickerOpen = !pickerOpen;
    if (pickerOpen && !profiles) void loadProfiles();
  }

  async function start(event: SubmitEvent) {
    event.preventDefault();
    if (!canStart || !persona) return;
    const controller = makeRequestController();
    const input = {
      mode, query, source: persona.source, source_id: persona.source_id,
      original_sha256: persona.original_profile_sha256, max_turns: maxTurns
    };
    const signature = JSON.stringify(input);
    if (pendingAttempt?.signature !== signature) pendingAttempt = { signature, key: crypto.randomUUID() };
    starting = true; startError = ''; status = null;
    try {
      const value = await simulationRequest<RunTicket>('start', controller.signal, {
        ...input, request_key: pendingAttempt.key
      });
      if (controller.signal.aborted) return;
      if (!value.run_id || !value.session_key) throw new Error('The simulation did not return a session receipt.');
      ticket = value; status = initialStatus; pickerOpen = false; profiles = null; inspected = null;
    } catch (error) {
      if (!controller.signal.aborted) startError = message(error);
    } finally {
      if (!controller.signal.aborted) starting = false;
      dropController(controller);
    }
  }
  async function cancel() {
    if (!ticket || cancelling || ended || cancelRequested) return;
    const controller = makeRequestController();
    cancelling = true; readError = '';
    try {
      await simulationRequest('cancel', controller.signal, { run_id: ticket.run_id, session_key: ticket.session_key });
      if (!controller.signal.aborted) cancelRequested = true;
    } catch (error) {
      if (!controller.signal.aborted) readError = message(error);
    } finally {
      if (!controller.signal.aborted) cancelling = false;
      dropController(controller);
    }
  }
  async function openArtifact(artifact: EvidenceArtifact) {
    if (!ticket) throw new Error('This simulation session has ended.');
    const controller = makeRequestController();
    try {
      return await simulationRequest('artifact', controller.signal, {
        run_id: ticket.run_id, session_key: ticket.session_key, artifact_id: artifact.id
      });
    } finally { dropController(controller); }
  }
  function runLabel(value: string) {
    return ({ queued:'Queued', running:'Running', completed:'Completed', cancelled:'Cancelled',
      failed:'Failed', interrupted:'Interrupted', recovery_required:'Cleanup requires operator attention'
    } as Record<string, string>)[value] ?? value.replaceAll('_', ' ');
  }
</script>

<svelte:window onpagehide={pageEnded} />

<section class="map-page simulation-page" aria-label="Live simulation workspace" data-testid="simulation-page">
  <div class="map-toolbar">
    <div class="toolbar-group" aria-label="Simulation map detail">
      <button type="button" class:pressed={!details} aria-pressed={!details} onclick={() => details = false}>Simplified</button>
      <button type="button" class:pressed={details} aria-pressed={details} onclick={() => details = true}>Detailed</button>
    </div>
    <label class="checkbox-label"><input type="checkbox" bind:checked={labels} /> Arrow labels</label>
    <button type="button" class="fit-map" onclick={() => graph?.fit()}>Fit map</button>
  </div>
  <div class="workspace" bind:clientWidth={viewportWidth} style:--inspector-width={`${panelWidth}px`}>
    <div class="graph-column">
      <div class="canvas-caption"><span>{mock ? 'UserSim mock tool exercise' : progressLabel ?? 'Watch the architecture as the simulation runs.'}</span>
        <span class="illustration-label">{operations.length ? 'Live progress' : 'Architecture overview'}</span></div>
      <div class="graph-host">
        {#if shown}
          <IntegrationGraph bind:this={graph} detailed={details} scenarioId={mapId} active={operations}
            focused={!!operations.length} {labels} selected={inspected?.component ?? null}
            oninspect={(component, operation) => inspected = { component, operation: operation ?? '' }} />
        {/if}
      </div>
    </div>
    <PanelDivider value={panelWidth} min={panelMin} max={panelMax} controls="simulation-inspector"
      label="Resize simulation panel" onresize={width => wantedWidth = width} onreset={() => wantedWidth = 540} />
    <aside class="inspector simulation-inspector" id="simulation-inspector" aria-label="Simulation session">
      <header class="trace-heading"><strong>Simulate a Session</strong></header>
      <div class="inspector-content">
        {#if inspected}
          <div class="component-note">
            <div><strong>{selectedOperation?.title ?? blockTitle}</strong>
              {#if selectedOperation}<p class="small muted">{selectedOperation.owner}</p>{/if}</div>
            <button type="button" aria-label="Close component selection" onclick={() => inspected = null}>Close</button>
          </div>
        {/if}
        {#if !ticket}
          {#if capabilityError || (capability && !capability.enabled)}
            <div class="unavailable">
              <p role="status">{capabilityError || capability?.reason || 'Live simulation is currently unavailable.'}</p>
              <button type="button" onclick={() => { capability = null; capabilityRefresh++; }}>Check again</button>
            </div>
          {:else if !capability}<p class="small muted" role="status">Checking live simulation availability…</p>{/if}

          <form onsubmit={start}>
            <fieldset disabled={starting} class="modes">
              <legend>How do you want to start?</legend>
              {#each modes as option (option.value)}
                <label class="mode-option">
                  <input type="radio" name="simulation-mode" value={option.value} bind:group={mode} />
                  <span><strong>{option.label}</strong><small>{option.description}</small></span>
                </label>
              {/each}
              {#if mode !== 'random-case'}
                <label class="field">{mode === 'free-flow' ? 'Learning goal' : 'Case query'}
                  {#if mode === 'free-flow'}<input type="text" bind:value={goal} maxlength="500" placeholder="Find a beginner course in data analysis" required />
                  {:else}<input type="text" bind:value={related} maxlength="500" placeholder="Course instalments" required />{/if}
                </label>
              {/if}
            </fieldset>
            <fieldset disabled={starting} class="persona-controls">
              <legend>Original Singapore persona</legend>
              <label class="field">Distribution
                <select value={source} disabled={profilePending} onchange={chooseSource}>
                  <option value="ngc">Singapore NGC Extended</option>
                  <option value="hf-profile-only">Singapore HF (profile only)</option>
                </select>
              </label>
              <div class="picker-actions">
                <button type="button" disabled={profilePending} onclick={openPicker}>{pickerOpen ? 'Close browser' : 'Browse personas'}</button>
                <button type="button" disabled={profilePending} onclick={() => loadProfiles(0, true)}>Pick a random persona</button>
              </div>
              {#if persona}
                <div class="selection" data-testid="selected-live-persona">
                  <strong>{profileName(persona)}</strong><p class="small">{profileSummary(persona)}</p>
                  <details><summary>Source record</summary>
                    <p class="small">Revision <code>{persona.source_revision}</code><br />SHA-256 <code>{persona.original_profile_sha256}</code></p>
                  </details>
                </div>
              {/if}
              {#if profileError}<p class="error" role="alert">{profileError}</p>{/if}
              {#if profilePending}<p class="small muted" role="status">Reading original profiles…</p>{/if}
              {#if pickerOpen}
                <div class="picker">
                  <label class="field">Search profiles<input type="text" bind:value={profileSearch} maxlength="200" /></label>
                  <button type="button" disabled={profilePending} onclick={() => loadProfiles()}>Search profiles</button>
                  {#if profiles}
                    {#if profiles.records.length}
                      <ul>
                        {#each profiles.records as record, index (record.source_id)}
                          <li><button type="button" onclick={() => choosePersona(record)}><strong>{profileName(record, profiles!.offset + index + 1)}</strong><small>{profileSummary(record)}</small></button></li>
                        {/each}
                      </ul>
                      <div class="picker-actions">
                        <button type="button" disabled={profilePending || profiles.offset === 0}
                          onclick={() => loadProfiles(Math.max(0, profiles!.offset - profiles!.limit))}>Previous profiles</button>
                        <button type="button" disabled={profilePending || !profiles.has_more}
                          onclick={() => loadProfiles(profiles!.offset + profiles!.limit)}>Next profiles</button>
                      </div>
                    {:else}<p class="small muted">No originals matched the search.</p>{/if}
                  {/if}
                </div>
              {/if}
            </fieldset>
            <label class="field turn-field">Maximum turns
              <input type="number" min="1" max="10" step="1" required bind:value={maxTurns} disabled={starting} />
            </label>
            {#if startError}<p class="error" role="alert">{startError}</p>{/if}
            <button type="submit" class="primary" disabled={!canStart}>{starting ? 'Submitting…' : 'Simulate'}</button>
            <p class="session-note small muted">Keep this browser tab open to see the live session and results.</p>
          </form>
        {:else if status}
          {#if chosenCase}<h2>{chosenCase.title}</h2>
            <p class="small muted">UserSim probe: <code>{chosenCase.probe}</code>{#if chosenCase.goal} · {chosenCase.goal}{/if}</p>
          {:else}<h2>Simulation session</h2>{/if}
          {#if mock}<p class="small muted">Enrolment and payment actions in this case use simulated tools.</p>{/if}
          <div class="run-bar">
            <p role="status"><strong>{runLabel(status.run.status)}</strong>
              {#if status.run.status === 'queued'} · Waiting for the worker{/if}
              {#if progressLabel && status.run.status === 'running'} · {progressLabel}{/if}
              {#if cancelRequested && !ended} · Cancellation requested{/if}
            </p>
            {#if !ended}<button type="button" disabled={cancelling || cancelRequested} onclick={cancel}>Cancel simulation</button>{/if}
          </div>
          {#if readError || status.run.error}<p class="error" role="alert">{readError || status.run.error}</p>{/if}
          <section class="conversation" aria-label="Live public conversation">
            {#if status.conversation?.length}
              {#each status.conversation as item}
                <article class="conversation-message">
                  <span>{item.role === 'user' ? 'Learner' : 'Advisor'}{item.turn ? ` · Turn ${item.turn}` : ''}</span>
                  {@html renderMarkdown(item.content)}
                </article>
              {/each}
            {:else}<p class="small muted">No public messages have been recorded.</p>{/if}
          </section>
          {#if ended || status.report}
            <SimulationResults {status} {chosenCase} onpreview={openArtifact} />
          {/if}
          {#if ended && !waitingForScore}
            <button type="button" onclick={clearRun}>New simulation</button>
          {/if}
        {/if}
      </div>
    </aside>
  </div>
</section>

<style>
  .simulation-inspector{background:#fff}
  .simulation-inspector .inspector-content{padding:22px 24px}
  .fit-map{margin-left:auto}
  fieldset{padding:0;border:0;margin:0 0 18px;min-width:0}
  legend{font-weight:650;font-size:14px;margin-bottom:9px;padding:0}
  .mode-option{display:flex;align-items:flex-start;gap:10px;padding:9px 10px;margin-bottom:6px;border:1px solid var(--line);border-radius:5px;color:var(--ink);cursor:pointer}
  .mode-option:has(:checked){background:#f2f8f6;border-color:#8ebbb2}
  .mode-option input{margin-top:3px;accent-color:var(--teal)}
  .mode-option strong,.mode-option small{display:block;letter-spacing:0;font-size:13px}
  .mode-option small{font-weight:400;font-size:12px;color:var(--muted);margin-top:3px}
  .field{margin-top:10px}.field input,.field select{display:block;margin-top:4px}
  .turn-field input{width:90px;border:1px solid var(--line);border-radius:4px;padding:8px 9px;color:var(--ink);background:#fff}
  .picker-actions,.run-bar,.component-note{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
  .selection,.picker,.component-note,.unavailable{padding:12px;border:1px solid var(--line);border-radius:5px;margin:12px 0;overflow-wrap:anywhere}
  .component-note{justify-content:space-between}.component-note p{margin:4px 0 0}
  .selection p,.unavailable p{margin:5px 0 9px}
  .picker ul{padding:0;margin:10px 0;list-style:none}.picker li button{width:100%;text-align:left;margin:3px 0}
  .picker li small{display:block;color:var(--muted);margin-top:3px}
  .session-note{margin-top:9px}.run-bar{justify-content:space-between;padding:10px 0;border-top:1px solid var(--line)}
  .run-bar p{margin:0;font-size:13px}.error{color:#8d3e2a}
  .conversation{margin:12px 0 18px}
  @media(max-width:900px){.simulation-inspector .inspector-content{padding:18px}.simulation-page .graph-column{min-height:300px}.simulation-page .graph-host{height:300px}}
</style>
