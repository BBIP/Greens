# Greens 배포 운영 가이드

## 운영 주소

- 제출용 데모: <https://greens-b2b-demo.vercel.app>
- 백엔드 API: <https://greens-b2b-api-bbip-2026.fly.dev>
- API 문서: <https://greens-b2b-api-bbip-2026.fly.dev/docs>

프론트엔드는 개인 Vercel 프로젝트에 CLI로 수동 배포한다. GitHub 원본 저장소는 Outside Collaborator 권한 때문에 Vercel Git 연동에 사용하지 않는다.

## 환경변수

Vercel Production:

- `VITE_API_BASE_URL=https://greens-b2b-api-bbip-2026.fly.dev`

Fly.io secrets:

- `DATABASE_URL`
- `UPSTAGE_API_KEY`
- `DATA_GO_KR_API_KEY`
- `JWT_SECRET`
- `CORS_ORIGINS=https://greens-b2b-demo.vercel.app,http://localhost:5173`

비밀값은 저장소, 문서, 명령 출력에 기록하지 않는다.

## 프론트 재배포

저장소 루트에서 실행한다.

```powershell
npm.cmd test
npm.cmd run lint
npm.cmd run build
npx.cmd --yes vercel@latest deploy --prod --yes --scope greens1
```

## 백엔드 재배포

`backend` 디렉터리에서 실행한다. 로컬 Docker는 필요하지 않다.

```powershell
& .venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
& "$HOME\.fly\bin\flyctl.exe" deploy --remote-only
```

## 비용 관리

- Fly 머신은 1개만 유지한다.
- `auto_stop_machines = "stop"`, `auto_start_machines = true`, `min_machines_running = 0`으로 유휴 시 정지한다.
- Fly.io에는 지속적인 무료 티어가 없으므로 대시보드의 월 누적 사용액을 확인한다.
- 상태 확인: `flyctl status --app greens-b2b-api-bbip-2026`
