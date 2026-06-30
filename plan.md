# Greens — Scope 3 대응 B2B 친환경 조달 플랫폼 개발 계획

본 문서는 `Greens_기획서_최종.pdf` 내용을 바탕으로 AI 에이전트 및 개발자가 본 프로젝트의 배경, 요구사항, 구조, 구현 세부사항을 즉시 이해하고 개발에 착수할 수 있도록 규격화하여 작성된 개발 계획서(Blueprint)입니다.

---

## 1. 프로젝트 개요 (Project Overview)
* **서비스명**: Greens (그린즈)
* **한 줄 정의**: AI 기반 인증 자동 검증, 양방향 탄소 계산기, 결재 워크플로우 및 Scope 3 리포트를 통합 제공하는 B2B 친환경 조달 플랫폼
* **핵심 타깃**:
  * 녹색제품 의무구매 대상 공공기관의 실무자(구매 담당) 및 관리자(결재권자)
  * ESG 공시 의무가 있는 상장사의 실무자 및 관리자
  * 친환경 인증 제품을 납품하는 공급사

---

## 2. 개발 배경 및 해결 과제 (Background & Problem Definition)
2026년 K-ESG 공시 의무화 시행으로 공급망 내 간접 배출량인 **Scope 3 데이터** 제출 요구가 급증함에 따라, 기업 및 기관 구매 담당자의 친환경 조달 검증 및 데이터 수집 부담이 가중되고 있습니다. Greens는 기존 B2B 조달의 다음 3가지 문제를 해결합니다.

1. **인증 검증 공백**: 구매 담당자가 친환경 인증 유효성을 수기로 교차 검증하여 만료/허위 인증 제품이 유입되는 리스크 방지
2. **탄소 데이터 부재**: 구매 시 해당 거래가 Scope 3 감축에 기여하는 정량적 수치를 실시간으로 산출하여 외부 컨설팅 비용 절감
3. **결재 프로세스 단절**: B2B 조달의 기본인 '실무자 기안 ➡️ 관리자 결재' 워크플로우를 플랫폼 내에 내재화하여 구매 전환율 극대화

---

## 3. 핵심 기능 명세 (Core Feature Specifications)

### ① AI 인증 자동 검증 (AI Automated Certification Verification)
* **기능 요약**: 공급사가 업로드한 친환경 인증서(환경마크, GR, EL 등 16종)를 AI를 통해 자동으로 검증하고 표시합니다.
* **동작 방식**: 
  * LLM API (GPT-4o/Claude) + OCR 엔진 (Clova OCR)을 활용해 PDF/이미지 형태의 인증서에서 핵심 항목(인증번호, 기관, 유효기간) 파싱
  * 공공 데이터베이스와의 교차 대조를 통해 위조 또는 만료와 같은 이상 징후 자동 검출
  * 최종 통과된 제품에 대해 상품 카드/상세 화면에 **"AI 검증 완료"** 배지 노출
* **리스크 방지 설계**: 법적 책임을 회피하기 위해 AI는 이상 징후에 대해 "경고/표시"만 수행하고, 최종 검증 판정은 관리자(사람)가 승인하는 구조로 설계합니다.

### ② 양방향 탄소 계산기 (Bidirectional Carbon Calculator)
* **기능 요약**: 구매량과 탄소 감축 목표량 사이의 유연한 양방향 시뮬레이션을 실시간 제공합니다.
* **시뮬레이션 방식**:
  * **방향 A (목표량 입력)**: 줄이고 싶은 탄소 감축 목표량(kg) 입력 ➡️ 해당 목표 달성을 위해 필요한 제품 구매 수량 자동 산출
  * **방향 B (수량 입력)**: 구매하고자 하는 수량 입력 ➡️ 예상 탄소 감축량 및 Scope 3 기여도(Carbon Credit, BC) 즉시 산출
* **데이터 원천**: 환경부 LCA DB, Ecoinvent 등 공개 전과정평가(LCA) 데이터를 기반으로 품목별 단위 탄소 지표를 산출하여 적용합니다.

### ③ B2B 결재 워크플로우 (B2B Approval Workflow)
* **기능 요약**: 실무자 구매 기안부터 관리자 전자서명 승인, 발주 및 증빙서 발행까지의 4단계 프로세스를 플랫폼 내에 구축합니다.
* **4단계 프로세스**:
  1. **실무자 구매 요청 (기안)**: 제품 탐색 후 탄소 시뮬레이터 결과를 토대로 구매 요청서 작성 및 결재 상신
  2. **관리자 전자서명 승인**: 관리자 대시보드 내 결재 대기함에서 기안서 내용 검토 후 전자서명(승인) 또는 반려 처리
  3. **발주 확정 (대량 단위)**: 승인 완료된 기안을 바탕으로 법인카드, 세금계산서, 외상 등 B2B 결제 처리
  4. **거래 영수증 자동 발행**: 거래 명세서 및 탄소 감축 증빙서가 포함된 서식을 PDF로 자동 생성 및 보관

### ④ Scope 3 대시보드 & 리포트 (Scope 3 Dashboard & Reports)
* **기능 요약**: B2B 바이어(기업/기관)의 환경 성과를 가시화하고 공시용 리포트를 발행합니다.
* **대시보드 메트릭**: 누적 탄소 감축량(kg), 획득 탄소 크레딧(BC) 현황, 총 녹색 구매 건수 및 금액 시각화
* **리포트 발행**: TCFD 호환 월별 탄소 감축 리포트 자동 생성 및 CSV/PDF 다운로드 지원

---

## 4. 활용 데이터 및 시스템 구성 (Data & Tech Stack)

### 기술 스택 (Tech Stack)
* **프론트엔드 (Frontend)**: React, Vite, React Router v7, Context API
* **백엔드 프레임워크 (Backend Framework)**: **FastAPI (Python 3.10+)**
  * *선정 사유*: 비동기 처리에 강하고, Python 기반 AI/LLM 라이브러리(LangChain, OpenAI) 및 데이터 크롤러(BeautifulSoup, Scrapy) 연동 생산성 극대화
* **데이터베이스 및 ORM (Database & ORM)**: **Supabase (PostgreSQL)** + **SQLModel 또는 Supabase Python SDK**
* **비동기 큐 및 스케줄러 (Async Queue & Scheduler)**: **Celery** + **Redis** (또는 FastAPI 내장 Background Tasks 및 APScheduler)
* **AI & 인프라 (AI & Infra)**: Naver Clova OCR API, LangChain (GPT-4o 연계 진위 검증 에이전트), **Supabase Storage** (인증서 이미지/PDF 원본 저장소), **Supabase Auth** (유저 인증 관리)

### 활용 데이터 구성
1. **친환경 인증 DB**: 환경표지인증, GR, EL 등 16종 (출처: KEITI, 조달청 녹색제품정보시스템)
2. **조달 상품 데이터**: 사무용품, MRO 주요 품목의 상품 및 거래 데이터 (출처: 조달청 나라장터 오픈API)
3. **LCA 탄소 지표 DB**: 품목별 단위 탄소 배출량 (출처: 환경부 LCA DB, Ecoinvent)
4. **인증서 원본 데이터**: 공급사가 제출한 PDF/이미지 샘플

### 데이터 파이프라인 흐름
```
[KEITI / 나라장터 오픈 API] ➡️ [크롤러 및 스케줄러] ➡️ [PostgreSQL DB 적재]
                                                      ⬇️
[프론트엔드 UI 노출] 💾 [유효성 검증 엔진] ⬅️ [SKU 매핑 및 인증서 매치]
```

---

## 5. 프론트엔드 라우팅 및 페이지별 사양 (Vite + React)

현재 프로젝트는 React Router v7 기반으로 구축되어 있으며, 역할군(Role)에 따른 권한 처리가 [AuthContext.jsx](file:///Users/opec/greens/Greens/src/context/AuthContext.jsx)에 구현되어 있습니다.

* **실무자 (Practitioner)**: 구매 기안 생성, 기안서 이력 조회 권한
* **관리자 (Admin)**: 결재 대기 기안 승인/반려, 결제 진행, 기업 전체 성과(Scope 3) 모니터링 권한

### 페이지 구성

#### 1. 랜딩 페이지: [Home.jsx](file:///Users/opec/greens/Greens/src/pages/Home.jsx) (`/`)
* **역할**: Greens 플랫폼의 3대 가치(AI 자동 인증, 탄소 크레딧, B2B 최적화) 제시
* **인터랙션**: 제품 카탈로그 탐색 버튼 및 대시보드 바로가기 제공

#### 2. B2B 친환경 카탈로그: [ProductList.jsx](file:///Users/opec/greens/Greens/src/pages/ProductList.jsx) (`/products`)
* **역할**: 친환경 인증 제품 목록 탐색
* **기능**: 인증 종류별 필터링 기능, AI 검증 완료 배지 및 예상 CO₂ 감축량 태그 노출

#### 3. 제품 상세 & 시뮬레이터: [ProductDetail.jsx](file:///Users/opec/greens/Greens/src/pages/ProductDetail.jsx) (`/products/:id`)
* **역할**: 단일 상품의 상세 스펙 표시 및 대량 구매 탄소 시뮬레이터 구동
* **기능**: 
  * 목표 탄소 감축량(kg) ↔️ 필요 구매 수량(개) 실시간 양방향 변환 입력 폼
  * 예상 총 결제 금액 및 예상 획득 탄소 크레딧(BC) 동적 계산
  * 실무자(`practitioner`) 로그인 시 "관리자에게 기안하기 (장바구니 담기)" 버튼 노출

#### 4. 대시보드 분기: `RoleBasedDashboard` (`/dashboard`)
* 로그인한 유저의 역할(`role`)에 따라 대시보드 페이지를 분기 처리합니다.
  * **실무자용**: [PractitionerDashboard.jsx](file:///Users/opec/greens/Greens/src/pages/PractitionerDashboard.jsx)
    * 본인의 기안 목록(기안번호, 일자, 수량, 금액, 상태: 대기/승인/반려) 테이블 조회
  * **관리자용**: [Dashboard.jsx](file:///Users/opec/greens/Greens/src/pages/Dashboard.jsx)
    * 기업 전체 누적 성과 요약 카드(구매 건수, 금액, 탄소 감축량, 크레딧)
    * 실무자 기안 대기함(승인 및 결제, 반려 액션 처리)
    * 최근 완료 구매 내역 및 탄소 크레딧 활용 제안 영역

#### 5. B2B 결제 및 발주: [Checkout.jsx](file:///Users/opec/greens/Greens/src/pages/Checkout.jsx) (`/checkout`)
* **역할**: 관리자가 승인한 기안에 대해 발주 정보 입력 및 최종 결제 승인
* **기능**: 
  * 발주 및 증빙 정보(수신 기업명, 담당자 성함, 결제 수단: 법인카드/세금계산서/외상) 입력 폼
  * 최종 결제 금액 및 Scope 3 탄소 감축량 최종 요약 제공

#### 6. 거래 명세서 및 증빙서: [Receipt.jsx](file:///Users/opec/greens/Greens/src/pages/Receipt.jsx) (`/receipt/:id`)
* **역할**: 거래 명세 및 탄소 감축 증빙 서식 문서화
* **기능**: 
  * 공급자/공급받는 자 정보 및 최종 합계 금액, 결제 수단 렌더링
  * 인정된 탄소 감축량(kg) 공식 인증서 디자인 영역
  * 브라우저 인쇄(`window.print()`)를 활용한 A4 규격 PDF 저장 기능 지원

---

## 6. 개발 태스크 체크리스트 (Implementation Checklist)
AI 에이전트들은 다음 순서에 따라 작업을 수행해 주시기 바랍니다.

- [x] 기획서 내용 분석 및 `plan.md` 최신화 완료 (현재 단계)
- [x] **UI/UX 미려화 작업 (`index.css` 및 페이지 CSS 고도화)**
  - [x] HSL 기반의 모던 친환경(Green & Slate/Emerald) 컬러 팔레트 구축
  - [x] Glassmorphic 패널 스타일 고도화 및 컴포넌트 마이크로 인터랙션 추가
- [x] **양방향 탄소 계산기 검증 로직 고도화**
  - [x] [ProductDetail.jsx](file:///Users/opec/greens/Greens/src/pages/ProductDetail.jsx) 내 양방향 실시간 수치 동기화의 오차 및 예외 처리 보강
- [x] **결재 프로세스 및 데이터 정합성 강화**
  - [x] 실무자 기안 작성 ➡️ 관리자 대시보드 실시간 반영 흐름 검증
  - [x] 반려 처리 시 실무자 기안함 상태 동기화 및 사유 기입 기능 추가
- [x] **거래 명세서 및 증빙서 화면 인쇄(Print) 스타일링**
  - [x] PDF 저장 및 A4 용지 규격 인쇄 시 UI가 깨지지 않도록 `@media print` 스타일 적용
- [x] **Scope 3 대시보드 리포팅 기능 구현**
  - [x] TCFD 호환 월별 탄소 감축 리포트 모달 또는 다운로드 API 모의 구현

---

## 7. 백엔드 개발 태스크 체크리스트 (Backend Implementation Checklist)
AI 에이전트 및 백엔드 개발자는 다음 설계 및 구현 단계에 따라 백엔드 아키텍처를 구축해 주시기 바랍니다.

- [x] **데이터 파이프라인 & 스케줄러 설계 및 구현**
  - [x] Supabase(PostgreSQL) 및 SQLite 하이브리드 관계형 데이터베이스 스키마 설계 완료
  - [x] Python 크롤러 모듈 및 API 연동 스케줄러 구현 (Docker 없이 로컬에서 경량 구동 가능한 APScheduler 활용)
  - [x] MOCK 친환경 조달 상품 및 품목별 탄소 지표 데이터를 데이터베이스 테이블에 마이그레이션 및 자동 시딩
- [x] **AI 인증 자동 검증 엔진 API 개발**
  - [x] Clova OCR / OpenAI API 연동 대신 피드백을 반영한 모의(Mock) 검증 및 룰 기반 자동 매핑/검증 API 구축
- [x] **B2B 결재 워크플로우 & 상태 관리 API 구현**
  - [x] JWT 기반 사용자 역할군(실무자/관리자) 인증 및 기안 상신, 관리자 승인/반려(반려 사유 포함) API 구현 완료
  - [x] 최종 B2B 결제 완료(법인카드, 세금계산서, 외상) 처리 후 데이터베이스 트랜잭션 반영
  - [x] 거래 명세서 및 탄소 감축 증빙 서식 데이터 연동 및 조회 API 구현 완료
- [x] **Scope 3 탄소 배출량 연산 엔진 및 TCFD API**
  - [x] 수량 ↔️ 탄소 배출량 양방향 산출 및 Carbon Credit(BC) 적립 연산 엔진 구현 완료
  - [x] TCFD 공시 요구사항에 맞춘 월별 탄소 감축 통계 집계 API 고도화 완료
  - [x] 분석 기간별 누적 성과 데이터를 서버사이드에서 CSV 파일로 가공 및 스트리밍 다운로드하는 API 구현 완료

