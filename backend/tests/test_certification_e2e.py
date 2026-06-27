import os
import sys
import unittest
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from app.certification.seed_mock import seed_mock_certifications
from app.certification.verification_pipeline import verify_pdf_certificate


PDF_PATH = ROOT_DIR / "tmp" / "pdfs" / "environment_label_cert_13982.pdf"
RUN_E2E = (
    os.getenv("RUN_CERTIFICATION_E2E") == "1"
    and bool(os.getenv("UPSTAGE_API_KEY"))
    and bool(os.getenv("DATABASE_URL"))
    and PDF_PATH.exists()
)


@unittest.skipUnless(RUN_E2E, "인증 검증 End-to-End 설정이 없어 건너뜁니다.")
class CertificationEndToEndTest(unittest.TestCase):
    def test_real_pdf_is_validated_as_normal(self):
        seed_mock_certifications()
        result = verify_pdf_certificate(
            str(PDF_PATH),
            today=date(2026, 6, 27),
        )
        self.assertEqual("정상", result["validation"]["result"])


if __name__ == "__main__":
    unittest.main()
