import { json, type RequestHandler } from '@sveltejs/kit';
import { readFile } from 'node:fs/promises';

const headers = { 'Cache-Control': 'no-store' };
const actions = new Set(['start', 'status', 'cancel', 'artifact']);
const unavailable = 'The simulation service is unavailable.';
const local = () => process.env.LAB_DEPLOYMENT_MODE === 'local-simulation';

function fromLocalBrowser(request: Request, url: URL, address: () => string) {
  const origin = process.env.LAB_LOCAL_SIMULATION_ORIGIN;
  if (!origin || !/^http:\/\/127\.0\.0\.1:\d+$/.test(origin)) return false;
  if (url.origin !== origin || request.headers.get('host') !== new URL(origin).host) return false;
  try {
    return ['127.0.0.1', '::1', '::ffff:127.0.0.1'].includes(address());
  } catch {
    return false;
  }
}

async function call(action: string, request: Request, body: string) {
  const address = local() ? process.env.LAB_LOCAL_SIMULATION_BACKEND_URL : process.env.LAB_BACKEND_URL;
  if ((!local() && process.env.LAB_DEPLOYMENT_MODE !== 'hosted') || !address) {
    return json(action === 'capabilities' ? {
      enabled: false, reason: 'Start the local simulation services to run a live session.'
    } : { error: unavailable }, { status: action === 'capabilities' ? 200 : 503, headers });
  }
  try {
    const base = new URL(address);
    if (local() && !/^http:\/\/127\.0\.0\.1:\d+$/.test(address)) throw new Error('Invalid local backend address');
    if (!['http:', 'https:'].includes(base.protocol) || base.username || base.password || base.search || base.hash) {
      throw new Error('Invalid backend address');
    }
    const tokenFile = process.env.LAB_BACKEND_TOKEN_FILE;
    if (!tokenFile) throw new Error('Missing backend credential');
    const token = (await readFile(tokenFile, 'utf8')).trim();
    if (!/^[^\s]{32,4096}$/.test(token)) throw new Error('Invalid backend credential');
    // Platform SSO must deliver a signed JWT, never a caller-supplied identity.
    // The backend verifies issuer, audience, signature and expiry for every call.
    const identityHeader = process.env.LAB_LIVE_IDENTITY_HEADER ?? 'authorization';
    const supplied = local() ? '' : request.headers.get(identityHeader) ?? '';
    const bearer = supplied.startsWith('Bearer ') ? supplied : supplied ? 'Bearer ' + supplied : '';
    const response = await fetch(base.href.replace(/\/$/, '') + '/internal/live/' + action, {
      method: 'POST', redirect: 'error', signal: AbortSignal.timeout(20000),
      headers: { 'Content-Type': 'application/json', Authorization: bearer, 'X-Lab-Service-Token': token },
      body
    });
    const result = await response.json();
    if (action === 'capabilities' && !response.ok) {
      return json({ enabled: false, reason: result.error ?? unavailable }, { headers });
    }
    return json(result, { status: response.status, headers });
  } catch {
    return json(action === 'capabilities' ? { enabled: false, reason: unavailable } : { error: unavailable },
      { status: action === 'capabilities' ? 200 : 503, headers });
  }
}

export const GET: RequestHandler = ({ params, request, url, getClientAddress }) => {
  if (params.action !== 'capabilities') return json({ error: 'Unknown read operation.' }, { status: 404, headers });
  if (local() && !fromLocalBrowser(request, url, getClientAddress)) {
    return json({ enabled: false, reason: 'Use the configured local simulation URL.' }, { status: 403, headers });
  }
  return call(params.action, request, '{}');
};

export const POST: RequestHandler = async ({ params, request, url, getClientAddress }) => {
  const action = params.action;
  if (!action || !actions.has(action)) return json({ error: 'Unknown simulation action.' }, { status: 404, headers });
  if ((local() && !fromLocalBrowser(request, url, getClientAddress)) || request.headers.get('origin') !== url.origin) {
    return json({ error: 'Use the application origin.' }, { status: 403, headers });
  }
  if (request.headers.get('content-type')?.split(';')[0] !== 'application/json') {
    return json({ error: 'Expected a JSON request.' }, { status: 415, headers });
  }
  try {
    const body = await request.text();
    if (body.length > 8000) return json({ error: 'Request is too large.' }, { status: 413, headers });
    return call(action, request, body);
  } catch {
    return json({ error: 'Invalid simulation request.' }, { status: 400, headers });
  }
};
