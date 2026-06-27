import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.seed_mock import MOCK_CERTIFICATIONS
from app.certification.schemas import CertificateExtractedData


class CertificationMockSeedContractTest(unittest.TestCase):
    def test_mock_certifications_have_at_least_20_rows(self):
        self.assertGreaterEqual(len(MOCK_CERTIFICATIONS), 20, "Mock 인증 데이터는 최소 20건이어야 합니다.")

    def test_mock_certifications_follow_validate_contract(self):
        for row in MOCK_CERTIFICATIONS:
            with self.subTest(cert_number=row.get("cert_number")):
                CertificateExtractedData(
                    cert_number=row["cert_number"],
                    issuer=row["issuer"],
                    cert_type=row["cert_type"],
                    valid_from=row["valid_from"],
                    valid_until=row["valid_until"],
                    product_name=row["product_name"],
                )
                self.assertIn(row["status"], {"VALID", "EXPIRED", "REVOKED"})

    def test_contains_real_environment_label_sample(self):
        row = next(
            (item for item in MOCK_CERTIFICATIONS if item["cert_number"] == "EL13982"),
            None,
        )
        self.assertEqual(
            {
                "cert_number": "EL13982",
                "issuer": "한국환경산업기술원",
                "cert_type": "환경표지",
                "valid_from": "2024-06-30",
                "valid_until": "2027-06-29",
                "product_name": "화장지",
                "status": "VALID",
            },
            row,
        )


if __name__ == "__main__":
    unittest.main()
