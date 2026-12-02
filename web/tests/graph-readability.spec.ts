import {createHash} from 'node:crypto';
import {mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {expect, test, type Page} from '@playwright/test';
import {edgesFor, simpleBlocks} from '../src/lib/lessonArchitecture';
import {integrationNodes} from '../src/lib/integrationLayout';

const output = resolve('..', '.private', 'review', '2026-12-02-graph-readability');
const expected: Record<string, string> = {
  photography: '94e49df8-7dfa-445b-9614-d79e31f2c024',
  boardgames: 'aa445222-7127-41f0-a451-685874bf343c',
  dreamjob: '8ce3ace2-0bb4-46f7-898c-795bc7da4794',
};
const audiences = ['Simplified', 'Detailed'] as const;

async function open(page: Page, scenario = 'photography') {
  const requests: {method: string; path: string}[] = [], errors: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.route('**/api/**', async route => {
    const request = route.request(), url = new URL(request.url());
    requests.push({method: request.method(), path: url.pathname});
    expect(request.method()).toBe('GET');
    expect(['/api/journey/lesson', '/api/journey/demo-persona', '/api/journey/metadata', '/api/journey/execution']).toContain(url.pathname);
    await route.continue();
  });
  await page.goto('/');
  if (scenario !== 'photography') await page.getByLabel('Scenario', {exact: true}).selectOption(scenario);
  await expect(page.getByTestId('record-state')).toContainText(expected[scenario].slice(0, 8));
  // Geometry review needs the fixed public recording, not an installed copy of
  // the private original corpus. Native identity checks live in native-review.
  await expect(page.getByTestId('selected-persona').or(page.getByTestId('scenario-facts').locator('.unavailable'))).toBeVisible();
  return {requests, errors};
}

async function stage(page: Page, step: number) {
  const current = Number((await page.getByTestId('step-counter').innerText()).match(/Step (\d+)/)?.[1]);
  for (let index = 0; index < Math.abs(step - current); index++) {
    await page.getByRole('button', {name: current < step ? 'Next →' : '← Back', exact: true}).click();
  }
  const follow = page.getByRole('button', {name: 'Follow this step on the map →', exact: true});
  if (await follow.count()) await follow.click();
  await expect(page.getByTestId('step-counter')).toHaveText(`Step ${step} of 9`);
}

const paths = (page: Page) => page.locator('.integration-edge > path.svelte-flow__edge-path').evaluateAll(elements =>
  Object.fromEntries(elements.map(element => [element.getAttribute('id')!, element.getAttribute('d')!])));

async function geometry(page: Page) {
  return page.evaluate(() => {
    type P = {x: number; y: number};
    type R = {x: number; y: number; right: number; bottom: number; id: string};
    const errors: string[] = [];
    const rect = (element: Element, id: string): R => {
      const b = element.getBoundingClientRect();
      return {x: b.x, y: b.y, right: b.right, bottom: b.bottom, id};
    };
    const overlaps = (a: R, b: R) => Math.min(a.right, b.right) - Math.max(a.x, b.x) > .6 &&
      Math.min(a.bottom, b.bottom) - Math.max(a.y, b.y) > .6;
    const hits = (a: P, b: P, r: R) => Math.abs(a.x - b.x) < .01 ?
      a.x > r.x + .6 && a.x < r.right - .6 && Math.max(a.y, b.y) > r.y + .6 && Math.min(a.y, b.y) < r.bottom - .6 :
      Math.abs(a.y - b.y) < .01 && a.y > r.y + .6 && a.y < r.bottom - .6 && Math.max(a.x, b.x) > r.x + .6 && Math.min(a.x, b.x) < r.right - .6;
    const obstacles = [...document.querySelectorAll('.component-node, .zone-drag-handle')]
      .map(element => rect(element, element.getAttribute('data-component') || element.parentElement?.getAttribute('data-zone') || 'group'));
    const labels = [...document.querySelectorAll('[data-edge-label]')].map(element => ({
      element, box: rect(element, element.getAttribute('data-edge-label')!),
    }));
    const edges = [...document.querySelectorAll<SVGPathElement>('.integration-edge > path.svelte-flow__edge-path')].map(element => {
      const matrix = element.getScreenCTM()!;
      const numbers = (element.getAttribute('d') || '').match(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/g)?.map(Number) || [];
      const points: P[] = [];
      for (let index = 0; index < numbers.length; index += 2) {
        const p = new DOMPoint(numbers[index], numbers[index + 1]).matrixTransform(matrix);
        points.push({x: p.x, y: p.y});
      }
      return {id: element.id, points, scale: Math.hypot(matrix.a, matrix.b)};
    });
    for (const edge of edges) for (let index = 1; index < edge.points.length; index++) {
      const a = edge.points[index - 1], b = edge.points[index];
      if (Math.abs(a.x - b.x) > .01 && Math.abs(a.y - b.y) > .01) errors.push(`${edge.id}: non-orthogonal segment`);
      for (const obstacle of obstacles) if (hits(a, b, obstacle)) errors.push(`${edge.id}: crosses ${obstacle.id}`);
      // A quiet backing may interrupt the label's own connection. No other
      // connection may pass through its text or look attached to that label.
      for (const {box} of labels) if (box.id !== edge.id && hits(a, b, box)) errors.push(`${edge.id}: crosses label ${box.id}`);
    }
    for (const [index, label] of labels.entries()) {
      const style = getComputedStyle(label.element), box = label.box;
      if (['Top', 'Right', 'Bottom', 'Left'].some(side => parseFloat(style.getPropertyValue(`border-${side.toLowerCase()}-width`)) > 0)) errors.push(`${box.id}: label border`);
      if (style.boxShadow !== 'none') errors.push(`${box.id}: label shadow`);
      for (const obstacle of obstacles) if (overlaps(box, obstacle)) errors.push(`${box.id}: label covers ${obstacle.id}`);
      for (const other of labels.slice(index + 1)) if (overlaps(box, other.box)) errors.push(`${box.id}: overlaps label ${other.box.id}`);
      const edge = edges.find(edge => edge.id === box.id);
      if (!edge) { errors.push(`${box.id}: missing own path`); continue; }
      const distance = Math.min(...edge.points.slice(1).map((b, i) => {
        const a = edge.points[i];
        const dx = Math.max(box.x - Math.max(a.x, b.x), Math.min(a.x, b.x) - box.right, 0);
        const dy = Math.max(box.y - Math.max(a.y, b.y), Math.min(a.y, b.y) - box.bottom, 0);
        return Math.hypot(dx, dy) / edge.scale;
      }));
      if (distance > 12.01) errors.push(`${box.id}: label ${distance.toFixed(1)} diagram units from own path`);
    }
    const zoom = edges[0]?.scale || 1;
    const title = document.querySelector('.component-node .heading strong');
    const detours = edges.map(edge => {
      const first = edge.points[0], last = edge.points.at(-1)!;
      const direct = Math.abs(last.x - first.x) + Math.abs(last.y - first.y);
      const routed = edge.points.slice(1).reduce((sum, point, index) => sum + Math.abs(point.x - edge.points[index].x) + Math.abs(point.y - edge.points[index].y), 0);
      return {id: edge.id, bends: Math.max(0, edge.points.length - 2), detour: direct ? routed / direct : 1};
    });
    return {errors, edges: edges.length, labels: labels.length, zoom,
      rendered_title_px: title ? parseFloat(getComputedStyle(title).fontSize) * zoom : null, detours};
  });
}

async function animation(page: Page) {
  return page.locator('.integration-edge').evaluateAll(elements => elements.map(element => ({
    id: element.getAttribute('data-id'), active: element.classList.contains('is-active'),
    moving: [...element.querySelectorAll('*')].filter(child => {
      const css = getComputedStyle(child);
      return css.animationName !== 'none' && css.animationDuration.split(',').some(value => parseFloat(value) > 0) && css.animationPlayState !== 'paused';
    }).length,
  })));
}

async function capture(page: Page, file: string) {
  mkdirSync(output, {recursive: true});
  const path = resolve(output, file);
  await page.screenshot({path, animations: 'disabled'});
  return {file, sha256: createHash('sha256').update(readFileSync(path)).digest('hex')};
}

test.use({viewport: {width: 1800, height: 1100}, reducedMotion: 'no-preference'});
for (const scenario of Object.keys(expected)) test(`${scenario}: all nine highlighted steps and both overviews have readable connections`, async ({page}) => {
  test.setTimeout(180000);
  const {requests, errors} = await open(page, scenario), observations: Record<string, unknown>[] = [];
  for (const audience of audiences) {
    const detailed = audience === 'Detailed';
    await page.getByRole('button', {name: audience, exact: true}).click();
    await page.getByRole('button', {name: 'Reset layout', exact: true}).click();
    await page.getByRole('button', {name: 'Dismiss notification', exact: true}).click();
    const grouped = new Set(edgesFor(scenario).flatMap(edge => {
      const membership = new Map(simpleBlocks(scenario).flatMap(block => block.members.map(member => [member, block.id])));
      const source = detailed ? edge.source : membership.get(edge.source) || edge.source;
      const target = detailed ? edge.target : membership.get(edge.target) || edge.target;
      return source === target ? [] : [`${source}-${target}-${edge.kind}`];
    }));
    await expect(page.locator('.integration-edge')).toHaveCount(grouped.size);
    await expect(page.locator('[data-edge-label]')).toHaveCount(grouped.size);
    await expect(page.locator('.integration-edge.is-active')).toHaveCount(0);
    const overview = await geometry(page);
    expect(overview.errors).toEqual([]);
    expect((await animation(page)).every(edge => edge.moving === 0)).toBe(true);
    observations.push({audience, state: 'overview', ...overview, screenshot: await capture(page, `${scenario}-${audience}-00-overview.png`)});
    for (let step = 1; step <= 9; step++) {
      await stage(page, step);
      // Choosing a persona highlights its card without inventing a transfer to
      // the authored situation, which is only prepared in the next step.
      await expect(page.locator('.component-node[data-active="true"]').first()).toBeAttached();
      const measured = await geometry(page);
      expect(measured.errors, `${scenario}/${audience}/Step ${step}`).toEqual([]);
      const flow = await animation(page);
      expect(flow.filter(edge => edge.active).every(edge => edge.moving > 0)).toBe(true);
      expect(flow.filter(edge => !edge.active).every(edge => edge.moving === 0)).toBe(true);
      observations.push({audience, state: `step-${step}`, ...measured, screenshot: await capture(page, `${scenario}-${audience}-${String(step).padStart(2, '0')}.png`)});
    }
  }
  expect(errors).toEqual([]);
  expect(observations).toHaveLength(20);
  writeFileSync(resolve(output, `${scenario}-manifest.json`), JSON.stringify({scenario, run_id: expected[scenario], requests, observations}, null, 2) + '\n');
});

test('preparation is visibly distinct, labels preserve geometry, active flow respects reduced motion', async ({page}) => {
  await open(page, 'dreamjob');
  await page.getByRole('button', {name: 'Detailed', exact: true}).click();
  // Check the neutral overview as well as the selected flow: the dash pattern
  // must identify meaning even when every connection uses a subdued colour.
  for (const kind of ['prep', 'request', 'telemetry', 'control']) {
    const dash = await page.locator(`.integration-edge.kind-${kind} > path.svelte-flow__edge-path`).first().evaluate(el => getComputedStyle(el).strokeDasharray);
    const legend = await page.locator(`[data-flow-kind="${kind}"] line`).evaluate(el => getComputedStyle(el).strokeDasharray);
    expect(dash).toBe(legend);
  }
  const prep = await page.locator('.integration-edge.kind-prep > path.svelte-flow__edge-path').first().evaluate(el => getComputedStyle(el).strokeDasharray);
  const request = await page.locator('.integration-edge.kind-request > path.svelte-flow__edge-path').first().evaluate(el => getComputedStyle(el).strokeDasharray);
  expect(prep).not.toBe('none');
  expect(request).toBe('none');
  expect(prep).not.toBe(request);
  await stage(page, 3);
  const before = await paths(page);
  await page.getByLabel('Arrow labels', {exact: true}).uncheck();
  await expect(page.locator('[data-edge-label]')).toHaveCount(0);
  expect(await paths(page)).toEqual(before);
  await page.getByLabel('Arrow labels', {exact: true}).check();
  expect(await paths(page)).toEqual(before);
  expect((await geometry(page)).errors).toEqual([]);
  expect((await animation(page)).some(edge => edge.active && edge.moving > 0)).toBe(true);
  const marker = page.locator('.integration-edge.is-active .flow-marker').first();
  const firstOffset = await marker.evaluate(element => getComputedStyle(element).strokeDashoffset);
  await expect.poll(() => marker.evaluate(element => getComputedStyle(element).strokeDashoffset)).not.toBe(firstOffset);
  await page.emulateMedia({reducedMotion: 'reduce'});
  expect((await animation(page)).every(edge => edge.moving === 0)).toBe(true);
  await expect(marker).toHaveCSS('opacity', '0');
  await capture(page, 'dreamjob-Detailed-reduced-motion.png');
});

for (const audience of audiences) test(`${audience}: saved movement reroutes cleanly and managed caller stays outside at wide and narrow widths`, async ({page}) => {
  test.setTimeout(120000);
  const {errors} = await open(page, 'dreamjob');
  await page.getByRole('button', {name: audience, exact: true}).click();
  await page.getByRole('button', {name: 'Reset layout', exact: true}).click();
  await page.getByRole('button', {name: 'Dismiss notification', exact: true}).click();
  const nodeId = audience === 'Detailed' ? 'zone-inputs' : 'person';
  const node = page.locator(`.svelte-flow__node[data-id="${nodeId}"]`);
  const header = node.locator(audience === 'Detailed' ? '.zone-drag-handle' : '.node-drag-handle');
  const before = await paths(page), box = (await header.boundingBox())!;
  await page.mouse.move(box.x + 20, box.y + box.height / 2);
  await page.mouse.down();
  await page.mouse.move(box.x - 35, box.y + box.height / 2 + 20, {steps: 12});
  await page.mouse.up();
  await expect.poll(() => paths(page)).not.toEqual(before);
  expect((await geometry(page)).errors).toEqual([]);
  const transform = await node.getAttribute('style');
  await page.getByRole('button', {name: 'Save layout', exact: true}).click();
  await page.reload();
  await expect(node).toHaveAttribute('style', transform!);
  expect((await geometry(page)).errors).toEqual([]);
  await stage(page, 9);
  await page.getByLabel('Deployment condition', {exact: true}).selectOption('managed');
  await expect(page.getByTestId('integration-graph')).toHaveAttribute('data-boundary', 'managed');
  const caller = (await page.locator('[data-zone="zone-caller"]').boundingBox())!;
  const sandbox = (await page.locator('[data-zone="zone-sandbox"]').boundingBox())!;
  const guard = (await page.locator('[data-component="guardrails"]').boundingBox())!;
  expect(caller.y + caller.height).toBeLessThanOrEqual(sandbox.y + .5);
  expect(guard.y).toBeGreaterThan(caller.y);
  expect(guard.y + guard.height).toBeLessThanOrEqual(caller.y + caller.height + .5);
  for (const width of [1800, 1000, 390]) {
    await page.setViewportSize({width, height: 1100});
    await page.locator('.svelte-flow__controls-fitview').click();
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)).toBe(true);
    expect((await geometry(page)).errors, `${audience}/${width}`).toEqual([]);
    await capture(page, `dreamjob-${audience}-managed-${width}.png`);
  }
  expect(errors).toEqual([]);
});

test('untouched saved v0.3 defaults migrate to the spaced layout in both views', async ({page}) => {
  const old: Record<string, [string, number, number][]> = {
    simple: [['zone-sandbox',620,-32],['person',0,0],['situation-block',0,248],['learner',310,106],
      ['advisor',32,214],['courses',32,460],['guardrails',32,64],['models',1036,174],
      ['evidence',310,490],['openshell',620,742],['platform',1036,490]],
    detailed: [['zone-inputs',0,0],['zone-sandbox',372,0],['zone-models',1044,0],['zone-evidence',1416,0],
      ['personas',24,68],['situation',24,332],['designer',24,552],['usersim',24,850],['guardrails',32,68],
      ['fabric',32,258],['harness',32,608],['mcp',322,608],['catalogue',32,898],['gateway',24,68],
      ['litellm',24,348],['routing',24,582],['relay',24,68],['records',24,366],['checks',24,580],
      ['helix',24,794],['openshell',1044,900],['platform',1416,1012]],
  };
  await page.addInitScript(old => {
    for (const [view, values] of Object.entries(old)) localStorage.setItem(`persona-lab-guide-wireframe:integration-map:v2:${view}`,
      JSON.stringify({version:2,positions:values.map(([id,x,y])=>({id,x,y})),viewport:{x:10,y:10,zoom:1}}));
  }, old);
  await open(page);
  for (const audience of audiences) {
    await page.getByRole('button', {name: audience, exact: true}).click();
    await expect(page.locator('.integration-edge').first()).toBeAttached();
    await page.getByRole('button', {name: 'Save layout', exact: true}).click();
    const key = `persona-lab-guide-wireframe:integration-map:v2:${audience === 'Detailed' ? 'detailed' : 'simple'}`;
    const saved = await page.evaluate(key => JSON.parse(localStorage.getItem(key)!), key);
    expect(saved.positions).toEqual(integrationNodes(audience === 'Detailed', false).map(node => ({id:node.id,...node.position})));
    expect(saved.viewport.zoom).toBeLessThan(1);
    expect((await geometry(page)).errors).toEqual([]);
  }
});
