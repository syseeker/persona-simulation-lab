import { sveltekit } from '@sveltejs/kit/vite';
import adapter from '@sveltejs/adapter-node';
import { defineConfig } from 'vitest/config';
import { resolve } from 'node:path';
const base = process.env.LAB_BASE_PATH ?? '';
if (base && (!/^\/(?:[A-Za-z0-9_-]+\/)*[A-Za-z0-9_-]+$/.test(base))) {
  throw new Error('LAB_BASE_PATH must be empty or a root-relative prefix without a trailing slash.');
}
export default defineConfig({
  plugins: [sveltekit({ adapter: adapter(), paths: { base: base as '' | `/${string}` } })],
  resolve: { alias: { '#dataset-reader': resolve('src/lib/server/datasetReader.ts') } },
  test: { include: ['src/**/*.test.ts'], testTimeout: 30000 }
});
