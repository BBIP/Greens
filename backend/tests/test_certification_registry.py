import sys
import unittest
from datetime import date
from pathlib import Path

from sqlalchemy.exc import SQLAlchemyError

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.registry import RegistryLookupError, find_registry_certificate


class FakeResult:
    def __init__(self, row):
        self.row = row

    def mappings(self):
        return self

    def first(self):
        return self.row


class FakeSession:
    def __init__(self, row=None, error=None):
        self.row = row
        self.error = error

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def execute(self, statement, params):
        if self.error:
            raise self.error
        return FakeResult(self.row)


class CertificationRegistryTest(unittest.TestCase):
    def test_returns_registry_row_with_iso_dates(self):
        row = {
            "cert_number": "EL13982",
            "issuer": "한국환경산업기술원",
            "cert_type": "환경표지",
            "valid_from": date(2024, 6, 30),
            "valid_until": date(2027, 6, 29),
            "product_name": "화장지",
            "status": "VALID",
        }
        result = find_registry_certificate(
            "EL13982",
            session_factory=lambda: FakeSession(row=row),
        )

        self.assertEqual("2024-06-30", result["valid_from"])
        self.assertEqual("2027-06-29", result["valid_until"])

    def test_returns_none_when_registration_is_missing(self):
        result = find_registry_certificate(
            "EL00000",
            session_factory=lambda: FakeSession(row=None),
        )
        self.assertIsNone(result)

    def test_distinguishes_database_failure_from_missing_registration(self):
        with self.assertRaisesRegex(RegistryLookupError, "인증 기준정보 조회 실패"):
            find_registry_certificate(
                "EL13982",
                session_factory=lambda: FakeSession(error=SQLAlchemyError("DB down")),
            )


if __name__ == "__main__":
    unittest.main()
