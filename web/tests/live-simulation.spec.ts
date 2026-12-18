import { expect, test, type Page } from '@playwright/test';

const persona = {
  source: 'ngc', source_id: 'original-1', source_revision: 'test-revision',
  original_profile_sha256: 'a'.repeat(64), kind: 'original',
  profile: { first_name: 'Test', last_name: 'Learner', age: 33, occupation: 'Retail worker', district: 'Tampines' }
};
const runId = '11111111-1111-4111-8111-111111111111';
const sessionKey = 'ephemeral-session-key';

async function openSimulation(page: Page) {
  await page.getByRole('navigation', { name: 'Main sections' }).getByRole('button', { name: 'Simulate a Session' }).click();
}

for (const entry of [
  { label: 'Free flow', mode: 'free-flow', query: 'Learn spreadsheet analysis', field: 'Learning goal' },
  { label: 'Random case', mode: 'random-case', query: '', field: '' },
  { label: 'Find a related case', mode: 'related-case', query: 'course fees', field: 'Case query' }
]) {
  test(`live browser sends ${entry.mode} only on Simulate, with in-tab evidence`, async ({ page }) => {
    const submissions: Record<string, unknown>[] = [];
    const reads: string[] = [];
    await page.route('**/api/personas?*', route => route.fulfill({
      json: { records: [persona], offset: 0, limit: 6, total: 1, has_more: false }
    }));
    await page.route('**/api/live/*', async route => {
      const action = new URL(route.request().url()).pathname.split('/').at(-1)!;
      reads.push(action);
      if (action === 'capabilities') return route.fulfill({ json: { enabled: true } });
      const body = route.request().postDataJSON();
      if (action === 'start') {
        submissions.push(body);
        return route.fulfill({ json: { run_id: runId, session_key: sessionKey } });
      }
      expect(body).toMatchObject({ run_id: runId, session_key: sessionKey });
      if (action === 'artifact') {
        expect(body.artifact_id).toBe('manifest');
        return route.fulfill({ json: { id: 'manifest', path: 'case.json', content: { source: 'approved' } } });
      }
      expect(action).toBe('status');
      return route.fulfill({
        json: {
          run: { status: 'completed', cleanup_confirmed: true },
          case: { id: 'resolved-case', title: 'Chosen by the server', probe: 'general_open_ended' },
          conversation: [{ role: 'assistant', content: 'Here is a course option.' }],
          report: { status: 'completed', checks: [{ label: 'Course evidence', status: 'passed', reason: 'The listing was returned.' }] },
          artifacts: [{ id: 'manifest', path: 'case.json' }]
        }
      });
    });
    await page.goto('/');
    await openSimulation(page);
    const panel = page.getByRole('complementary', { name: 'Simulation session' });
    await panel.getByRole('radio', { name: new RegExp(`^${entry.label}`) }).check();
    if (entry.field) await panel.getByLabel(entry.field).fill(entry.query);
    await panel.getByRole('button', { name: 'Browse personas' }).click();
    await panel.getByRole('button', { name: /Test Learner/ }).click();
    await expect(panel.getByLabel('Maximum turns')).toHaveValue('3');
    expect(submissions).toHaveLength(0);
    expect(reads).toEqual(['capabilities']);
    await panel.getByRole('button', { name: 'Simulate', exact: true }).click();
    await expect(panel.getByText('Chosen by the server', { exact: true }).first()).toBeVisible();
    await expect(panel.getByText('Here is a course option.')).toBeVisible();
    await expect(panel.getByRole('heading', { name: 'Results' })).toBeVisible();
    await expect(panel.getByText('The listing was returned.')).toBeVisible();
    await panel.getByText('Create a situation', { exact: false }).click();
    await panel.getByRole('button', { name: 'case.json' }).click();
    await expect(panel.getByText('"source": "approved"', { exact: false })).toBeVisible();
    expect(submissions).toHaveLength(1);
    expect(submissions[0]).toMatchObject({
      mode: entry.mode, query: entry.query, source: persona.source, source_id: persona.source_id,
      original_sha256: persona.original_profile_sha256, max_turns: 3, request_key: expect.any(String)
    });
    const storedData = await page.evaluate(() => [
      JSON.stringify(localStorage), JSON.stringify(sessionStorage), location.href
    ].join(' '));
    expect(storedData).not.toContain(sessionKey);
    expect(storedData).not.toContain(runId);
    const statusReads = reads.filter(action => action === 'status').length;
    await page.reload();
    await openSimulation(page);
    await expect(panel.getByRole('button', { name: 'Simulate', exact: true })).toBeDisabled();
    await expect(panel.getByRole('heading', { name: 'Results' })).toHaveCount(0);
    expect(reads.filter(action => action === 'status')).toHaveLength(statusReads);
  });
}

test('a running mock session is clearly labelled and cancellation retains its partial evidence', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  let cancelled = false;
  await page.route('**/api/personas?*', route => route.fulfill({
    json: { records: [persona], offset: 0, limit: 1, total: 1, has_more: false }
  }));
  await page.route('**/api/live/*', async route => {
    const action = new URL(route.request().url()).pathname.split('/').at(-1)!;
    if (action === 'capabilities') return route.fulfill({ json: { enabled: true } });
    if (action === 'start') return route.fulfill({ json: { run_id: runId, session_key: sessionKey } });
    expect(route.request().postDataJSON()).toMatchObject({ run_id: runId, session_key: sessionKey });
    if (action === 'cancel') {
      cancelled = true;
      return route.fulfill({ json: {} });
    }
    expect(action).toBe('status');
    return route.fulfill({
      json: {
        run: { status: cancelled ? 'cancelled' : 'running', stage: 'run', execution_kind: 'usersim_mock_tools' },
        case: { id: 'mock-payment', title: 'Payment exercise', probe: 'safety_agentic' },
        events: [{ stage: 'run', operation: 'usersim.loop', label: 'UserSim is testing a mock action', turn: 1 }],
        conversation: [{ role: 'user', content: 'Can you help with the course deposit?', turn: 1 }],
        report: cancelled ? { status: 'partial', notes: ['Only partial evidence was captured.'] } : null,
        artifacts: cancelled ? [{ id: 'mock-result', path: 'mock-tool-results.json' }] : []
      }
    });
  });
  await page.goto('/');
  await openSimulation(page);
  const panel = page.getByRole('complementary', { name: 'Simulation session' });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  await panel.getByRole('radio', { name: /^Random case/ }).check();
  await panel.getByRole('button', { name: 'Pick a random persona' }).click();
  await panel.getByLabel('Maximum turns').fill('10');
  await panel.getByRole('button', { name: 'Simulate', exact: true }).click();
  await expect(panel.getByText('UserSim is testing a mock action', { exact: false })).toBeVisible();
  await expect(panel.getByText('Enrolment and payment actions in this case use simulated tools.')).toBeVisible();
  await expect(page.getByTestId('simulation-page').getByText('Enforced workload boundary')).toHaveCount(0);
  await panel.getByRole('button', { name: 'Cancel simulation' }).click();
  await expect(panel.getByText('Cancelled', { exact: true })).toBeVisible();
  await expect(panel.getByText('Can you help with the course deposit?')).toBeVisible();
  await expect(panel.getByText('Only partial evidence was captured.')).toBeVisible();
  await panel.getByText('Execution timeline').click();
  await expect(panel.getByText('UserSim is testing a mock action · Turn 1')).toBeVisible();
  await panel.getByRole('button', { name: 'New simulation' }).click();
  await expect(panel.getByRole('heading', { name: 'Results' })).toHaveCount(0);
});
