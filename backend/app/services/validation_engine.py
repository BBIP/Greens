import datetime
import re
import logging
from sqlalchemy.orm import Session
from ..models import Certification

logger = logging.getLogger(__name__)

# Mock certification database records (simulating DB registrations)
MOCK_CERTIFICATIONS = [
    {
        "cert_number": "EL12345",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-01-01",
        "valid_until": "2028-01-01",
        "product_name": "재생 복사용지",
        "status": "VALID"
    },
    {
        "cert_number": "EL22334",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2023-01-01",
        "valid_until": "2025-12-31",  # Expired
        "product_name": "친환경 세제",
        "status": "VALID"
    },
    {
        "cert_number": "GR99887",
        "issuer": "한국자원순환산업인증원",
        "cert_type": "GR",
        "valid_from": "2023-05-10",
        "valid_until": "2027-05-10",
        "product_name": "우수재활용 고무블록",
        "status": "VALID"
    },
    {
        "cert_number": "CF55443",
        "issuer": "한국임업진흥원",
        "cert_type": "FSC 인증",
        "valid_from": "2022-10-01",
        "valid_until": "2027-10-01",
        "product_name": "친환경 종이컵",
        "status": "VALID"
    },
    {
        "cert_number": "EL77889",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-03-01",
        "valid_until": "2028-03-01",
        "product_name": "친환경 사무용 의자",
        "status": "VALID"
    },
    {
        "cert_number": "GR11223",
        "issuer": "한국자원순환산업인증원",
        "cert_type": "GR",
        "valid_from": "2022-01-01",
        "valid_until": "2024-01-01",  # Expired
        "product_name": "재활용 플라스틱 상자",
        "status": "VALID"
    },
    {
        "cert_number": "EL33445",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2025-01-01",
        "valid_until": "2027-01-01",
        "product_name": "재생 화장지",
        "status": "VALID"
    },
    {
        "cert_number": "CF11122",
        "issuer": "한국산림인증원",
        "cert_type": "PEFC",
        "valid_from": "2023-08-01",
        "valid_until": "2028-08-01",
        "product_name": "목재 팰릿",
        "status": "VALID"
    },
    {
        "cert_number": "EL88888",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-06-01",
        "valid_until": "2029-06-01",
        "product_name": "재활용 봉투",
        "status": "REVOKED"
    },
    {
        "cert_number": "GR44556",
        "issuer": "한국자원순환산업인증원",
        "cert_type": "GR",
        "valid_from": "2024-01-01",
        "valid_until": "2027-01-01",
        "product_name": "재생 아스콘",
        "status": "VALID"
    },
    {
        "cert_number": "EL44444",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2023-01-01",
        "valid_until": "2026-01-01",  # Expired
        "product_name": "재생 복사용지",
        "status": "VALID"
    }
]

# 10 Extracted JSON mock samples (representing OCR+LLM results)
MOCK_EXTRACTED_JSONS = [
    {
        # 1. Normal/Valid
        "cert_number": "EL12345",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-01-01",
        "valid_until": "2028-01-01",
        "product_name": "재생 복사용지"
    },
    {
        # 2. Expired
        "cert_number": "EL44444",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2023-01-01",
        "valid_until": "2026-01-01",
        "product_name": "재생 복사용지"
    },
    {
        # 3. Issuer Mismatch
        "cert_number": "GR99887",
        "issuer": "한국환경공단",  # Should be 한국자원순환산업인증원
        "cert_type": "GR",
        "valid_from": "2023-05-10",
        "valid_until": "2027-05-10",
        "product_name": "우수재활용 고무블록"
    },
    {
        # 4. Not Found in DB
        "cert_number": "EL99999-FAKE",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-01-01",
        "valid_until": "2028-01-01",
        "product_name": "가짜 복사용지"
    },
    {
        # 5. Invalid - Missing cert_number
        "cert_number": "",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-01-01",
        "valid_until": "2028-01-01",
        "product_name": "재생 복사용지"
    },
    {
        # 6. Invalid - Format Error (special character not allowed, etc.)
        "cert_number": "EL-123#45",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "2024-01-01",
        "valid_until": "2028-01-01",
        "product_name": "재생 복사용지"
    },
    {
        # 7. Valid (GR)
        "cert_number": "GR44556",
        "issuer": "한국자원순환산업인증원",
        "cert_type": "GR",
        "valid_from": "2024-01-01",
        "valid_until": "2027-01-01",
        "product_name": "재생 아스콘"
    },
    {
        # 8. Expired & Mismatch (Prioritizes EXPIRED check first based on rule sequence)
        "cert_number": "GR11223",
        "issuer": "한국환경공단",  # Should be 한국자원순환산업인증원 (and is expired)
        "cert_type": "GR",
        "valid_from": "2022-01-01",
        "valid_until": "2024-01-01",
        "product_name": "재활용 플라스틱 상자"
    },
    {
        # 9. Valid (FSC)
        "cert_number": "CF55443",
        "issuer": "한국임업진흥원",
        "cert_type": "FSC 인증",
        "valid_from": "2022-10-01",
        "valid_until": "2027-10-01",
        "product_name": "친환경 종이컵"
    },
    {
        # 10. Invalid date format
        "cert_number": "EL33445",
        "issuer": "한국환경산업기술원",
        "cert_type": "환경표지",
        "valid_from": "24-01-01",  # Invalid Date Format
        "valid_until": "2027-13-45",  # Invalid Date Format
        "product_name": "재생 화장지"
    }
]

def is_valid_cert_number_format(cert_number: str) -> bool:
    """Checks if the certification number has a valid format (non-empty, alphanumeric and hyphens, length 4 to 30)"""
    if not cert_number or not isinstance(cert_number, str):
        return False
    cleaned = cert_number.strip()
    if not cleaned:
        return False
    # Allows alphanumeric and hyphens
    pattern = r'^[a-zA-Z0-9\-]+$'
    if not re.match(pattern, cleaned):
        return False
    if len(cleaned) < 4 or len(cleaned) > 30:
        return False
    return True

def parse_date(date_val) -> datetime.date:
    """Parses date value (either string or datetime.date) into datetime.date object"""
    if isinstance(date_val, datetime.date):
        return date_val
    if isinstance(date_val, datetime.datetime):
        return date_val.date()
    if isinstance(date_val, str):
        cleaned = date_val.strip()
        # Expect YYYY-MM-DD
        return datetime.datetime.strptime(cleaned, "%Y-%m-%d").date()
    raise ValueError(f"Unsupported date format: {type(date_val)}")

def validate_certificate(cert_json: dict, db_session: Session = None, today: datetime.date = None) -> dict:
    """
    Validates the extracted certificate JSON object.
    Can be run in either DB-connected or DB-less mode (fallback to MOCK_CERTIFICATIONS list).
    
    Rules checked:
    1. cert_number format error / missing -> INVALID
    2. Date parsing errors in input -> INVALID
    3. cert_number not in database -> NOT_FOUND
    4. valid_until < today -> EXPIRED
    5. DB issuer and extracted issuer mismatch -> MISMATCH
    6. All passed -> VALID
    
    Returns:
        {"result": "VALID|NOT_FOUND|EXPIRED|MISMATCH|INVALID", "reasons": [...]}
    """
    if today is None:
        # Default to current date (e.g. 2026-06-07 as per runtime context metadata)
        today = datetime.date.today()
        
    reasons = []
    
    # 1. Check cert_number presence & format
    cert_number = cert_json.get("cert_number")
    if not cert_number or not is_valid_cert_number_format(cert_number):
        return {
            "result": "INVALID",
            "reasons": ["인증번호 누락 또는 형식 오류 (허용문자: 영문, 숫자, 하이픈 / 길이: 4~30자)"]
        }
        
    # 2. Parse extracted dates to ensure they are valid dates
    try:
        ext_valid_until_str = cert_json.get("valid_until")
        if not ext_valid_until_str:
            return {
                "result": "INVALID",
                "reasons": ["만료일(valid_until) 누락"]
            }
        extracted_valid_until = parse_date(ext_valid_until_str)
    except Exception as e:
        return {
            "result": "INVALID",
            "reasons": [f"만료일 날짜 형식 오류: {str(e)}"]
        }

    # 3. Retrieve DB record
    db_record = None
    if db_session is not None:
        try:
            # Query the database
            db_record = db_session.query(Certification).filter(Certification.cert_number == cert_number).first()
        except Exception as e:
            logger.warning(f"Database query failed, falling back to mock list. Error: {str(e)}")
            db_record = None
            
    # Fallback to Mock list if db_session is None or record not found yet (to allow running without live DB)
    if db_record is None:
        matched_mock = next((item for item in MOCK_CERTIFICATIONS if item["cert_number"] == cert_number), None)
        if matched_mock:
            # Build a mock DB record object or dict
            db_record = matched_mock

    if not db_record:
        return {
            "result": "NOT_FOUND",
            "reasons": ["인증번호가 DB(공개인증조회데이터)에 등록되어 있지 않습니다. (허위 의심)"]
        }

    # Extract database details
    # Handle both object (SQLAlchemy model) and dict (fallback list) formats
    if isinstance(db_record, dict):
        db_issuer = db_record["issuer"]
        db_valid_until = parse_date(db_record["valid_until"])
        db_status = db_record["status"]
    else:
        db_issuer = db_record.issuer
        db_valid_until = parse_date(db_record.valid_until)
        db_status = db_record.status

    # 4. Check status/revocation (optional but good practice, though we stick to the main 5 rules)
    # 5. Check expiration: valid_until < today
    # Note: We compare the DB's valid_until (the ground truth), but can also flag if the extracted date is expired.
    # We will primarily check DB's valid_until.
    if db_valid_until < today:
        reasons.append(f"인증 유효기간 만료 (만료일: {db_valid_until.isoformat()}, 기준일: {today.isoformat()})")
        return {
            "result": "EXPIRED",
            "reasons": reasons
        }

    # 6. Check issuer mismatch
    # Normalize issuer strings by stripping and ignoring case/spaces
    norm_db_issuer = re.sub(r'\s+', '', db_issuer)
    norm_ext_issuer = re.sub(r'\s+', '', cert_json.get("issuer", ""))
    
    # We also do substring checking to prevent strict mismatch on things like "한국환경산업기술원 (KEITI)" vs "한국환경산업기술원"
    if norm_db_issuer not in norm_ext_issuer and norm_ext_issuer not in norm_db_issuer:
        reasons.append(f"인증기관 불일치 (DB: {db_issuer}, 추출: {cert_json.get('issuer')})")
        return {
            "result": "MISMATCH",
            "reasons": reasons
        }

    # 7. Check if status is revoked
    if db_status == "REVOKED":
        reasons.append("인증이 폐기되었거나 취소된 상태입니다. (DB 상태: REVOKED)")
        return {
            "result": "INVALID",
            "reasons": reasons
        }

    # All checks passed
    return {
        "result": "VALID",
        "reasons": ["모든 검증을 통과한 유효한 인증서입니다."]
    }
