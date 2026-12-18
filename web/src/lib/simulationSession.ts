import { apiPath } from './urls';
import { componentUsed, liveMockMapId, operationById } from './lessonArchitecture';

export type SimulationMode = 'free-flow' | 'random-case' | 'related-case';
export type Capability = { enabled: boolean; reason?: string };
export type CaseSummary = {
  id: string; title: string; probe: string; goal?: string; revision?: string;
  index_url?: string; generator_url?: string; case_url?: string; execution?: string;
  pack_sha256?: string;
  situation?: { title?: string }; learner_behaviour?: { title?: string }; advisor_strategy?: { title?: string };
};
export type RunTicket = { run_id: string; session_key: string; case?: CaseSummary };
export type ChatMessage = { role: 'user' | 'assistant'; content: string; turn?: number };
export type StageEvent = { stage?: string; operation?: string; label?: string; turn?: number };
export type EvidenceArtifact = { id: string; path: string; stage?: string; bytes?: number };
export type Check = {
  label?: string; criterion?: string; status: string; reason?: string; turn?: number;
  source?: string; evidence_ids?: string[]; evidence?: string | string[];
};
export type SessionReport = {
  status: string; checks?: Check[]; error?: string; stop_reason?: string; summary?: string;
  notes?: string[]; usersim?: { status?: string; warnings?: string[]; failure_class?: string };
};
export type SessionStatus = {
  run: { status: string; stage?: string; cleanup_confirmed?: boolean; error?: string; stop_reason?: string; execution_kind?: string };
  case?: CaseSummary;
  conversation?: ChatMessage[];
  events?: StageEvent[];
  report?: SessionReport | null;
  artifacts?: EvidenceArtifact[];
  usage?: { calls?: number; records?: unknown[] };
  source_lock?: { source?: string; source_revision?: string };
};

export class SessionRequestError extends Error {
  constructor(message: string, readonly status: number) { super(message); }
}

export async function simulationRequest<T>(action: string, signal: AbortSignal, body?: object): Promise<T> {
  const response = await fetch(apiPath(`/api/live/${action}`), {
    signal, cache: 'no-store', redirect: 'error',
    ...(body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : {})
  });
  const value = await response.json().catch(() => null);
  if (!response.ok) {
    const fallback = response.status === 401
      ? 'Sign in to sa-gps to use live simulation.'
      : 'The live simulation service could not complete this request.';
    throw new SessionRequestError(typeof value?.error === 'string' ? value.error : fallback, response.status);
  }
  if (!value) throw new SessionRequestError('The live simulation service returned an invalid response.', response.status);
  return value as T;
}

export const terminalStatuses = new Set(['completed', 'failed', 'cancelled', 'interrupted', 'recovery_required']);
export const stageOperations: Record<string, string[]> = {
  persona: ['persona.lock'],
  situation: ['situation.bind', 'usersim.prepare'],
  build: ['fabric.config', 'fabric.plan', 'openshell.create'],
  run: ['usersim.loop'],
  investigate: ['records.read'],
  evaluate: ['checks.evaluate'],
  routing: ['models.request'],
  safeguards: ['guardrails.check'],
  deploy: ['openshell.execute']
};

export function mockSimulation(status: SessionStatus | null, chosenCase?: CaseSummary): boolean {
  return /mock/.test(status?.run.execution_kind ?? '') || chosenCase?.probe === 'safety_agentic';
}

export function activeSimulationOperations(status: SessionStatus | null, mock: boolean): string[] {
  if (!status || status.run.status === 'queued' || terminalStatuses.has(status.run.status)) return [];
  const event = status.events?.at(-1);
  const stage = status.run.stage;
  const operation = event?.stage === stage ? event?.operation : undefined;
  const active = operation && Object.hasOwn(operationById, operation) ? [operation] : stageOperations[stage ?? ''] ?? [];
  return mock ? active.filter(id => componentUsed(operationById[id]?.component, liveMockMapId)) : active;
}

/** Backend previews are opened by opaque ID. Only the filename determines
 * where an unclassified artifact is indexed in the nine-step teaching view. */
export function artifactStage(artifact: EvidenceArtifact): string {
  if (artifact.stage && artifact.stage in stageOperations) return artifact.stage;
  const file = artifact.path.split('/').pop() ?? '';
  if (/^(source-lock|persona)/.test(file)) return 'persona';
  if (/^(situation|case|live-probe|usersim-(setup|model-config)|experiment)/.test(file)) return 'situation';
  if (/^(fabric-(config|plan|doctor|lifecycle)|runtime-receipt|framework-config)/.test(file)) return 'build';
  if (/^(public-conversation|usersim-(result|activations)|application-turns)/.test(file)) return 'run';
  if (/^(live-report|usersim-outcome|report|evaluation|score|helix|judge)/.test(file)) return 'evaluate';
  if (/^(usage|gateway|routing|proxy)/.test(file)) return 'routing';
  if (/^(guardrails|public-constraints)/.test(file)) return 'safeguards';
  if (/^(sandbox|cleanup|boundary|effective-policy|requested-policy)/.test(file)) return 'deploy';
  return 'investigate';
}
