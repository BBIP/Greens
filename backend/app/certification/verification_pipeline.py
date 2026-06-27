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
    """PDF 추출 결과를 Supabase 기준정보와 비교해 판정합니다."""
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
