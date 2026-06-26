import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.collect_keiti import collect_from_keiti


class CollectKeitiFallbackTest(unittest.TestCase):
    def test_falls_back_to_mock_when_api_key_is_missing(self):
        calls = []

        result = collect_from_keiti(api_key="", seed_mock=lambda: calls.append("seeded"))

        self.assertEqual(["seeded"], calls)
        self.assertEqual("mock", result["source"])
        self.assertIn("Mock", result["message"])

    def test_falls_back_to_mock_until_real_api_endpoint_is_enabled(self):
        calls = []

        result = collect_from_keiti(api_key="sample-api-key", seed_mock=lambda: calls.append("seeded"))

        self.assertEqual(["seeded"], calls)
        self.assertEqual("mock", result["source"])
        self.assertIn("공공데이터 API 수집", result["message"])


if __name__ == "__main__":
    unittest.main()
