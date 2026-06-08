from typing import Optional
from pydantic import BaseModel


class CertificateExtractedData(BaseModel):
    cert_number: Optional[str] = None
    issuer: Optional[str] = None
    cert_type: Optional[str] = None
    valid_from: Optional[str] = None
    valid_until: Optional[str] = None
    product_name: Optional[str] = None
