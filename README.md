<div align="center">
  <h1>🌱 Greens (그린즈)</h1>
  <p><b>대기업과 중소기업을 연결하는 B2B 친환경 제품 거래 및 Scope 3 탄소 배출 관리 플랫폼</b></p>
  <p>Scope 3 공급망 탄소 배출 공시 의무 대응과 공공기관/대기업의 녹색구매 가이드를 실천하기 위한 B2B 디지털 솔루션입니다.</p>
</div>

<br/>

## ✨ 주요 기능 (Features)

- **AI 기반 자동 인증 검증 (AI Automated Certification Verification)**
  - 공급사가 업로드한 친환경 인증서(환경표지, 저탄소제품 등)를 OCR 및 AI 패턴 매핑을 통해 자동으로 파싱 및 유효성 검증.
  - 검증 완료된 제품에 **"AI 검증 완료"** 마크 노출 및 관리자 검증 관리자 승인 플로우 제공.
  
- **양방향 실시간 탄소 계산기 (Bidirectional Carbon Calculator)**
  - **방향 A (목표 탄소량 기준)**: 줄이고자 하는 탄소 배출 감축 목표량($kg$)을 입력하면 구매해야 하는 친환경 제품의 수량 자동 산출.
  - **방향 B (제품 구매 수량 기준)**: 구매할 수량을 입력하면 일반 제품 대비 탄소 배출 감축량 및 Scope 3 기여 크레딧(BC) 즉시 계산.
  
- **B2B 특화 결재 & 발주 프로세스 (B2B Approval Workflow)**
  - 실무자의 구매 요청(기안 상신) ➡️ 관리자의 검토 및 승인/반려(사유 작성 가능) ➡️ 최종 B2B 결제(법인카드, 세금계산서, B2B 외상 등) ➡️ 거래 명세서 및 탄소 감축 증빙 서식 발행.
  
- **Scope 3 대시보드 & 리포트 (Scope 3 Dashboard & Reports)**
  - 누적 탄소 감축량(kg), 획득 탄소 크레딧(BC), 총 녹색 제품 구매 현황 모니터링.
  - TCFD(기후변화 관련 재무정보 공개 태스크포스) 대응에 적합한 월별 탄소 감축 통계 시각화 및 CSV 파일 다운로드 기능.

<br/>

## 🛠 기술 스택 (Tech Stack)

### 프론트엔드 (Frontend)
- **Framework:** React 19 + Vite 8
- **Routing:** React Router v7
- **State & Authentication:** React Context API (`AuthContext`)
- **Styling:** Vanilla CSS (CSS Variables 기반 HSL 컬러 팔레트, Glassmorphism UI 적용)

### 백엔드 (Backend)
- **Framework:** FastAPI (Python 3.10+)
- **Database / ORM:** SQLite (개발용 `greens.db`) / PostgreSQL + SQLAlchemy ORM
- **Task Scheduler:** APScheduler (24시간 주기 자동 친환경 제품 정보 동기화 및 시딩 작업 수행)

<br/>

## 📂 프로젝트 구조 (Project Structure)

```text
Greens/
├── backend/                  # 백엔드 (FastAPI) 프로젝트 폴더
│   ├── app/
│   │   ├── api/              # API 라우터 (인증, 상품, 기안/결재, 탄소계산, OCR 등)
│   │   ├── tasks/            # 백그라운드 스케줄러 & 크롤링 태스크 (seeder 포함)
│   │   ├── database.py       # 데이터베이스 및 SQLAlchemy 세션 설정
│   │   ├── main.py           # FastAPI 애플리케이션 엔트리포인트
│   │   └── models.py         # SQLAlchemy DB 모델 정의
│   ├── .env.example          # 백엔드 환경 변수 템플릿
│   ├── requirements.txt      # Python 의존성 패키지 목록
│   └── greens.db             # 로컬 SQLite 데이터베이스 파일 (자동 생성)
├── src/                      # 프론트엔드 (React) 프로젝트 폴더
│   ├── components/           # 공통 UI 컴포넌트 (Navbar 등)
│   ├── context/              # 인증 및 결재 비즈니스 로직 (AuthContext)
│   ├── pages/                # 각 라우트별 페이지 컴포넌트 및 스타일 (Home, ProductList, Dashboard 등)
│   ├── App.jsx               # React Router 라우팅 설정
│   ├── index.css             # 글로벌 스타일 및 HSL 디자인 토큰 정의
│   └── main.jsx              # React 엔트리포인트
├── package.json              # 프론트엔드/백엔드 동시 실행 스크립트 설정
├── vite.config.js            # Vite 빌드 및 백엔드 API 프록시 설정
└── README.md                 # 본 가이드 문서
```

<br/>

## 🚀 로컬 실행 방법 (Getting Started)

프로젝트를 원활하게 시작하기 위해서는 **Node.js(v18 이상)** 및 **Python(3.10 이상)**이 설치되어 있어야 합니다.

### 1. 프론트엔드 의존성 패키지 설치
루트 디렉토리에서 아래 명령어를 실행하여 필요한 NPM 의존성 패키지를 설치합니다.
```bash
npm install
```

### 2. 백엔드 가상환경(venv) 구축 및 의존성 패키지 설치
`backend` 디렉토리로 이동하여 Python 가상환경을 생성하고 의존성 라이브러리를 설치합니다.

**macOS / Linux:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd ..
```

**Windows (PowerShell):**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cd ..
```

### 3. 백엔드 환경 설정 (.env)
백엔드 로컬 실행을 위한 환경 변수 파일을 복사하여 생성합니다. 기본 설정으로 SQLite가 동작하도록 지정되어 있습니다.
```bash
cp backend/.env.example backend/.env
```

### 4. 개발 서버 실행 (Frontend & Backend 동시 구동)
루트 디렉토리에서 아래 통합 명령어를 실행하면 **프론트엔드 Vite 개발 서버(Port: 5173)**와 **백엔드 Uvicorn API 서버(Port: 8000)**가 동시에 실행됩니다.
```bash
npm run dev
```
- **프론트엔드 URL:** [http://localhost:5173](http://localhost:5173)
- **백엔드 API 문서 (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs) (또는 `/redoc`)

> [!NOTE]
> 서버 기동 시 백엔드의 APScheduler가 가동되어 데이터베이스가 없는 경우 자동으로 `greens.db` 생성 및 테스트용 친환경 상품 데이터를 시딩(Seed)합니다.

<br/>

## 🔒 테스트 계정 및 역할 정보 (Test Accounts)

사용자의 역할(Role)에 따라 기안 상신/결재 승인 등의 화면 구성이 달라집니다. 테스트 및 시연을 위해 아래 기본 데모 계정을 사용할 수 있습니다. 화면 상단의 네비게이션 바에서 역할(실무자/관리자) 전환 기능을 지원합니다.

| 역할 (Role) | 이메일 (Email) | 비밀번호 (Password) | 주요 권한 및 화면 |
| :--- | :--- | :--- | :--- |
| **실무자 (Practitioner)** | `practitioner@greens.com` | `password123` | 상품 탐색, 양방향 탄소 시뮬레이션, 구매 기안 상신, 본인 기안 이력 확인 |
| **관리자 (Admin)** | `admin@greens.com` | `password123` | 결재 대기함(승인/반려), B2B 결제 진행, 기업 누적 Scope 3 대시보드 모니터링, 리포트 다운로드 |

<br/>

## 💡 개발용 핵심 스크립트 (Scripts)

- `npm run dev`: 프론트엔드와 백엔드를 동시에 로컬 개발 모드로 구동합니다 (`concurrently` 사용).
- `npm run dev:frontend`: Vite 프론트엔드 서버만 단독 실행합니다.
- `npm run dev:backend`: Uvicorn 백엔드 API 서버만 단독 실행합니다.
- `npm run build`: Vite를 활용해 프로덕션 빌드를 생성합니다.
