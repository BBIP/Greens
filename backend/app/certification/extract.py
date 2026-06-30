from __future__ import annotations
import json
import re
from datetime import datetime
from pathlib import Path

import fitz

from app.certification.schemas import CertificateExtractedData
from app.certification.upstage_document import parse_document
from app.certification.upstage_llm import parse_certificate_markdown


TYPE_MAP = {
    "Environmental Label": "환경표지",
    "환경표지": "환경표지",
    "GR": "GR",
    "우수재활용": "GR",
}

ISSUER_MAP = {
    "Korea Environmental Industry & Technology Institute": "한국환경산업기술원",
    "한국환경산업기술원": "한국환경산업기술원",
}

PRODUCT_MAP = {
    "Recycled Copy Paper": "재생 복사용지",
    "재생 복사용지": "재생 복사용지",
}


def read_pdf_text(pdf_path: str) -> str:
    path = Path(pdf_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    doc = fitz.open(pdf_path)
    texts = []

    for page in doc:
        texts.append(page.get_text())

    doc.close()

    return "\n".join(texts).strip()


def normalize_date(value: str | None) -> str | None:
    if not value:
        return None

    value = value.strip()

    patterns = [
        ("%Y-%m-%d", r"\d{4}-\d{1,2}-\d{1,2}"),
        ("%Y.%m.%d", r"\d{4}\.\d{1,2}\.\d{1,2}"),
        ("%Y년 %m월 %d일", r"\d{4}년\s*\d{1,2}월\s*\d{1,2}일"),
        ("%y.%m.%d", r"\d{2}\.\d{1,2}\.\d{1,2}"),
    ]

    for fmt, pattern in patterns:
        match = re.search(pattern, value)
        if match:
            try:
                parsed = datetime.strptime(match.group(), fmt)
                return parsed.strftime("%Y-%m-%d")
            except ValueError:
                continue

    return None


def find_value(text: str, key: str) -> str | None:
    pattern = rf"{key}\s*[:：]\s*(.+)"
    match = re.search(pattern, text)

    if not match:
        return None

    return match.group(1).strip()


def normalize_cert_type(value: str | None) -> str | None:
    if not value:
        return None

    value = value.strip()
    return TYPE_MAP.get(value, value)


def normalize_issuer(value: str | None) -> str | None:
    if not value:
        return None

    value = value.strip()
    return ISSUER_MAP.get(value, value)


def normalize_product_name(value: str | None) -> str | None:
    if not value:
        return None

    value = value.strip()
    return PRODUCT_MAP.get(value, value)


def extract_with_rules(text: str) -> dict:
    cert_number = find_value(text, "cert_number")
    issuer = normalize_issuer(find_value(text, "issuer"))
    cert_type = normalize_cert_type(find_value(text, "cert_type"))
    valid_from = normalize_date(find_value(text, "valid_from"))
    valid_until = normalize_date(find_value(text, "valid_until"))
    product_name = normalize_product_name(find_value(text, "product_name"))

    data = {
        "cert_number": cert_number,
        "issuer": issuer,
        "cert_type": cert_type,
        "valid_from": valid_from,
        "valid_until": valid_until,
        "product_name": product_name,
    }

    validated = CertificateExtractedData(**data)
    return validated.model_dump()


def extract(pdf_path: str, document_parser=None, llm_parser=None) -> dict:
    """PDF를 Document Parse와 Solar Pro3 순서로 처리합니다."""
    document_parser = document_parser or parse_document
    llm_parser = llm_parser or parse_certificate_markdown
    markdown = document_parser(pdf_path)
    return llm_parser(markdown)


if __name__ == "__main__":
    result = extract("samples/sample_cert.pdf")
    print(json.dumps(result, ensure_ascii=False, indent=2))
