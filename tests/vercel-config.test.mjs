import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';

test('rewrites SPA routes to index.html', async () => {
  const config = JSON.parse(await readFile(new URL('../vercel.json', import.meta.url), 'utf8'));
  assert.deepEqual(config.rewrites, [{ source: '/(.*)', destination: '/index.html' }]);
});

test('excludes backend and local caches from frontend deployments', async () => {
  const ignored = (await readFile(new URL('../.vercelignore', import.meta.url), 'utf8')).split(/\r?\n/);

  assert.ok(ignored.includes('backend'));
  assert.ok(ignored.includes('.npm-cache'));
  assert.ok(ignored.includes('.pip-cache'));
});
