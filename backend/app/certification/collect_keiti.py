import json
import os
import time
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
    max_retries: int = 3,
    retry_delay: float = 1.0,
) -> list[dict]:
    api_url = api_url or os.getenv("KEITI_GREEN_PRODUCT_API_URL", DEFAULT_API_URL)
    num_of_rows = num_of_rows or int(os.getenv("KEITI_API_NUM_OF_ROWS", DEFAULT_NUM_OF_ROWS))
    params = {
        "serviceKey": api_key,
        "pageNo": page_no,
        "numOfRows": num_of_rows,
    }
    url = f"{api_url}?{urllib.parse.urlencode(params)}"

    last_exc = None
    delay = retry_delay
    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(url, timeout=20) as response:
                payload = response.read().decode("utf-8")
            return parse_keiti_response(payload)
        except Exception as exc:
            last_exc = exc
            print(f"API fetch attempt {attempt + 1}/{max_retries} failed: {exc}. Retrying in {delay}s...")
            if attempt < max_retries - 1:
                time.sleep(delay)
                delay *= 2  # Exponential backoff
    raise last_exc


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
    today: date | None = None,
    max_pages: int = 5,
    max_retries: int = 3,
    retry_delay: float = 1.0,
) -> dict:
    data_source = (data_source or os.getenv("CERTIFICATION_DATA_SOURCE", "api")).strip().lower()

    if data_source not in {"api", "mock"}:
        raise ValueError(f"지원하지 않는 인증 데이터 소스입니다: {data_source}")

    if data_source == "mock":
        seed_mock()
        return {
            "source": "mock",
            "count": 21,
            "message": "Mock 강제 모드로 인증 데이터 21건을 적재했습니다.",
        }

    api_key = api_key if api_key is not None else os.getenv("DATA_GO_KR_API_KEY")

    if not api_key or api_key == "your-data-go-kr-api-key":
        seed_mock()
        return {
            "source": "mock",
            "count": 0,
            "message": "DATA_GO_KR_API_KEY가 없어 Mock 인증 데이터를 적재했습니다.",
        }

    # 최근 1개월 필터 기준 설정
    base_date = today or date.today()
    one_month_ago = base_date - timedelta(days=30)
    num_of_rows = int(os.getenv("KEITI_API_NUM_OF_ROWS", DEFAULT_NUM_OF_ROWS))
    all_normalized_rows = []

    try:
        page = 1
        while page <= max_pages:
            print(f"Fetching KEITI API page {page}...")
            items = fetch_items(
                api_key=api_key,
                api_url=None,
                page_no=page,
                num_of_rows=num_of_rows,
                max_retries=max_retries,
                retry_delay=retry_delay
            )

            if not items:
                print(f"No items returned on page {page}. Stopping pagination.")
                break

            page_rows = []
            for item in items:
                try:
                    normalized = normalize_keiti_item(item)
                    page_rows.append(normalized)
                except Exception as e:
                    print(f"Failed to normalize item: {item}. Error: {e}")
                    continue

            # 최근 1개월 이내 필터링
            recent_rows = []
            for row in page_rows:
                try:
                    valid_from_date = date.fromisoformat(row["valid_from"])
                    if valid_from_date >= one_month_ago:
                        recent_rows.append(row)
                except ValueError:
                    continue

            if recent_rows:
                all_normalized_rows.extend(recent_rows)

            # 조기 종료 조건 1: 반환된 아이템 수가 페이지 사이즈보다 작으면 마지막 페이지
            if len(items) < num_of_rows:
                print(f"Fetched {len(items)} items which is less than page size {num_of_rows}. Stopping pagination.")
                break

            # 조기 종료 조건 2: 페이지 전체에 최근 1개월 이내 데이터가 없으면 중단
            if len(page_rows) > 0 and len(recent_rows) == 0:
                print(f"All items on page {page} are older than 1 month. Stopping pagination.")
                break

            page += 1

        # 배치 upsert 실행
        if all_normalized_rows:
            upsert_rows(all_normalized_rows)
            return {
                "source": "keiti_api",
                "count": len(all_normalized_rows),
                "message": f"공공데이터 API에서 최근 1개월 인증 데이터 {len(all_normalized_rows)}건을 수집 및 적재했습니다.",
            }
        else:
            print("No recent certifications found in the fetched API data. Seeding mock as fallback...")
            seed_mock()
            return {
                "source": "mock",
                "count": 0,
                "message": "API에서 최근 1개월 내의 새로운 인증 데이터를 찾지 못해 Mock 데이터를 적재했습니다.",
            }

    except Exception as exc:
        print(f"Error during API collection: {exc}. Seeding mock as fallback...")
        seed_mock()
        return {
            "source": "mock",
            "count": 0,
            "message": f"API 수집 실패로 Mock 인증 데이터를 적재했습니다. 원인: {exc}",
        }


if __name__ == "__main__":
    result = collect_from_keiti()
    print(result["message"])
