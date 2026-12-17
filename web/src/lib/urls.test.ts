import { expect, test, vi } from 'vitest';
vi.mock('$app/paths', () => ({ resolve: () => '/team/persona-lab/' }));
import { apiPath } from './urls';

test('keeps inspection URLs under the configured native prefix', () => {
  expect(apiPath('/api/journey/metadata?scenario_id=dreamjob')).toBe('/team/persona-lab/api/journey/metadata?scenario_id=dreamjob');
  expect(() => apiPath('https://elsewhere.invalid/api/')).toThrow();
  expect(() => apiPath('//elsewhere.invalid/api/')).toThrow();
});
