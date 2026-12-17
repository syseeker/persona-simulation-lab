import { spawn, type ChildProcessWithoutNullStreams } from 'node:child_process';
import { createInterface } from 'node:readline';
import { existsSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { randomUUID } from 'node:crypto';

export type Operation = 'status' | 'catalogue' | 'chat' | 'runs' | 'start_run' | 'get_run' | 'get_trace' | 'cancel_run' | 'evaluate_run'
  | 'stories' | 'sources' | 'source' | 'get_evidence' | 'get_artifact' | 'dataset_catalogue' | 'browse_personas'
  | 'persona_facets' | 'sample_personas' | 'lock_personas' | 'start_workbench' | 'get_workbench' | 'cancel_workbench' | 'list_workbench'
  | 'runtime_profiles' | 'platform_action' | 'journey';
type Pending = { resolve: (value: unknown) => void; reject: (error: Error) => void; timer: ReturnType<typeof setTimeout> };

export class WorkerClient {
  private child?: ChildProcessWithoutNullStreams;
  private pending = new Map<string, Pending>();
  private stopped = false;
  private root: string;
  private datasetsOnly: boolean;
  private guideOnly: boolean;

  constructor(root?: string, options: { datasetsOnly?: boolean; guideOnly?: boolean } = {}) {
    const cwd = process.cwd();
    this.root = root ?? process.env.LAB_ROOT ?? (existsSync(resolve(cwd, 'pyproject.toml')) ? cwd : resolve(cwd, '..'));
    this.datasetsOnly = options.datasetsOnly ?? false;
    this.guideOnly = options.guideOnly ?? false;
  }

  private start() {
    if (this.child && !this.child.killed) return;
    this.stopped = false;
    const python = process.env.LAB_PYTHON ?? resolve(this.root, '.venv/bin/python');
    if (!existsSync(python)) throw new Error('The Python environment is missing. Run the project setup first.');
    const child = spawn(python, ['-m', 'learning_lab.worker', ...(this.datasetsOnly ? ['--datasets-only'] : []), ...(this.guideOnly ? ['--guide-only'] : [])], {
      cwd: this.root, env: { ...process.env, PYTHONUNBUFFERED: '1' }, stdio: ['pipe', 'pipe', 'pipe']
    });
    this.child = child;
    // Library logs stay on the server; browser responses never contain process environment values.
    child.stderr.on('data', () => {});
    const lines = createInterface({ input: child.stdout });
    lines.on('line', (line) => {
      try {
        const response = JSON.parse(line);
        if (response.version !== 1 || typeof response.id !== 'string') throw new Error('Invalid worker response');
        const pending = this.pending.get(response.id);
        if (!pending) return;
        clearTimeout(pending.timer);
        this.pending.delete(response.id);
        if (response.error) pending.reject(new Error(response.error.message));
        else pending.resolve(response.result);
      } catch {
        this.fail(new Error('The worker returned an invalid protocol message. Restart the app.'));
        child.kill('SIGTERM');
      }
    });
    child.on('error', () => this.fail(new Error('The Python worker could not start.')));
    child.on('exit', () => {
      if (this.child !== child) return;
      this.child = undefined;
      this.fail(new Error('The worker stopped. Active runs are interrupted; partial results remain saved.'));
    });
  }

  private fail(error: Error) {
    for (const item of this.pending.values()) { clearTimeout(item.timer); item.reject(error); }
    this.pending.clear();
  }

  request<T = unknown>(method: Operation, params: Record<string, unknown> = {}): Promise<T> {
    if (this.guideOnly && method !== 'journey') return Promise.reject(new Error('This worker only serves the integration guide.'));
    if (this.datasetsOnly && !['dataset_catalogue', 'persona_facets', 'browse_personas'].includes(method)) {
      return Promise.reject(new Error('This worker only reads installed datasets.'));
    }
    if (process.env.LAB_BACKEND_URL) return this.remote<T>(method, params);
    if (process.env.LAB_DEPLOYMENT_MODE === 'hosted') {
      return Promise.reject(new Error('Hosted mode requires LAB_BACKEND_URL; local worker fallback is disabled.'));
    }
    this.start();
    const id = randomUUID();
    return new Promise((resolveResult, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error('The operation timed out. Check saved run progress before retrying.'));
      }, ['chat', 'evaluate_run', 'platform_action'].includes(method) ? 200000 : 30000);
      this.pending.set(id, { resolve: (value) => resolveResult(value as T), reject, timer });
      this.child!.stdin.write(JSON.stringify({ version: 1, id, method, params }) + '\n');
    });
  }

  private async remote<T>(method: Operation, params: Record<string, unknown>): Promise<T> {
    const base = new URL(process.env.LAB_BACKEND_URL!);
    if (!['http:', 'https:'].includes(base.protocol) || base.username || base.password || base.search || base.hash) {
      throw new Error('Configure a backend HTTP URL without credentials or query parameters.');
    }
    const file = process.env.LAB_BACKEND_TOKEN_FILE;
    if (!file) throw new Error('Mount LAB_BACKEND_TOKEN_FILE for the backend service connection.');
    const token = (await readFile(file, 'utf8')).trim();
    if (token.length < 32 || token.length > 4096 || /\s/.test(token)) throw new Error('Invalid backend service credential file.');
    const response = await fetch(new URL(base.href.replace(/\/$/, '') + '/internal/rpc'), {
      method: 'POST', redirect: 'error', signal: AbortSignal.timeout(30000),
      headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token },
      body: JSON.stringify({ version: 1, id: randomUUID(), method, params,
        scope: this.guideOnly ? 'guide' : this.datasetsOnly ? 'datasets' : 'legacy' })
    });
    if (!response.ok) throw new Error('The backend request was unavailable or denied.');
    const value = await response.json();
    if (value.version !== 1) throw new Error('Invalid backend protocol response.');
    if (value.error) throw new Error(value.error.message ?? 'The backend operation failed.');
    return value.result as T;
  }

  close() {
    if (this.stopped) return;
    this.stopped = true;
    this.child?.stdin.end();
    const child = this.child;
    if (child) { const timer = setTimeout(() => child.kill('SIGTERM'), 20000); timer.unref(); }
    this.fail(new Error('The app is shutting down.'));
  }
}

const globalWorker = globalThis as typeof globalThis & { learningLabWorker?: WorkerClient };
export const worker = globalWorker.learningLabWorker ??= new WorkerClient();
process.once('SIGTERM', () => worker.close());
process.once('SIGINT', () => worker.close());
