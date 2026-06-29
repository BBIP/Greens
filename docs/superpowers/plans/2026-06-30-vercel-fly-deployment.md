# Vercel/Fly.io Deployment Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deploy the Vite frontend from the local checkout to Vercel, deploy the FastAPI backend to Fly.io, and connect both behind one public Vercel demo URL.

**Architecture:** Keep local development on Vite's `/api` proxy while production requests use a single `VITE_API_BASE_URL` helper. Vercel serves the React SPA and Fly.io remotely builds and runs a Dockerized FastAPI service connected to production secrets and PostgreSQL.

**Tech Stack:** React 19, Vite 8, Node test runner, FastAPI, SQLAlchemy, Python unittest, Dockerfile, Vercel CLI, Fly.io `flyctl`

---

### Task 1: Centralize frontend API URLs

**Files:**
- Create: `tests/api-url.test.mjs`
- Create: `src/api.js`
- Modify: `package.json`
- Modify: `src/pages/ProductList.jsx`
- Modify: `src/pages/ProductDetail.jsx`
- Modify: `src/pages/Checkout.jsx`
- Modify: `src/pages/Receipt.jsx`
- Modify: `src/pages/Dashboard.jsx`
- Modify: `src/context/AuthContext.jsx`

- [ ] **Step 1: Add a failing API URL unit test**

```js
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
```

Add the exact test command to `package.json`:

```json
"test": "node --test tests/api-url.test.mjs"
```

- [ ] **Step 2: Run the test and verify it fails**

Run: `npm.cmd test`

Expected: FAIL because `src/api.js` does not exist.

- [ ] **Step 3: Implement the API URL helper**

Create `src/api.js`:

```js
const defaultBaseUrl = import.meta.env?.VITE_API_BASE_URL ?? '';

export function apiUrl(path, baseUrl = defaultBaseUrl) {
  if (!path.startsWith('/')) {
    throw new Error('API path must start with "/"');
  }

  const normalizedBaseUrl = baseUrl.trim().replace(/\/+$/, '');
  return `${normalizedBaseUrl}${path}`;
}
```

Import `apiUrl` in every file containing `fetch()` and wrap each application API path. Examples:

```js
fetch(apiUrl('/api/products'));
fetch(apiUrl(`/api/products/${id}`));
fetch(apiUrl(`/api/drafts/${draft.id}/checkout`), options);
```

For the product filter, build the path before passing it to the helper:

```js
const path = filter === 'all' ? '/api/products' : `/api/products?cert=${encodeURIComponent(filter)}`;
fetch(apiUrl(path));
```

- [ ] **Step 4: Verify all API calls use the helper**

Run: `rg -n "fetch\\((['\"]|`)\/api" src`

Expected: no matches.

Run: `npm.cmd test`

Expected: all API URL tests PASS.

- [ ] **Step 5: Commit the API URL change**

```powershell
git add package.json src/api.js tests/api-url.test.mjs src/pages/ProductList.jsx src/pages/ProductDetail.jsx src/pages/Checkout.jsx src/pages/Receipt.jsx src/pages/Dashboard.jsx src/context/AuthContext.jsx
git commit -m "feat: support a production API base URL"
```

### Task 2: Make the Vite SPA deployable on Vercel

**Files:**
- Create: `tests/vercel-config.test.mjs`
- Create: `vercel.json`
- Modify: `.gitignore`
- Modify: `package.json`

- [ ] **Step 1: Add a failing Vercel configuration test**

Create `tests/vercel-config.test.mjs`:

```js
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';

test('rewrites SPA routes to index.html', async () => {
  const config = JSON.parse(await readFile(new URL('../vercel.json', import.meta.url), 'utf8'));
  assert.deepEqual(config.rewrites, [{ source: '/(.*)', destination: '/index.html' }]);
});
```

Update the test command in `package.json`:

```json
"test": "node --test tests/api-url.test.mjs tests/vercel-config.test.mjs"
```

- [ ] **Step 2: Run the test and verify it fails**

Run: `npm.cmd test`

Expected: FAIL with `ENOENT` for `vercel.json`.

- [ ] **Step 3: Add the Vercel SPA configuration**

Create `vercel.json`:

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "rewrites": [
    {
      "source": "/(.*)",
      "destination": "/index.html"
    }
  ]
}
```

Append `.vercel` to `.gitignore` so the personal Vercel project link is not committed:

```gitignore
# Local deployment links
.vercel
```

- [ ] **Step 4: Verify the frontend**

Run: `npm.cmd test`

Expected: all Node tests PASS.

Run: `npm.cmd run lint`

Expected: exit code 0.

Run: `npm.cmd run build`

Expected: Vite production build succeeds and writes `dist/`.

- [ ] **Step 5: Commit the Vercel configuration**

```powershell
git add .gitignore package.json vercel.json tests/vercel-config.test.mjs
git commit -m "build: configure Vercel SPA deployment"
```

### Task 3: Create the initial Vercel production deployment

**Files:**
- Local-only: `.vercel/project.json`

- [ ] **Step 1: Authenticate the user's Vercel account**

Run: `npx.cmd vercel@latest login`

Expected: the user completes the displayed browser/device authorization and the CLI reports a successful login.

- [ ] **Step 2: Deploy the frontend from the local checkout**

Run: `npx.cmd vercel@latest --prod`

When prompted, use the personal Vercel scope, create a new project, accept the detected Vite framework, use the repository root, and keep `npm run build` with `dist` output.

Expected: the command prints a public `https://*.vercel.app` production URL and creates ignored `.vercel/project.json`.

- [ ] **Step 3: Verify public SPA routes**

Open the production URL at `/`, `/products`, and `/dashboard`, then refresh each route.

Expected: all routes return the React application; API-backed screens may show empty/error states until Fly.io is connected.

### Task 4: Make FastAPI production-configurable

**Files:**
- Create: `backend/tests/test_deployment_settings.py`
- Create: `backend/app/settings.py`
- Modify: `backend/app/main.py`
- Modify: `backend/.env.example`

- [ ] **Step 1: Add failing deployment settings tests**

Create `backend/tests/test_deployment_settings.py`:

```python
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.settings import get_cors_origins


class DeploymentSettingsTest(unittest.TestCase):
    def test_defaults_to_local_vite_origin(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertEqual(["http://localhost:5173"], get_cors_origins())

    def test_parses_and_normalizes_comma_separated_origins(self):
        with patch.dict(
            "os.environ",
            {"CORS_ORIGINS": "https://greens.vercel.app/, http://localhost:5173"},
            clear=True,
        ):
            self.assertEqual(
                ["https://greens.vercel.app", "http://localhost:5173"],
                get_cors_origins(),
            )


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run the test and verify it fails**

Run: `& 'C:\Users\방정우\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m unittest backend.tests.test_deployment_settings -v`

Expected: FAIL because `app.settings` does not exist.

- [ ] **Step 3: Implement deployment settings and health behavior**

Create `backend/app/settings.py`:

```python
import os


def get_cors_origins() -> list[str]:
    raw_origins = os.getenv("CORS_ORIGINS", "")
    origins = [origin.strip().rstrip("/") for origin in raw_origins.split(",") if origin.strip()]
    return origins or ["http://localhost:5173"]
```

Replace `backend/app/main.py` with:

```python
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import auth, carbon, drafts, ocr, products
from .database import Base, engine
from .settings import get_cors_origins
from .tasks.crawler import start_scheduler

logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Greens B2B ESG Procurement Platform API",
    description="Backend API for B2B green product purchasing, approval workflow, and Scope 3 carbon simulation",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(products.router, prefix="/api")
app.include_router(drafts.router, prefix="/api")
app.include_router(carbon.router, prefix="/api")
app.include_router(ocr.router, prefix="/api")


@app.on_event("startup")
def on_startup():
    try:
        start_scheduler()
    except Exception:
        logger.exception("Background scheduler failed to start")


@app.get("/")
def read_root():
    return {"message": "Welcome to Greens ESG B2B Procurement API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
```

Add the public configuration name to `backend/.env.example`:

```dotenv
CORS_ORIGINS=http://localhost:5173
```

- [ ] **Step 4: Run backend verification**

Run: `& 'C:\Users\방정우\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m unittest backend.tests.test_deployment_settings -v`

Expected: 2 tests PASS.

Create a workspace-local Python environment and install backend requirements:

```powershell
& 'C:\Users\방정우\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m venv backend/.venv
& backend/.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
```

Run: `& backend/.venv/Scripts/python.exe -m unittest discover -s backend/tests -p "test_*.py"`

Expected: all non-integration tests PASS and credential-gated integration tests SKIP.

- [ ] **Step 5: Commit production settings**

```powershell
git add backend/app/settings.py backend/app/main.py backend/.env.example backend/tests/test_deployment_settings.py
git commit -m "feat: add production backend settings"
```

### Task 5: Add Fly.io runtime files

**Files:**
- Create: `backend/Dockerfile`
- Create: `backend/.dockerignore`
- Create: `backend/fly.toml`

- [ ] **Step 1: Add the backend Dockerfile**

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}"]
```

Create `backend/.dockerignore`:

```dockerignore
.env
venv
__pycache__
.pytest_cache
tests
*.db
*.sqlite3
```

- [ ] **Step 2: Add the Fly.io application configuration**

Create `backend/fly.toml`:

```toml
app = "greens-b2b-api-bbip-2026"
primary_region = "nrt"

[build]
  dockerfile = "Dockerfile"

[env]
  PORT = "8080"
  CERTIFICATION_DATA_SOURCE = "mock"

[http_service]
  internal_port = 8080
  force_https = true
  auto_stop_machines = "stop"
  auto_start_machines = true
  min_machines_running = 0
  processes = ["app"]

[[vm]]
  memory = "1gb"
  cpu_kind = "shared"
  cpus = 1
```

- [ ] **Step 3: Validate runtime files without a local Docker daemon**

Run: `flyctl config validate --config backend/fly.toml`

Expected: configuration is valid. If the globally unique app name is already taken, change only the `app` value to the generated Fly.io name and rerun validation.

- [ ] **Step 4: Commit Fly.io runtime files**

```powershell
git add backend/Dockerfile backend/.dockerignore backend/fly.toml
git commit -m "build: add Fly.io backend deployment"
```

### Task 6: Deploy FastAPI to Fly.io

**Files:**
- No tracked file changes unless Fly.io requires a unique `app` value in `backend/fly.toml`

- [ ] **Step 1: Install and authenticate `flyctl`**

Install `flyctl` using Fly.io's official Windows installer, restart the shell path if requested, then run: `flyctl auth login`

Expected: the user completes browser authentication and `flyctl auth whoami` prints the active account.

- [ ] **Step 2: Create the Fly application without deploying**

Run: `flyctl apps create greens-b2b-api-bbip-2026`

Expected: app creation succeeds. If the name is occupied, use Fly.io's suggested unique name, update `backend/fly.toml`, and commit that one-line change.

- [ ] **Step 3: Set production secrets without printing values**

From `backend/`, set these interactively or directly in the Fly.io dashboard:

```text
DATABASE_URL
JWT_SECRET
UPSTAGE_API_KEY
DATA_GO_KR_API_KEY
CORS_ORIGINS
```

Initially set `CORS_ORIGINS` to the Vercel production origin created in Task 3. Do not store any secret values in shell history, files, logs, or commits.

- [ ] **Step 4: Deploy using Fly.io's remote builder**

Run from `backend/`: `flyctl deploy --remote-only`

Expected: remote image build succeeds, one Fly Machine is created, and a public `https://greens-b2b-api-bbip-2026.fly.dev` URL is reported.

- [ ] **Step 5: Verify backend health and API**

Run:

```powershell
Invoke-RestMethod https://greens-b2b-api-bbip-2026.fly.dev/health
Invoke-RestMethod https://greens-b2b-api-bbip-2026.fly.dev/api/products
```

Expected: health returns `status: ok`; products returns a non-empty JSON list.

### Task 7: Connect production frontend and document operations

**Files:**
- Modify: `README.md`
- Vercel project environment: `VITE_API_BASE_URL`

- [ ] **Step 1: Set the Vercel production API base URL**

In the Vercel project, set `VITE_API_BASE_URL` for Production to the verified Fly.io origin, without a trailing slash.

- [ ] **Step 2: Redeploy the Vercel production frontend**

Run: `npx.cmd vercel@latest --prod`

Expected: deployment succeeds and the existing Vercel production domain points to the new build.

- [ ] **Step 3: Document manual deployment operations**

Add a README deployment section containing:

````markdown
## 배포

- 제출용 프론트엔드: Vercel 프로덕션 URL
- 백엔드 API: Fly.io 프로덕션 URL
- 프론트 환경변수: `VITE_API_BASE_URL`
- 백엔드 필수 secrets: `DATABASE_URL`, `JWT_SECRET`, `UPSTAGE_API_KEY`, `DATA_GO_KR_API_KEY`, `CORS_ORIGINS`

프론트 재배포:

```powershell
npm.cmd test
npm.cmd run lint
npm.cmd run build
npx.cmd vercel@latest --prod
```

백엔드 재배포:

```powershell
& backend/.venv/Scripts/python.exe -m unittest discover -s backend/tests -p "test_*.py"
Set-Location backend
flyctl deploy --remote-only
```
````

- [ ] **Step 4: Run final local verification**

Run:

```powershell
npm.cmd test
npm.cmd run lint
npm.cmd run build
& backend/.venv/Scripts/python.exe -m unittest discover -s backend/tests -p "test_*.py"
```

Expected: all commands exit 0; credential-gated integration tests may report SKIP.

- [ ] **Step 5: Verify the public demo flow**

At the Vercel production URL, verify home, products, product detail, role switch/login, draft creation, approval, checkout, receipt, dashboard statistics, and direct route refresh. Confirm browser network requests target the Fly.io origin and no CORS or mixed-content errors appear.

- [ ] **Step 6: Commit deployment documentation**

```powershell
git add README.md
git commit -m "docs: document production deployment"
```
