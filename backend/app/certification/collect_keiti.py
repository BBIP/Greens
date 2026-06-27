import json
import os
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta

from app.certification.seed_mock import seed_mock_certifications

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    load_dotenv = None

if load_dotenv:
    load_dotenv()


DEFAULT_API_URL = "https://apis.data.go.kr/B553748/CertImgListService/getServiceList"
DEFAULT_NUM_OF_ROWS = 100
ISSUER = "한국환경산업기술원"
CERT_TYPE = "환경표지"


def _add_years(value: date, years: int) -> date:
    # 2월 29일은 목표 연도에 같은 날짜가 없으므로 3월 1일로 옮긴 뒤 하루를 뺍니다.
    try:
        return date(value.year + years, value.month, value.day)
    except ValueError:
        return date(value.year + years, value.month + 1, 1)


def calculate_valid_until(valid_from: str) -> str:
    start = datetime.strptime(valid_from, "%Y-%m-%d").date()
    return (_add_years(start, 3) - timedelta(days=1)).isoformat()


def _normalize_date(value: str) -> str:
    cleaned = (value or "").strip()
    for fmt in ("%Y-%m-%d", "%Y%m%d", "%Y.%m.%d"):
        try:
            return datetime.strptime(cleaned, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"지원하지 않는 날짜 형식입니다: {value}")


def _read_field(item: dict, *names: str) -> str:
    for name in names:
        value = item.get(name)
        if value not in (None, ""):
            return str(value).strip()
    return ""


def normalize_keiti_item(item: dict) -> dict:
    cert_number = _read_field(item, "환경표지인증번호", "elCertNo", "certNo")
    product_name = _read_field(item, "제품명", "prodNm", "productName")
    valid_from = _normalize_date(_read_field(item, "환경표지인증시작일자", "elCertBgngYmd", "certStartDate"))

    if not cert_number:
        raise ValueError("환경표지 인증번호가 비어 있습니다.")
    if not product_name:
        raise ValueError("제품명이 비어 있습니다.")

    if cert_number.upper().startswith("EL"):
        normalized_cert_number = cert_number.upper()
    else:
        normalized_cert_number = f"EL{cert_number}"

    return {
        "cert_number": normalized_cert_number,
        "issuer": ISSUER,
        "cert_type": CERT_TYPE,
        "valid_from": valid_from,
        "valid_until": calculate_valid_until(valid_from),
        "product_name": product_name,
        "status": "VALID",
    }


def parse_keiti_response(payload: str) -> list[dict]:
    stripped = payload.strip()
    if not stripped:
        return []

    if stripped.startswith("{"):
        data = json.loads(stripped)
        body = data.get("response", {}).get("body", data.get("body", data))
        items = body.get("items", [])
        if isinstance(items, dict):
            items = items.get("item", [])
        if isinstance(items, dict):
            return [items]
        return list(items)

    root = ET.fromstring(stripped)
    rows = []
    for item in root.findall(".//item"):
        rows.append({child.tag: (child.text or "").strip() for child in item})
    return rows


def fetch_keiti_items(
    api_key: str,
    api_url: str | None = None,
    page_no: int = 1,
    num_of_rows: int | None = None,
) -> list[dict]:
    api_url = api_url or os.getenv("KEITI_GREEN_PRODUCT_API_URL", DEFAULT_API_URL)
    num_of_rows = num_of_rows or int(os.getenv("KEITI_API_NUM_OF_ROWS", DEFAULT_NUM_OF_ROWS))
    params = {
        "serviceKey": api_key,
        "pageNo": page_no,
        "numOfRows": num_of_rows,
    }
    url = f"{api_url}?{urllib.parse.urlencode(params)}"

    with urllib.request.urlopen(url, timeout=20) as response:
        payload = response.read().decode("utf-8")
    return parse_keiti_response(payload)


def upsert_certifications(rows: list[dict]) -> None:
    # SQLAlchemy 의존성은 실제 DB 적재 시점에만 불러와 테스트와 파싱 로직을 가볍게 유지합니다.
    from sqlalchemy import text

    from app.certification.db import engine

    insert_sql = text("""
        INSERT INTO certifications
        (cert_number, issuer, cert_type, valid_from, valid_until, product_name, status)
        VALUES
        (:cert_number, :issuer, :cert_type, :valid_from, :valid_until, :product_name, :status)
        ON CONFLICT (cert_number) DO UPDATE SET
            issuer = EXCLUDED.issuer,
            cert_type = EXCLUDED.cert_type,
            valid_from = EXCLUDED.valid_from,
            valid_until = EXCLUDED.valid_until,
            product_name = EXCLUDED.product_name,
            status = EXCLUDED.status;
    """)

    if rows:
        with engine.begin() as conn:
            conn.execute(insert_sql, rows)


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

    if not api_key or api_key == "your-data-go-kr-api-key":
        seed_mock()
        return {
            "source": "mock",
            "count": 0,
            "message": "DATA_GO_KR_API_KEY가 없어 Mock 인증 데이터를 적재했습니다.",
        }

    try:
        items = fetch_items(api_key=api_key)
        rows = [normalize_keiti_item(item) for item in items]
        upsert_rows(rows)
        return {
            "source": "keiti_api",
            "count": len(rows),
            "message": f"공공데이터 API에서 인증 데이터 {len(rows)}건을 적재했습니다.",
        }
    except Exception as exc:
        seed_mock()
        return {
            "source": "mock",
            "count": 0,
            "message": f"API 수집 실패로 Mock 인증 데이터를 적재했습니다. 원인: {exc}",
        }


if __name__ == "__main__":
    result = collect_from_keiti()
    print(result["message"])
