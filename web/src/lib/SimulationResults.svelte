<script lang="ts">
  import { stages } from './content';
  import { artifactStage, type CaseSummary, type EvidenceArtifact, type SessionStatus } from './simulationSession';

  let { status, chosenCase, onpreview }: {
    status: SessionStatus; chosenCase?: CaseSummary;
    onpreview: (artifact: EvidenceArtifact) => Promise<unknown>;
  } = $props();
  let preview = $state<{ id: string; path: string; content?: string; error?: string } | null>(null);
  let requestNumber = 0;
  const report = $derived(status.report);
  const checks = $derived(report?.checks ?? []);
  const toolEvidence = $derived(status.artifacts?.find(artifact => artifact.path === 'tool-results.json'));
  const scoringGroups = $derived([
    { name: 'Application checks', items: checks.filter(check => check.source === 'application') },
    { name: 'Post-run judge', items: checks.filter(check => check.source === 'judge') },
    { name: 'Other checks', items: checks.filter(check => !['application', 'judge'].includes(check.source ?? '')) },
  ].filter(group => group.items.length));
  const groups = $derived(stages.map(stage => ({
    ...stage, artifacts: (status.artifacts ?? []).filter(artifact => artifactStage(artifact) === stage.id)
  })));
  const progress = $derived((status.events ?? []).filter(event => event.label));
  const links = $derived([
    ['Approved case index', chosenCase?.index_url],
    ['Experiment generator source', chosenCase?.generator_url],
    ['Exact case source', chosenCase?.case_url]
  ].filter((row): row is [string, string] => typeof row[1] === 'string' && /^https:\/\//i.test(row[1])));

  async function openArtifact(artifact: EvidenceArtifact) {
    const request = ++requestNumber;
    preview = { id: artifact.id, path: artifact.path };
    try {
      const value = await onpreview(artifact);
      const data = value && typeof value === 'object' && 'content' in value ? value.content : value;
      if (request === requestNumber) preview = {
        id: artifact.id, path: artifact.path,
        content: typeof data === 'string' ? data : JSON.stringify(data, null, 2) ?? 'No preview was returned.'
      };
    } catch (error) {
      if (request === requestNumber) preview = {
        id: artifact.id, path: artifact.path,
        error: error instanceof Error ? error.message : 'This evidence could not be previewed.'
      };
    }
  }
  function closeArtifact() { requestNumber++; preview = null; }

  function checkLabel(status: string) {
    return ({pass:'Passed', passed:'Passed', fail:'Failed', failed:'Failed', unknown:'Unknown',
      not_applicable:'Not applicable', 'not-applicable':'Not applicable'} as Record<string,string>)[status] ?? status.replaceAll('_',' ');
  }
</script>

<section class="results" aria-labelledby="simulation-results-heading">
  <h2 id="simulation-results-heading">Results</h2>
  {#if report?.summary}<p>{report.summary}</p>{/if}
  <dl class="receipt">
    {#if chosenCase}<div><dt>Case</dt><dd>{chosenCase.title}{chosenCase.revision ? ` · ${chosenCase.revision}` : ''}</dd></div>
      <div><dt>UserSim probe</dt><dd><code>{chosenCase.probe}</code></dd></div>{/if}
    {#if chosenCase?.situation?.title}<div><dt>Situation</dt><dd>{chosenCase.situation.title}</dd></div>{/if}
    {#if chosenCase?.learner_behaviour?.title}<div><dt>Learner behaviour</dt><dd>{chosenCase.learner_behaviour.title}</dd></div>{/if}
    {#if chosenCase?.advisor_strategy?.title}<div><dt>Advisor strategy</dt><dd>{chosenCase.advisor_strategy.title}</dd></div>{/if}
    {#if chosenCase?.pack_sha256}<div><dt>Case pack SHA-256</dt><dd><code>{chosenCase.pack_sha256}</code></dd></div>{/if}
    {#if status.source_lock?.source_revision}<div><dt>Persona source</dt><dd>{status.source_lock.source} · <code>{status.source_lock.source_revision}</code></dd></div>{/if}
    {#if status.usage?.calls !== undefined}<div><dt>Model calls recorded</dt><dd>{status.usage.calls}</dd></div>{/if}
    {#if status.run.cleanup_confirmed !== undefined}<div><dt>Cleanup</dt><dd>{status.run.cleanup_confirmed ? 'Confirmed' : 'Unconfirmed'}</dd></div>{/if}
    {#if report?.stop_reason || status.run.stop_reason}<div><dt>Stop reason</dt><dd>{report?.stop_reason ?? status.run.stop_reason}</dd></div>{/if}
  </dl>
  {#if links.length}
    <ul class="source-links">
      {#each links as [label, href] (label)}<li><a {href} target="_blank" rel="noreferrer">{label} ↗</a></li>{/each}
    </ul>
  {/if}
  <h3>Scoring</h3>
  {#each report?.notes ?? [] as note}<p class="small muted">{note}</p>{/each}
  {#if report?.status === 'failed' || report?.error}
    <p class="notice">{report.error || 'Scoring could not complete. The saved conversation and evidence are still available.'}</p>
  {:else if report?.status === 'pending' || report?.status === 'running'}
    <p class="small muted" role="status">Scoring the saved conversation…</p>
  {:else if !checks.length}
    <p class="small muted">No score was recorded for this run.</p>
  {/if}
  {#each scoringGroups as group (group.name)}
    <h4>{group.name}</h4>
    <ul class="checks">
      {#each group.items as check}
        <li>
          <div><strong>{check.label ?? check.criterion ?? 'Check'}</strong><span class="tag" class:muted-tag={!['pass','passed'].includes(check.status)}>{checkLabel(check.status)}</span></div>
          {#if check.turn != null}<p class="small muted">Turn {check.turn}</p>{/if}
          {#if check.reason}<p>{check.reason}</p>{/if}
          {#if check.evidence}<p class="small muted">Evidence: {Array.isArray(check.evidence) ? check.evidence.join(', ') : check.evidence}</p>
          {:else if check.evidence_ids?.length}
            <p class="small muted">Evidence IDs: {check.evidence_ids.join(', ')}</p>
            {#if toolEvidence}<button class="text-button" type="button" onclick={() => openArtifact(toolEvidence!)}>Open captured tool results</button>{/if}
          {/if}
        </li>
      {/each}
    </ul>
  {/each}
  {#if report?.usersim?.status}
    <h4>UserSim outcome</h4>
    <p class="small">{checkLabel(report.usersim.status)}{report.usersim.failure_class ? ` · ${checkLabel(report.usersim.failure_class)}` : ''}</p>
    {#each report.usersim.warnings ?? [] as warning}<p class="small muted">{warning}</p>{/each}
  {/if}
  {#if progress.length}
    <details class="timeline">
      <summary>Execution timeline <span>{progress.length} {progress.length === 1 ? 'event' : 'events'}</span></summary>
      <ol>
        {#each progress as event}
          <li>{event.label}{#if event.turn != null}{' · '}<span class="small muted">Turn {event.turn}</span>{/if}</li>
        {/each}
      </ol>
    </details>
  {/if}
  <h3>Evidence by step</h3>
  <ol class="evidence-index">
    {#each groups as group (group.id)}
      <li>
        <details>
          <summary>{group.title} <span>{group.artifacts.length} {group.artifacts.length === 1 ? 'file' : 'files'}</span></summary>
          {#if group.artifacts.length}
            <ul>
              {#each group.artifacts as artifact (artifact.id)}
                <li><button type="button" class="text-button" onclick={() => openArtifact(artifact)}>{artifact.path}</button></li>
              {/each}
            </ul>
          {:else}<p class="small muted">No file was captured for this step.</p>{/if}
        </details>
      </li>
    {/each}
  </ol>
  {#if preview}
    <section class="preview" aria-label="Evidence preview">
      <div><h3>{preview.path}</h3><button type="button" onclick={closeArtifact}>Close preview</button></div>
      {#if preview.error}<p role="alert">{preview.error}</p>
      {:else if preview.content !== undefined}<pre>{preview.content}</pre>
      {:else}<p role="status">Opening the saved file…</p>{/if}
    </section>
  {/if}
</section>

<style>
  .results{border-top:1px solid var(--line);padding:20px 0;font-size:13px}
  h4{margin:10px 0 8px;font-size:12px;color:var(--muted)}
  .receipt{display:grid;gap:8px;margin:0 0 14px}.receipt>div{display:grid;grid-template-columns:145px minmax(0,1fr);gap:8px}
  dt{color:var(--muted)}dd{margin:0;overflow-wrap:anywhere}
  .source-links,.checks{list-style:none;margin:0 0 18px;padding:0}.source-links{display:flex;gap:8px 14px;flex-wrap:wrap}
  .checks li{border:1px solid var(--line);padding:12px;border-radius:5px;margin-bottom:8px;overflow-wrap:anywhere}
  .checks li>div,.preview>div{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}
  .checks p{margin:7px 0 0}.checks .tag{flex-shrink:0}
  .evidence-index{padding-left:24px}.evidence-index>li{border-bottom:1px solid var(--line);padding:9px 0}
  .timeline{border-top:1px solid var(--line);padding-top:12px;margin:18px 0}
  .timeline ol{padding-left:24px;margin:8px 0 0}.timeline li{padding:4px 0}
  details>summary span{font-weight:400;color:var(--muted);font-size:11px;padding-left:8px}
  details ul{list-style:none;padding:6px 0 0;margin:0}details button{overflow-wrap:anywhere}
  .preview{border:1px solid var(--line);padding:12px;border-radius:5px;margin:12px 0}.preview h3{overflow-wrap:anywhere}
  .preview pre{max-height:440px;overflow:auto;background:#f5f8f9;padding:8px}
  .notice{color:#8d3e2a}
</style>
