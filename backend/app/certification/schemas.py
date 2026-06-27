import re

from pydantic import BaseModel, field_validator


class CertificateExtractedData(BaseModel):
    cert_number: str
    issuer: str
    cert_type: str
    valid_from: str
    valid_until: str
    product_name: str

    @field_validator("valid_from", "valid_until")
    @classmethod
    def validate_iso_date(cls, value: str) -> str:
        # 임태규 validate() 입력 계약에 맞춰 날짜 문자열은 YYYY-MM-DD만 허용합니다.
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError("날짜는 YYYY-MM-DD 형식이어야 합니다.")
        return value
