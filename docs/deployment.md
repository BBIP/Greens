# Greens 배포 운영 가이드

## 운영 주소

- 프론트엔드: <https://greens-b2b-demo.vercel.app>
- 백엔드 API: <https://greens-b2b-api-bbip-2026.fly.dev>
- API 문서: <https://greens-b2b-api-bbip-2026.fly.dev/docs>

기존 Vercel 프로젝트와 Fly.io 앱을 계속 사용하므로 GitHub Actions 자동 배포 후에도 위 주소는 바뀌지 않는다.

## GitHub Actions 자동 배포

`main`에 반영된 파일 경로에 따라 필요한 서비스만 배포한다.

- 프론트엔드 관련 파일 변경: `.github/workflows/deploy-frontend.yml`
- `backend/**` 변경: `.github/workflows/deploy-backend.yml`
- 문서만 변경: 배포하지 않음

두 Workflow 모두 GitHub의 Actions 화면에서 `workflow_dispatch`로 수동 실행할 수 있다.

## GitHub Repository Secrets

저장소의 `Settings → Secrets and variables → Actions → Repository secrets`에 다음 네 항목을 등록한다.

- `VERCEL_TOKEN`: Vercel Account Settings의 Tokens에서 생성
- `VERCEL_ORG_ID`: 기존 Vercel 프로젝트의 `.vercel/project.json`에 있는 `orgId`
- `VERCEL_PROJECT_ID`: 기존 Vercel 프로젝트의 `.vercel/project.json`에 있는 `projectId`
- `FLY_API_TOKEN`: 기존 Fly.io 앱 `greens-b2b-api-bbip-2026`에 한정한 deploy token

Secret 값은 저장소 파일, 문서, 명령 출력, 이슈 또는 PR에 기록하지 않는다.

## 서비스 환경변수

Vercel Production 환경:

- `VITE_API_BASE_URL=https://greens-b2b-api-bbip-2026.fly.dev`

Fly.io secrets:

- `DATABASE_URL`
- `UPSTAGE_API_KEY`
- `DATA_GO_KR_API_KEY`
- `JWT_SECRET`
- `CORS_ORIGINS=https://greens-b2b-demo.vercel.app,http://localhost:5173`

서비스 환경변수와 GitHub Actions 배포용 Secret은 목적이 다르므로 둘 다 유지한다.

## 자동 배포 전 로컬 검증

저장소 루트:

```powershell
npm.cmd test
npm.cmd run lint
npm.cmd run build
```

백엔드 가상환경이 준비된 경우:

```powershell
python -m unittest backend.tests.test_deployment_settings backend.tests.test_fly_config backend.tests.test_main_deployment
```

## 비용 관리

- Fly Machine은 한 개만 유지한다.
- `auto_stop_machines = "stop"`, `auto_start_machines = true`, `min_machines_running = 0`으로 유휴 시간에는 정지한다.
- 상태 확인 주소: <https://greens-b2b-api-bbip-2026.fly.dev/health>
