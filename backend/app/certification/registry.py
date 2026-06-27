from datetime import date, datetime

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError


class RegistryLookupError(RuntimeError):
    """Supabase 인증 기준정보 조회 자체가 실패했음을 나타냅니다."""


SELECT_CERTIFICATION = text("""
    SELECT cert_number, issuer, cert_type, valid_from, valid_until, product_name, status
    FROM certifications
    WHERE cert_number = :cert_number
""")


def _serialize_value(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return value


def find_registry_certificate(cert_number, session_factory=None):
    """인증번호에 해당하는 Supabase 기준정보 한 건을 조회합니다."""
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
