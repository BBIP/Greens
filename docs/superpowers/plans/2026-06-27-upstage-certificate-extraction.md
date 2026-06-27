# Upstage 인증서 추출 파이프라인 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 인증서 PDF를 Upstage Document Parse와 Solar Pro2 JSON Schema로 처리하여 고정된 6개 필드 JSON을 반환한다.

**Architecture:** 외부 API 경계를 Document Parse 어댑터와 Solar 파서로 분리하고 `extract()`가 두 단계를 연결한다. 모든 단위 테스트는 가짜 HTTP 응답과 가짜 LLM 클라이언트를 주입하여 API 키와 네트워크 없이 실행한다.

**Tech Stack:** Python 3.14, requests, OpenAI Python SDK의 Upstage 호환 클라이언트, Pydantic v2, unittest

---

### Task 1: Upstage Document Parse 어댑터

**Files:**
- Create: `backend/app/certification/upstage_document.py`
- Create: `backend/tests/test_upstage_document.py`

- [ ] **Step 1: Document Parse 실패 테스트 작성**

```python
import sys
import tempfile
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.upstage_document import parse_document


class FakeResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"content": {"markdown": "# 환경표지 인증서\n제 13982 호"}}


class UpstageDocumentTest(unittest.TestCase):
    def test_extracts_markdown_without_environment_api_key(self):
        captured = {}

        def fake_post(url, **kwargs):
            captured.update({"url": url, **kwargs})
            return FakeResponse()

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "certificate.pdf"
            pdf_path.write_bytes(b"%PDF-test")
            result = parse_document(
                str(pdf_path),
                api_key="test-key",
                post=fake_post,
            )

        self.assertIn("제 13982 호", result)
        self.assertEqual("Bearer test-key", captured["headers"]["Authorization"])
        self.assertEqual("document-parse", captured["data"]["model"])
        self.assertEqual("force", captured["data"]["ocr"])

    def test_rejects_empty_markdown(self):
        class EmptyResponse(FakeResponse):
            def json(self):
                return {"content": {"markdown": ""}}

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "certificate.pdf"
            pdf_path.write_bytes(b"%PDF-test")
            with self.assertRaisesRegex(ValueError, "Markdown 결과가 비어"):
                parse_document(
                    str(pdf_path),
                    api_key="test-key",
                    post=lambda *args, **kwargs: EmptyResponse(),
                )

    def test_labels_document_parse_http_failure(self):
        import requests

        class ErrorResponse(FakeResponse):
            status_code = 502

            def raise_for_status(self):
                raise requests.HTTPError("Bad Gateway")

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "certificate.pdf"
            pdf_path.write_bytes(b"%PDF-test")
            with self.assertRaisesRegex(RuntimeError, "Document Parse 호출 실패.*502"):
                parse_document(
                    str(pdf_path),
                    api_key="test-key",
                    post=lambda *args, **kwargs: ErrorResponse(),
                )
```

- [ ] **Step 2: 테스트가 모듈 부재로 실패하는지 확인**

Run: `python -m unittest backend.tests.test_upstage_document -v`

Expected: `ModuleNotFoundError: No module named 'app.certification.upstage_document'`

- [ ] **Step 3: 최소 Document Parse 구현 작성**

```python
import os
from pathlib import Path

import requests


DEFAULT_DOCUMENT_PARSE_URL = "https://api.upstage.ai/v1/document-digitization"


def parse_document(pdf_path, api_key=None, api_url=None, post=requests.post):
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"인증서 PDF를 찾을 수 없습니다: {pdf_path}")

    api_key = api_key or os.getenv("UPSTAGE_API_KEY")
    if not api_key:
        raise ValueError("UPSTAGE_API_KEY 환경변수가 필요합니다.")

    api_url = api_url or os.getenv("UPSTAGE_DOCUMENT_PARSE_URL", DEFAULT_DOCUMENT_PARSE_URL)
    response = None
    try:
        with path.open("rb") as document:
            response = post(
                api_url,
                headers={"Authorization": f"Bearer {api_key}"},
                files={"document": (path.name, document, "application/pdf")},
                data={
                    "model": "document-parse",
                    "ocr": "force",
                    "output_formats": "['markdown']",
                },
                timeout=120,
            )
        response.raise_for_status()
    except requests.RequestException as exc:
        status = getattr(response, "status_code", "알 수 없음")
        raise RuntimeError(f"Upstage Document Parse 호출 실패: HTTP {status}") from exc

    markdown = response.json().get("content", {}).get("markdown", "").strip()
    if not markdown:
        raise ValueError("Upstage Document Parse의 Markdown 결과가 비어 있습니다.")
    return markdown
```

- [ ] **Step 4: Document Parse 테스트 통과 확인**

Run: `python -m unittest backend.tests.test_upstage_document -v`

Expected: 3 tests, `OK`

- [ ] **Step 5: 첫 번째 중간 커밋**

```bash
git add backend/app/certification/upstage_document.py backend/tests/test_upstage_document.py
git commit -m "feat: Upstage Document Parse 어댑터 추가"
```

### Task 2: Solar Pro2 JSON Schema 파서

**Files:**
- Create: `backend/app/certification/upstage_llm.py`
- Create: `backend/tests/test_upstage_llm.py`

- [ ] **Step 1: Solar JSON 파서 실패 테스트 작성**

```python
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.upstage_llm import parse_certificate_markdown


EXPECTED = {
    "cert_number": "EL13982",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_from": "2024-06-30",
    "valid_until": "2027-06-29",
    "product_name": "화장지",
}


class FakeCompletions:
    def __init__(self):
        self.last_kwargs = None

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        content = __import__("json").dumps(EXPECTED, ensure_ascii=False)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
        )


class FakeClient:
    def __init__(self):
        self.chat = SimpleNamespace(completions=FakeCompletions())


class UpstageLlmTest(unittest.TestCase):
    def test_requests_json_schema_and_parses_without_api_key(self):
        client = FakeClient()
        result = parse_certificate_markdown(
            "# 환경표지 인증서\n제 13982 호",
            client=client,
        )
        self.assertEqual(EXPECTED, result)
        self.assertEqual(
            "json_schema",
            client.chat.completions.last_kwargs["response_format"]["type"],
        )

    def test_rejects_invalid_date_from_solar(self):
        invalid = dict(EXPECTED, valid_until="2027년 6월 29일")

        class InvalidCompletions:
            def create(self, **kwargs):
                content = __import__("json").dumps(invalid, ensure_ascii=False)
                return SimpleNamespace(
                    choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
                )

        client = FakeClient()
        client.chat.completions = InvalidCompletions()
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            parse_certificate_markdown("인증서", client=client)

    def test_rejects_invalid_json(self):
        client = FakeClient()
        client.chat.completions.create = lambda **kwargs: SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="JSON 아님"))]
        )
        with self.assertRaises(__import__("json").JSONDecodeError):
            parse_certificate_markdown("인증서", client=client)

    def test_labels_solar_call_failure(self):
        client = FakeClient()
        client.chat.completions.create = lambda **kwargs: (_ for _ in ()).throw(
            RuntimeError("connection failed")
        )
        with self.assertRaisesRegex(RuntimeError, "Solar Pro2 호출 실패"):
            parse_certificate_markdown("인증서", client=client)
```

- [ ] **Step 2: 테스트가 모듈 부재로 실패하는지 확인**

Run: `python -m unittest backend.tests.test_upstage_llm -v`

Expected: `ModuleNotFoundError: No module named 'app.certification.upstage_llm'`

- [ ] **Step 3: 최소 Solar Pro2 JSON Schema 파서 구현 작성**

```python
import json
import os
from openai import OpenAI

from app.certification.schemas import CertificateExtractedData


DEFAULT_UPSTAGE_BASE_URL = "https://api.upstage.ai/v1"
DEFAULT_SOLAR_MODEL = "solar-pro2"

CERTIFICATE_RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "certificate_extracted_data",
        "schema": {
            "type": "object",
            "properties": {
                "cert_number": {"type": "string"},
                "issuer": {"type": "string"},
                "cert_type": {"type": "string"},
                "valid_from": {"type": "string"},
                "valid_until": {"type": "string"},
                "product_name": {"type": "string"},
            },
            "required": [
                "cert_number",
                "issuer",
                "cert_type",
                "valid_from",
                "valid_until",
                "product_name",
            ],
            "additionalProperties": False,
        },
    },
}

SYSTEM_PROMPT = """환경표지 인증서에서 다음 6개 필드를 추출하세요.
cert_number, issuer, cert_type, valid_from, valid_until, product_name.
JSON 객체만 반환하세요. 날짜는 반드시 YYYY-MM-DD 형식이어야 합니다.
환경표지 번호 '제 13982 호'는 'EL13982'로 변환하세요.
대상제품 'EL321. 화장지'에서는 인증기준 코드를 제거하고 '화장지'만 반환하세요.
별첨 상표명이 여러 개여도 product_name은 첫 페이지의 대상제품명을 사용하세요."""


def parse_certificate_markdown(markdown, api_key=None, model=None, client=None):
    if not markdown or not markdown.strip():
        raise ValueError("Solar Pro2에 전달할 인증서 내용이 비어 있습니다.")

    if client is None:
        api_key = api_key or os.getenv("UPSTAGE_API_KEY")
        if not api_key:
            raise ValueError("UPSTAGE_API_KEY 환경변수가 필요합니다.")
        client = OpenAI(
            api_key=api_key,
            base_url=os.getenv("UPSTAGE_BASE_URL", DEFAULT_UPSTAGE_BASE_URL),
        )

    try:
        response = client.chat.completions.create(
            model=model or os.getenv("UPSTAGE_LLM_MODEL", DEFAULT_SOLAR_MODEL),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": markdown},
            ],
            temperature=0,
            stream=False,
            response_format=CERTIFICATE_RESPONSE_FORMAT,
        )
    except Exception as exc:
        raise RuntimeError("Upstage Solar Pro2 호출 실패") from exc
    content = response.choices[0].message.content
    if not content:
        raise ValueError("Solar Pro2 응답이 비어 있습니다.")

    data = json.loads(content)
    return CertificateExtractedData(**data).model_dump()
```

- [ ] **Step 4: Solar 파서 테스트 통과 확인**

Run: `python -m unittest backend.tests.test_upstage_llm -v`

Expected: 4 tests, `OK`

- [ ] **Step 5: 두 번째 중간 커밋**

```bash
git add backend/app/certification/upstage_llm.py backend/tests/test_upstage_llm.py
git commit -m "feat: Solar Pro2 인증서 JSON 파서 추가"
```

### Task 3: End-to-End 추출 오케스트레이션

**Files:**
- Modify: `backend/app/certification/extract.py`
- Create: `backend/tests/test_upstage_extract_pipeline.py`

- [ ] **Step 1: API 키 없는 파이프라인 실패 테스트 작성**

```python
import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.extract import extract


EXPECTED = {
    "cert_number": "EL13982",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_from": "2024-06-30",
    "valid_until": "2027-06-29",
    "product_name": "화장지",
}


class UpstageExtractPipelineTest(unittest.TestCase):
    def test_connects_document_parse_to_solar_without_api_key(self):
        calls = []

        def fake_document_parser(pdf_path):
            calls.append(("document", pdf_path))
            return "# 환경표지 인증서\n제 13982 호"

        def fake_llm_parser(markdown):
            calls.append(("llm", markdown))
            return EXPECTED

        result = extract(
            "certificate.pdf",
            document_parser=fake_document_parser,
            llm_parser=fake_llm_parser,
        )

        self.assertEqual(EXPECTED, result)
        self.assertEqual("document", calls[0][0])
        self.assertEqual("llm", calls[1][0])
```

- [ ] **Step 2: 새 인자를 지원하지 않아 실패하는지 확인**

Run: `python -m unittest backend.tests.test_upstage_extract_pipeline -v`

Expected: `TypeError: extract() got an unexpected keyword argument 'document_parser'`

- [ ] **Step 3: `extract()`를 Upstage 파이프라인으로 연결**

`extract_with_rules()`는 기존 하네스 호환을 위해 유지하고 `extract()`만 교체한다.

```python
from app.certification.upstage_document import parse_document
from app.certification.upstage_llm import parse_certificate_markdown


def extract(pdf_path, document_parser=None, llm_parser=None):
    document_parser = document_parser or parse_document
    llm_parser = llm_parser or parse_certificate_markdown
    markdown = document_parser(pdf_path)
    return llm_parser(markdown)
```

- [ ] **Step 4: 파이프라인과 전체 테스트 통과 확인**

Run: `python -m unittest backend.tests.test_upstage_extract_pipeline -v`

Expected: 1 test, `OK`

Run: `python -m unittest discover -s backend/tests -v`

Expected: 기존 테스트와 신규 테스트가 모두 `OK`

- [ ] **Step 5: 세 번째 중간 커밋**

```bash
git add backend/app/certification/extract.py backend/tests/test_upstage_extract_pipeline.py
git commit -m "feat: Upstage 인증서 추출 파이프라인 연결"
```

### Task 4: 환경설정과 선택 통합 테스트

**Files:**
- Modify: `backend/.env.example`
- Create: `backend/tests/test_upstage_integration.py`
- Modify: `docs/superpowers/plans/2026-06-27-upstage-certificate-extraction.md`

- [ ] **Step 1: 명시적으로 활성화할 때만 실행되는 통합 테스트 작성**

```python
import os
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.extract import extract


PDF_PATH = ROOT_DIR / "tmp" / "pdfs" / "environment_label_cert_13982.pdf"
RUN_INTEGRATION = (
    os.getenv("RUN_UPSTAGE_INTEGRATION") == "1"
    and bool(os.getenv("UPSTAGE_API_KEY"))
    and PDF_PATH.exists()
)


@unittest.skipUnless(RUN_INTEGRATION, "Upstage 통합 테스트 설정이 없어 건너뜁니다.")
class UpstageIntegrationTest(unittest.TestCase):
    def test_extracts_real_environment_label_certificate(self):
        self.assertEqual(
            {
                "cert_number": "EL13982",
                "issuer": "한국환경산업기술원",
                "cert_type": "환경표지",
                "valid_from": "2024-06-30",
                "valid_until": "2027-06-29",
                "product_name": "화장지",
            },
            extract(str(PDF_PATH)),
        )
```

- [ ] **Step 2: 통합 테스트가 키 없이 건너뛰는지 확인**

Run: `python -m unittest backend.tests.test_upstage_integration -v`

Expected: 1 test, `skipped`, 전체 명령은 `OK`

- [ ] **Step 3: 환경설정 예시를 Upstage 기준으로 변경**

```dotenv
# Upstage Document Parse 및 Solar Pro2
UPSTAGE_API_KEY=your-upstage-api-key
UPSTAGE_DOCUMENT_PARSE_URL=https://api.upstage.ai/v1/document-digitization
UPSTAGE_BASE_URL=https://api.upstage.ai/v1
UPSTAGE_LLM_MODEL=solar-pro2

# 실제 API 통합 테스트를 명시적으로 실행할 때만 1로 설정
RUN_UPSTAGE_INTEGRATION=0
```

사용하지 않는 Clova OCR 및 OpenAI 키 예시는 제거한다. 실제 `.env`의 사용자 비밀값은 변경하지 않는다.

- [ ] **Step 4: 전체 검증 실행**

Run: `python -m unittest discover -s backend/tests -v`

Expected: 모든 단위 테스트가 통과하고 Upstage 통합 테스트 1건만 `skipped`

Run: `python -m py_compile backend/app/certification/upstage_document.py backend/app/certification/upstage_llm.py backend/app/certification/extract.py`

Expected: 출력 없이 종료 코드 0

- [ ] **Step 5: 계획 체크리스트 완료 처리 및 네 번째 중간 커밋**

```bash
git add backend/.env.example backend/tests/test_upstage_integration.py docs/superpowers/plans/2026-06-27-upstage-certificate-extraction.md
git commit -m "feat: Upstage 인증서 추출 테스트 환경 정리"
```
