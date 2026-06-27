# Supabase 인증정보 교차 검증 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upstage가 추출한 인증서 JSON을 Supabase 기준정보와 비교하여 이상징후 판정 결과를 반환한다.

**Architecture:** Supabase 조회를 `registry.py`로 격리하고 `verification_pipeline.py`가 기존 추출기와 순수 검증 함수를 연결한다. 단위 테스트는 가짜 세션과 가짜 함수를 사용하며, 실제 Supabase 및 Upstage 호출은 명시적 플래그가 있는 통합 테스트에서만 수행한다.

**Tech Stack:** Python 3.14, SQLAlchemy 2, PostgreSQL/Supabase, Pydantic v2, unittest

---

### Task 1: 실제 인증서 기준정보 추가

**Files:**
- Modify: `backend/app/certification/seed_mock.py`
- Modify: `backend/tests/test_certification_mock_seed_contract.py`

- [x] **Step 1: EL13982 기준정보 실패 테스트 작성**

```python
def test_contains_real_environment_label_sample(self):
    row = next(
        (item for item in MOCK_CERTIFICATIONS if item["cert_number"] == "EL13982"),
        None,
    )
    self.assertEqual(
        {
            "cert_number": "EL13982",
            "issuer": "한국환경산업기술원",
            "cert_type": "환경표지",
            "valid_from": "2024-06-30",
            "valid_until": "2027-06-29",
            "product_name": "화장지",
            "status": "VALID",
        },
        row,
    )
```

- [x] **Step 2: 테스트가 EL13982 부재로 실패하는지 확인**

Run: `python -m unittest backend.tests.test_certification_mock_seed_contract -v`

Expected: `test_contains_real_environment_label_sample` FAIL

- [x] **Step 3: Mock 기준정보에 EL13982 추가**

```python
{
    "cert_number": "EL13982",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_from": "2024-06-30",
    "valid_until": "2027-06-29",
    "product_name": "화장지",
    "status": "VALID",
},
```

- [x] **Step 4: Mock 계약 테스트 통과 확인**

Run: `python -m unittest backend.tests.test_certification_mock_seed_contract -v`

Expected: 3 tests, `OK`

- [x] **Step 5: 첫 번째 중간 커밋**

```bash
git add backend/app/certification/seed_mock.py backend/tests/test_certification_mock_seed_contract.py
git commit -m "feat: 실제 환경표지 인증 기준정보 추가"
```

### Task 2: Supabase 인증 기준정보 조회 저장소

**Files:**
- Create: `backend/app/certification/registry.py`
- Create: `backend/tests/test_certification_registry.py`

- [x] **Step 1: 저장소 실패 테스트 작성**

```python
import sys
import unittest
from datetime import date
from pathlib import Path

from sqlalchemy.exc import SQLAlchemyError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.registry import RegistryLookupError, find_registry_certificate


class FakeResult:
    def __init__(self, row):
        self.row = row

    def mappings(self):
        return self

    def first(self):
        return self.row


class FakeSession:
    def __init__(self, row=None, error=None):
        self.row = row
        self.error = error

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def execute(self, statement, params):
        if self.error:
            raise self.error
        return FakeResult(self.row)


class CertificationRegistryTest(unittest.TestCase):
    def test_returns_registry_row_with_iso_dates(self):
        row = {
            "cert_number": "EL13982",
            "issuer": "한국환경산업기술원",
            "cert_type": "환경표지",
            "valid_from": date(2024, 6, 30),
            "valid_until": date(2027, 6, 29),
            "product_name": "화장지",
            "status": "VALID",
        }
        result = find_registry_certificate(
            "EL13982",
            session_factory=lambda: FakeSession(row=row),
        )
        self.assertEqual("2024-06-30", result["valid_from"])
        self.assertEqual("2027-06-29", result["valid_until"])

    def test_returns_none_when_registration_is_missing(self):
        result = find_registry_certificate(
            "EL00000",
            session_factory=lambda: FakeSession(row=None),
        )
        self.assertIsNone(result)

    def test_distinguishes_database_failure_from_missing_registration(self):
        with self.assertRaisesRegex(RegistryLookupError, "인증 기준정보 조회 실패"):
            find_registry_certificate(
                "EL13982",
                session_factory=lambda: FakeSession(error=SQLAlchemyError("DB down")),
            )
```

- [x] **Step 2: 저장소 모듈 부재로 실패하는지 확인**

Run: `python -m unittest backend.tests.test_certification_registry -v`

Expected: `ModuleNotFoundError: No module named 'app.certification.registry'`

- [x] **Step 3: 최소 저장소 구현 작성**

```python
from datetime import date, datetime

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError


class RegistryLookupError(RuntimeError):
    pass


SELECT_CERTIFICATION = text("""
    SELECT cert_number, issuer, cert_type, valid_from, valid_until, product_name, status
    FROM certifications
    WHERE cert_number = :cert_number
""")


def _serialize_value(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


def find_registry_certificate(cert_number, session_factory=None):
    if session_factory is None:
        from app.certification.db import SessionLocal

        session_factory = SessionLocal

    try:
        with session_factory() as session:
            row = session.execute(
                SELECT_CERTIFICATION,
                {"cert_number": cert_number},
            ).mappings().first()
    except SQLAlchemyError as exc:
        raise RegistryLookupError("Supabase 인증 기준정보 조회 실패") from exc

    if row is None:
        return None
    return {key: _serialize_value(value) for key, value in dict(row).items()}
```

- [x] **Step 4: 저장소 테스트 통과 확인**

Run: `python -m unittest backend.tests.test_certification_registry -v`

Expected: 3 tests, `OK`

- [x] **Step 5: 두 번째 중간 커밋**

```bash
git add backend/app/certification/registry.py backend/tests/test_certification_registry.py
git commit -m "feat: Supabase 인증 기준정보 조회 추가"
```

### Task 3: 추출 및 검증 파이프라인 연결

**Files:**
- Create: `backend/app/certification/verification_pipeline.py`
- Create: `backend/tests/test_certification_verification_pipeline.py`

- [x] **Step 1: 파이프라인 실패 테스트 작성**

```python
import sys
import unittest
from datetime import date
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.verification_pipeline import verify_pdf_certificate


EXTRACTED = {
    "cert_number": "EL13982",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_from": "2024-06-30",
    "valid_until": "2027-06-29",
    "product_name": "화장지",
}
REGISTRY = {**EXTRACTED, "status": "VALID"}


class CertificationVerificationPipelineTest(unittest.TestCase):
    def test_returns_normal_when_registry_matches(self):
        result = verify_pdf_certificate(
            "certificate.pdf",
            extractor=lambda _: EXTRACTED,
            registry_loader=lambda _: REGISTRY,
            today=date(2026, 6, 27),
        )
        self.assertEqual("정상", result["validation"]["result"])
        self.assertEqual(REGISTRY, result["registry"])

    def test_returns_missing_registration_when_registry_is_none(self):
        result = verify_pdf_certificate(
            "certificate.pdf",
            extractor=lambda _: EXTRACTED,
            registry_loader=lambda _: None,
            today=date(2026, 6, 27),
        )
        self.assertEqual("등록정보 없음", result["validation"]["result"])

    def test_returns_issuer_mismatch(self):
        mismatched = dict(EXTRACTED, issuer="다른 인증기관")
        result = verify_pdf_certificate(
            "certificate.pdf",
            extractor=lambda _: mismatched,
            registry_loader=lambda _: REGISTRY,
            today=date(2026, 6, 27),
        )
        self.assertEqual("기관 불일치", result["validation"]["result"])
```

- [x] **Step 2: 파이프라인 모듈 부재로 실패하는지 확인**

Run: `python -m unittest backend.tests.test_certification_verification_pipeline -v`

Expected: `ModuleNotFoundError: No module named 'app.certification.verification_pipeline'`

- [x] **Step 3: 최소 파이프라인 구현 작성**

```python
from app.certification.extract import extract
from app.certification.registry import find_registry_certificate
from app.certification_harness import validate_extracted_certificate


def verify_pdf_certificate(
    pdf_path,
    extractor=None,
    registry_loader=None,
    validator=None,
    today=None,
):
    extractor = extractor or extract
    registry_loader = registry_loader or find_registry_certificate
    validator = validator or validate_extracted_certificate

    extracted = extractor(pdf_path)
    registry = registry_loader(extracted["cert_number"])
    validation = validator(extracted, registry, today=today)
    return {
        "extracted": extracted,
        "registry": registry,
        "validation": validation,
    }
```

- [x] **Step 4: 파이프라인 및 전체 단위 테스트 통과 확인**

Run: `python -m unittest backend.tests.test_certification_verification_pipeline -v`

Expected: 3 tests, `OK`

Run: `python -m unittest discover -s backend/tests -v`

Expected: 기존 테스트와 신규 테스트 모두 `OK`, 실제 통합 테스트는 설정이 없으면 `skipped`

- [x] **Step 5: 세 번째 중간 커밋**

```bash
git add backend/app/certification/verification_pipeline.py backend/tests/test_certification_verification_pipeline.py
git commit -m "feat: 인증서 추출 및 기준정보 검증 연결"
```

### Task 4: 실제 Supabase 및 전체 End-to-End 검증

**Files:**
- Modify: `backend/.env.example`
- Create: `backend/tests/test_supabase_registry_integration.py`
- Create: `backend/tests/test_certification_e2e.py`
- Modify: `docs/superpowers/plans/2026-06-27-supabase-certification-validation.md`

- [x] **Step 1: 선택 통합 테스트 작성**

```python
import os
import sys
import unittest
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from app.certification.registry import find_registry_certificate
from app.certification.seed_mock import seed_mock_certifications

RUN_INTEGRATION = (
    os.getenv("RUN_SUPABASE_INTEGRATION") == "1"
    and bool(os.getenv("DATABASE_URL"))
)


@unittest.skipUnless(RUN_INTEGRATION, "Supabase 통합 테스트 설정이 없어 건너뜁니다.")
class SupabaseRegistryIntegrationTest(unittest.TestCase):
    def test_seeds_and_reads_real_certificate_registry(self):
        seed_mock_certifications()
        row = find_registry_certificate("EL13982")
        self.assertEqual("화장지", row["product_name"])
        self.assertEqual("VALID", row["status"])


if __name__ == "__main__":
    unittest.main()
```

```python
import os
import sys
import unittest
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from app.certification.seed_mock import seed_mock_certifications
from app.certification.verification_pipeline import verify_pdf_certificate

PDF_PATH = ROOT_DIR / "tmp" / "pdfs" / "environment_label_cert_13982.pdf"
RUN_E2E = (
    os.getenv("RUN_CERTIFICATION_E2E") == "1"
    and bool(os.getenv("UPSTAGE_API_KEY"))
    and bool(os.getenv("DATABASE_URL"))
    and PDF_PATH.exists()
)


@unittest.skipUnless(RUN_E2E, "인증 검증 End-to-End 설정이 없어 건너뜁니다.")
class CertificationEndToEndTest(unittest.TestCase):
    def test_real_pdf_is_validated_as_normal(self):
        seed_mock_certifications()
        result = verify_pdf_certificate(
            str(PDF_PATH),
            today=date(2026, 6, 27),
        )
        self.assertEqual("정상", result["validation"]["result"])


if __name__ == "__main__":
    unittest.main()
```

- [x] **Step 2: 키와 플래그 없이 통합 테스트가 건너뛰는지 확인**

Run: `python -m unittest backend.tests.test_supabase_registry_integration backend.tests.test_certification_e2e -v`

Expected: 2 tests, `OK (skipped=2)`

- [x] **Step 3: 환경설정 예시에 실행 플래그 추가**

```dotenv
# 실제 Supabase 기준정보 적재·조회 테스트
RUN_SUPABASE_INTEGRATION=0

# 실제 PDF → Upstage → Supabase 판정 전체 테스트
RUN_CERTIFICATION_E2E=0
```

- [x] **Step 4: 실제 Supabase 및 End-to-End 테스트 실행**

Run with process flags set to `1`:

```powershell
$env:RUN_SUPABASE_INTEGRATION='1'
$env:RUN_CERTIFICATION_E2E='1'
python -m unittest backend.tests.test_supabase_registry_integration backend.tests.test_certification_e2e -v
```

Expected: 2 tests, `OK`

- [x] **Step 5: 전체 검증 및 네 번째 중간 커밋**

Run: `python -m unittest discover -s backend/tests -v`

Run: `python -m py_compile backend/app/certification/registry.py backend/app/certification/verification_pipeline.py`

Expected: 전체 단위 테스트 `OK`, 선택 통합 테스트는 기본 설정에서 `skipped`

```bash
git add backend/.env.example backend/tests/test_supabase_registry_integration.py backend/tests/test_certification_e2e.py docs/superpowers/plans/2026-06-27-supabase-certification-validation.md
git commit -m "feat: Supabase 인증 검증 통합 테스트 추가"
```
