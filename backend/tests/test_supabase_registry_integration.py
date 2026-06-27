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

from app.certification.registry import find_registry_certificate
from app.certification.seed_mock import seed_mock_certifications


RUN_INTEGRATION = (
    os.getenv("RUN_SUPABASE_INTEGRATION") == "1"
    and bool(os.getenv("DATABASE_URL"))
)


@unittest.skipUnless(RUN_INTEGRATION, "Supabase 통합 테스트 설정이 없어 건너뜁니다.")
class SupabaseRegistryIntegrationTest(unittest.TestCase):
    def test_seeds_and_reads_real_certificate_registry(self):
        seed_mock_certifications()
        row = find_registry_certificate("EL13982")
        self.assertEqual("화장지", row["product_name"])
        self.assertEqual("VALID", row["status"])


if __name__ == "__main__":
    unittest.main()
