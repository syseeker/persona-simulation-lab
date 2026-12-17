import { resolve } from '$app/paths';

/** Prefix only application URLs; never rewrite external evidence destinations. */
export function apiPath(path: string): string {
  if (!path.startsWith('/api/') || /[\\\r\n]/.test(path)) {
    throw new Error('Expected a local application API path.');
  }
  return resolve('/').replace(/\/$/, '') + path;
}
