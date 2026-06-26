import sys
import unittest
from pathlib import Path

from pydantic import ValidationError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.schemas import CertificateExtractedData


class CertificationSchemaContractTest(unittest.TestCase):
    def test_accepts_validate_input_contract(self):
        data = CertificateExtractedData(
            cert_number="EL12345",
            issuer="한국환경산업기술원",
            cert_type="환경표지",
            valid_from="2024-01-01",
            valid_until="2026-01-01",
            product_name="재생 복사용지",
        )

        self.assertEqual("EL12345", data.cert_number)
        self.assertEqual("2026-01-01", data.valid_until)

    def test_rejects_missing_required_field(self):
        with self.assertRaises(ValidationError):
            CertificateExtractedData(
                cert_number="EL12345",
                issuer="한국환경산업기술원",
                cert_type="환경표지",
                valid_from="2024-01-01",
                valid_until="2026-01-01",
            )

    def test_rejects_non_iso_date_format(self):
        with self.assertRaises(ValidationError):
            CertificateExtractedData(
                cert_number="EL12345",
                issuer="한국환경산업기술원",
                cert_type="환경표지",
                valid_from="2024년 1월 1일",
                valid_until="2026-01-01",
                product_name="재생 복사용지",
            )


if __name__ == "__main__":
    unittest.main()
