import os
from pathlib import Path

import requests


DEFAULT_DOCUMENT_PARSE_URL = "https://api.upstage.ai/v1/document-digitization"


def parse_document(pdf_path, api_key=None, api_url=None, post=requests.post):
    """인증서 PDF를 Upstage Document Parse Markdown으로 변환합니다."""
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
