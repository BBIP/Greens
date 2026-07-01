import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';

const readWorkflow = (name) =>
  readFile(new URL(`../.github/workflows/${name}`, import.meta.url), 'utf8');

test('frontend workflow deploys main frontend changes to the existing Vercel project', async () => {
  const workflow = await readWorkflow('deploy-frontend.yml');

  assert.match(workflow, /branches:\s*\[main\]/);
  assert.match(workflow, /- ['"]?src\/\*\*['"]?/);
  assert.match(workflow, /permissions:\s*\r?\n\s+contents: read/);
  assert.match(workflow, /VERCEL_TOKEN: \$\{\{ secrets\.VERCEL_TOKEN \}\}/);
  assert.match(workflow, /VERCEL_ORG_ID: \$\{\{ secrets\.VERCEL_ORG_ID \}\}/);
  assert.match(workflow, /VERCEL_PROJECT_ID: \$\{\{ secrets\.VERCEL_PROJECT_ID \}\}/);
  assert.match(workflow, /vercel@54\.18\.6 deploy --prebuilt --prod/);
});

test('backend workflow deploys main backend changes to the existing Fly app', async () => {
  const workflow = await readWorkflow('deploy-backend.yml');

  assert.match(workflow, /branches:\s*\[main\]/);
  assert.match(workflow, /- ['"]?backend\/\*\*['"]?/);
  assert.match(workflow, /permissions:\s*\r?\n\s+contents: read/);
  assert.match(workflow, /working-directory: backend/);
  assert.match(workflow, /flyctl deploy --remote-only/);
  assert.match(workflow, /FLY_API_TOKEN: \$\{\{ secrets\.FLY_API_TOKEN \}\}/);
});
