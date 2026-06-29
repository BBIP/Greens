import assert from 'node:assert/strict';
import test from 'node:test';

import { apiUrl } from '../src/api.js';

test('keeps relative API paths for the Vite development proxy', () => {
  assert.equal(apiUrl('/api/products', ''), '/api/products');
});

test('prefixes production API paths and removes a trailing slash', () => {
  assert.equal(
    apiUrl('/api/products?cert=FSC', 'https://greens-api.fly.dev/'),
    'https://greens-api.fly.dev/api/products?cert=FSC',
  );
});

test('rejects paths that are not absolute application paths', () => {
  assert.throws(() => apiUrl('api/products', ''), /start with/);
});
