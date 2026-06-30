import sys
import unittest
from datetime import date
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.verification_pipeline import verify_pdf_certificate


EXTRACTED = {
    "cert_number": "EL13982",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_from": "2024-06-30",
    "valid_until": "2027-06-29",
    "product_name": "화장지",
}
REGISTRY = {**EXTRACTED, "status": "VALID"}


class CertificationVerificationPipelineTest(unittest.TestCase):
    def test_returns_normal_when_registry_matches(self):
        result = verify_pdf_certificate(
            "certificate.pdf",
            extractor=lambda _: EXTRACTED,
            registry_loader=lambda _: REGISTRY,
            today=date(2026, 6, 27),
        )

        self.assertEqual("정상", result["validation"]["result"])
        self.assertEqual(REGISTRY, result["registry"])

    def test_returns_missing_registration_when_registry_is_none(self):
        result = verify_pdf_certificate(
            "certificate.pdf",
            extractor=lambda _: EXTRACTED,
            registry_loader=lambda _: None,
            today=date(2026, 6, 27),
        )

        self.assertEqual("등록정보 없음", result["validation"]["result"])
        self.assertIsNone(result["registry"])

    def test_returns_issuer_mismatch(self):
        mismatched = dict(EXTRACTED, issuer="다른 인증기관")
        result = verify_pdf_certificate(
            "certificate.pdf",
            extractor=lambda _: mismatched,
            registry_loader=lambda _: REGISTRY,
            today=date(2026, 6, 27),
        )

        self.assertEqual("기관 불일치", result["validation"]["result"])


if __name__ == "__main__":
    unittest.main()
