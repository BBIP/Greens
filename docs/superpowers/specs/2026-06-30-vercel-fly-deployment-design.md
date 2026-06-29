# Greens Vercel/Fly.io 배포 설계

## 목표

GitHub `BBIP/Greens` 저장소의 Outside Collaborator도 저장소 연결 없이 공개 데모를 운영할 수 있도록 한다. 프론트엔드는 개인 Vercel 계정에 CLI로 수동 배포하고, 백엔드는 Fly.io에 배포한다. 제출용 URL은 Vercel 프로덕션 URL 하나를 사용한다.

## 제약

- 사용자는 GitHub 조직의 Outside Collaborator이므로 Vercel Git 연동으로 원본 저장소를 가져오지 않는다.
- 배포는 로컬 체크아웃을 기준으로 수행한다.
- GitHub 푸시에 따른 자동 배포는 이번 범위에 포함하지 않는다.
- 비밀값은 저장소나 채팅에 기록하지 않고 Vercel/Fly.io의 환경변수 또는 secret으로만 관리한다.
- 현재 작업 트리의 기존 사용자 변경은 수정하거나 커밋하지 않는다.

## 아키텍처

1. 브라우저는 Vercel의 Vite 정적 프론트엔드에 접속한다.
2. React Router의 모든 화면 경로는 Vercel SPA fallback을 통해 `index.html`로 진입한다.
3. 프론트엔드 API 호출은 `VITE_API_BASE_URL`을 기준으로 Fly.io의 FastAPI `/api` 엔드포인트에 요청한다.
4. FastAPI는 운영 데이터베이스와 Upstage/공공데이터 API를 환경변수로 연결한다.
5. Vercel CORS origin을 FastAPI에 명시하되, 로컬 개발 origin도 함께 허용한다.

## 프론트엔드 배포

- 루트 디렉터리에서 `npm run build`가 성공해야 한다.
- `vercel.json`에 Vite SPA deep-link fallback을 정의한다.
- API 주소 조합을 한 곳에서 관리하는 작은 유틸리티를 두고 기존 `/api/...` 호출을 이 유틸리티로 통일한다.
- 로컬 개발에서는 `VITE_API_BASE_URL`이 비어 있으므로 기존 Vite proxy를 계속 사용한다.
- 운영에서는 발급된 Fly.io 프로덕션 주소를 `VITE_API_BASE_URL` Vercel 빌드 환경변수로 지정한다.
- 최초에는 백엔드 연결 전 UI 확인용 프로덕션 URL을 발급할 수 있다. 백엔드 배포 후 환경변수를 추가하고 같은 Vercel 프로젝트를 다시 프로덕션 배포한다.

## 백엔드 배포

- FastAPI 실행용 Dockerfile과 `fly.toml`을 추가한다.
- 컨테이너는 Fly.io의 `PORT`에 맞춰 Uvicorn을 실행하고 외부 요청을 수신한다.
- `/`와 `/docs`로 기동 상태를 확인하고, 필요하면 별도의 가벼운 health endpoint를 사용한다.
- `DATABASE_URL`, `JWT_SECRET`, `UPSTAGE_API_KEY`, `DATA_GO_KR_API_KEY` 등 비밀값은 `fly secrets`로 설정한다.
- 영속 데이터는 임시 SQLite 파일에 의존하지 않고 운영 `DATABASE_URL`을 사용한다. 기존 Supabase/PostgreSQL 연결 정보를 우선 사용한다.
- 스케줄러 시작 실패가 전체 API 기동을 막지 않는지 검증하고, 배포 환경에서 필요한 외부 API 연결 실패를 로그로 구분한다.

## 오류 처리와 보안

- 프론트엔드는 API base URL 누락, 네트워크 오류, 비정상 응답을 사용자에게 오류 상태로 표시한다.
- Vercel URL이 확정되면 FastAPI CORS를 해당 origin과 로컬 개발 origin으로 제한한다.
- `.env`, API 키, 데이터베이스 비밀번호는 Git에 추가하지 않는다.
- `JWT_SECRET`은 개발 기본값을 사용하지 않고 운영용 임의 값을 설정한다.
- Fly.io와 Vercel 로그에 비밀값이 출력되지 않도록 한다.

## 검증

1. 프론트엔드 lint와 production build를 실행한다.
2. 백엔드 단위 테스트를 실행하고 FastAPI가 컨테이너에서 기동하는지 확인한다.
3. Vercel 프로덕션 URL의 `/`, `/products`, `/dashboard` 직접 접속과 새로고침을 확인한다.
4. Fly.io의 `/`, `/docs` 및 주요 `/api` 엔드포인트 응답을 확인한다.
5. Vercel 화면에서 로그인, 상품 목록, 상세, 결재 흐름, 대시보드의 핵심 데모 동선을 점검한다.
6. 브라우저 콘솔의 CORS, mixed-content, 404 오류가 없는지 확인한다.

## 배포와 갱신 절차

- Vercel CLI 로그인은 사용자가 브라우저 또는 인증 코드로 완료한다.
- Fly.io CLI 로그인과 결제수단 등록은 사용자가 완료한다.
- 최초 배포 후 생성된 Vercel 프로젝트 연결 정보는 로컬 `.vercel`에 저장하며 Git에는 포함하지 않는다.
- 코드 변경 후에는 로컬 검증을 거쳐 동일 Vercel/Fly.io 프로젝트에 수동 재배포한다.
- 최종 제출물에는 Vercel 프로덕션 URL만 데모 URL로 제공한다.

## 완료 조건

- 공개 Vercel URL에서 주요 프론트 화면을 직접 열 수 있다.
- 프론트가 Fly.io 백엔드의 실제 API를 호출한다.
- 핵심 데모 동선이 공개 환경에서 정상 동작한다.
- 저장소에 비밀정보가 포함되지 않는다.
- 재배포 절차가 README에 기록되어 있다.
