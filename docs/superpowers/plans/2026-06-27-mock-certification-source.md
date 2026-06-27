# Mock 인증 데이터 강제 모드 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 환경설정으로 KEITI API 호출을 생략하고 Mock 인증 데이터 20건을 즉시 Supabase에 적재한다.

**Architecture:** `collect_from_keiti()`가 인자 또는 `CERTIFICATION_DATA_SOURCE` 환경변수에서 데이터 소스를 결정한다. `mock`은 즉시 Mock 적재, `api`는 기존 API 수집 및 실패 fallback 흐름을 사용하며 그 외 값은 명확한 오류로 거부한다.

**Tech Stack:** Python 3.14, unittest, python-dotenv, SQLAlchemy, PostgreSQL/Supabase

---

### Task 1: Mock 데이터 소스 분기와 환경설정

**Files:**
- Modify: `backend/tests/test_collect_keiti_fallback.py`
- Modify: `backend/app/certification/collect_keiti.py`
- Modify: `backend/.env.example`
- Modify: `backend/.env`

- [x] **Step 1: Mock 강제 모드 실패 테스트 작성**

`CollectKeitiTest`에 API 호출 여부까지 확인하는 테스트를 추가한다.

```python
def test_seeds_mock_without_api_call_when_data_source_is_mock(self):
    calls = []

    result = collect_from_keiti(
        api_key="sample-api-key",
        data_source="mock",
        fetch_items=lambda **_: self.fail("Mock 모드에서는 API를 호출하면 안 됩니다."),
        seed_mock=lambda: calls.append("seeded"),
    )

    self.assertEqual(["seeded"], calls)
    self.assertEqual("mock", result["source"])
    self.assertIn("강제", result["message"])

def test_rejects_unsupported_data_source(self):
    with self.assertRaisesRegex(ValueError, "지원하지 않는 인증 데이터 소스"):
        collect_from_keiti(data_source="unknown")
```

- [x] **Step 2: 새 테스트가 실패하는지 확인**

Run: `python -m unittest backend.tests.test_collect_keiti_fallback -v`

Expected: `collect_from_keiti()`가 `data_source` 인자를 지원하지 않아 `TypeError`로 실패한다.

- [x] **Step 3: 최소 분기 로직 구현**

`collect_from_keiti()`에 데이터 소스 입력과 검증을 추가한다.

```python
def collect_from_keiti(
    api_key: str | None = None,
    data_source: str | None = None,
    fetch_items=fetch_keiti_items,
    upsert_rows=upsert_certifications,
    seed_mock=seed_mock_certifications,
) -> dict:
    data_source = (data_source or os.getenv("CERTIFICATION_DATA_SOURCE", "api")).strip().lower()

    if data_source not in {"api", "mock"}:
        raise ValueError(f"지원하지 않는 인증 데이터 소스입니다: {data_source}")

    if data_source == "mock":
        seed_mock()
        return {
            "source": "mock",
            "count": 20,
            "message": "Mock 강제 모드로 인증 데이터 20건을 적재했습니다.",
        }

    api_key = api_key if api_key is not None else os.getenv("DATA_GO_KR_API_KEY")
```

기존 API 키 누락 및 API 실패 fallback 로직은 위 분기 다음에 그대로 유지한다.

- [x] **Step 4: 환경설정 예시와 로컬 설정 추가**

`backend/.env.example`의 KEITI 설정 영역에 다음 내용을 추가한다.

```dotenv
# mock: API 호출 없이 샘플 20건 적재, api: KEITI API 호출 후 실패 시 Mock 대체
CERTIFICATION_DATA_SOURCE=mock
```

버전 관리에서 제외된 `backend/.env`에도 `CERTIFICATION_DATA_SOURCE=mock`을 설정하여 현재 로컬 실행이 즉시 Mock 모드를 사용하게 한다.

- [x] **Step 5: 수집기 단위 테스트 실행**

Run: `python -m unittest backend.tests.test_collect_keiti_fallback -v`

Expected: 수집기 테스트 8건이 모두 `OK`로 통과한다.

- [x] **Step 6: 전체 백엔드 테스트 실행**

Run: `python -m unittest discover -s backend/tests -v`

Expected: 기존 테스트와 신규 테스트가 모두 `OK`로 통과한다.

- [x] **Step 7: Mock 적재 명령 실행**

Run from `backend`: `python -m app.certification.collect_keiti`

Expected console output:

```text
Mock 인증 데이터 20건을 적재했습니다.
Mock 강제 모드로 인증 데이터 20건을 적재했습니다.
```

- [x] **Step 8: 구현 변경 커밋**

```bash
git add backend/tests/test_collect_keiti_fallback.py backend/app/certification/collect_keiti.py backend/.env.example docs/superpowers/plans/2026-06-27-mock-certification-source.md
git commit -m "feat: Mock 인증 데이터 강제 모드 추가"
```
