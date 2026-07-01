# GitHub Actions Deployment Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Automatically deploy frontend changes from `main` to the existing Vercel project and backend changes from `main` to the existing Fly.io app without changing either production URL.

**Architecture:** Two independent GitHub Actions workflows use path filters so frontend changes deploy only to Vercel and `backend/**` changes deploy only to Fly.io. Repository secrets provide deployment credentials; no secret values are committed. A Node test parses the workflow text and guards triggers, permissions, project-preserving commands, and required secret references.

**Tech Stack:** GitHub Actions, Vercel CLI, Fly.io `flyctl`, Node.js test runner, npm, Python unittest

---

### Task 1: Workflow contract test

**Files:**
- Create: `tests/deployment-workflows.test.mjs`
- Modify: `package.json`

- [ ] **Step 1: Write the failing workflow contract test**

Create tests that require `.github/workflows/deploy-frontend.yml` and `.github/workflows/deploy-backend.yml`, assert `main` push triggers and path filters, require `contents: read`, and verify references to `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`, and `FLY_API_TOKEN`.

- [ ] **Step 2: Run the test to verify it fails**

Run: `node --test tests/deployment-workflows.test.mjs`

Expected: FAIL because the workflow files do not exist.

- [ ] **Step 3: Add the new test to `npm test`**

Set the script to:

```json
"test": "node --test tests/api-url.test.mjs tests/vercel-config.test.mjs tests/deployment-workflows.test.mjs"
```

### Task 2: Vercel production workflow

**Files:**
- Create: `.github/workflows/deploy-frontend.yml`

- [ ] **Step 1: Implement the frontend workflow**

Use `push` on `main`, `workflow_dispatch`, frontend path filters, `contents: read`, concurrency cancellation, Node 24, `npm ci`, `npm test`, and pinned `vercel@54.18.6` commands:

```yaml
npx --yes vercel@54.18.6 pull --yes --environment=production --token="${{ secrets.VERCEL_TOKEN }}"
npx --yes vercel@54.18.6 build --prod --token="${{ secrets.VERCEL_TOKEN }}"
npx --yes vercel@54.18.6 deploy --prebuilt --prod --token="${{ secrets.VERCEL_TOKEN }}"
```

Expose `VERCEL_ORG_ID` and `VERCEL_PROJECT_ID` only from repository secrets.

- [ ] **Step 2: Run the contract and frontend tests**

Run: `npm test`

Expected: frontend workflow tests PASS; backend workflow test remains FAIL until Task 3.

### Task 3: Fly.io production workflow

**Files:**
- Create: `.github/workflows/deploy-backend.yml`

- [ ] **Step 1: Implement the backend workflow**

Use `push` on `main`, `workflow_dispatch`, `backend/**` path filtering, `contents: read`, concurrency cancellation, Python 3.12, dependency installation, targeted deployment unit tests, `superfly/flyctl-actions/setup-flyctl@master`, and:

```yaml
- run: flyctl deploy --remote-only
  working-directory: backend
  env:
    FLY_API_TOKEN: ${{ secrets.FLY_API_TOKEN }}
```

- [ ] **Step 2: Run all local verification**

Run:

```powershell
npm.cmd test
npm.cmd run lint
npm.cmd run build
python -m unittest backend.tests.test_fly_config
```

Expected: all available checks PASS. If the local Python environment lacks dependencies, record that limitation and rely on GitHub Actions to install them before its backend tests.

### Task 4: Deployment runbook

**Files:**
- Modify: `docs/deployment.md`

- [ ] **Step 1: Document repository secrets and triggers**

Document these repository secrets without values:

- `VERCEL_TOKEN`
- `VERCEL_ORG_ID`
- `VERCEL_PROJECT_ID`
- `FLY_API_TOKEN`

Document that frontend and backend production URLs remain unchanged and that both workflows can be started manually with `workflow_dispatch`.

- [ ] **Step 2: Verify no secrets were committed**

Run: `git diff --check` and inspect `git diff -- .github docs/deployment.md`.

Expected: no secret values, whitespace errors, or unrelated changes.

### Task 5: GitHub configuration and live verification

**Files:** None

- [ ] **Step 1: Add repository secrets through GitHub Settings or authenticated GitHub CLI**

Never print secret values. Confirm only the secret names after creation.

- [ ] **Step 2: Push the feature branch and merge through review**

Push `codex/github-actions-deploy`; merge it to `main` after checks pass.

- [ ] **Step 3: Verify Actions and production aliases**

Confirm the workflow run succeeds and these URLs still resolve:

- `https://greens-b2b-demo.vercel.app`
- `https://greens-b2b-api-bbip-2026.fly.dev/health`

