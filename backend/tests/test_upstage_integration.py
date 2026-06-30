import os
import sys
import unittest
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

load_dotenv(BACKEND_DIR / ".env")

from app.certification.extract import extract


PDF_PATH = ROOT_DIR / "tmp" / "pdfs" / "environment_label_cert_13982.pdf"
RUN_INTEGRATION = (
    os.getenv("RUN_UPSTAGE_INTEGRATION") == "1"
    and bool(os.getenv("UPSTAGE_API_KEY"))
    and PDF_PATH.exists()
)


@unittest.skipUnless(RUN_INTEGRATION, "Upstage 통합 테스트 설정이 없어 건너뜁니다.")
class UpstageIntegrationTest(unittest.TestCase):
    def test_extracts_real_environment_label_certificate(self):
        self.assertEqual(
            {
                "cert_number": "EL13982",
                "issuer": "한국환경산업기술원",
                "cert_type": "환경표지",
                "valid_from": "2024-06-30",
                "valid_until": "2027-06-29",
                "product_name": "화장지",
            },
            extract(str(PDF_PATH)),
        )


if __name__ == "__main__":
    unittest.main()
