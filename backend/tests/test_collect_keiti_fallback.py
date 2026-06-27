import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.collect_keiti import (
    calculate_valid_until,
    collect_from_keiti,
    normalize_keiti_item,
    parse_keiti_response,
)


class CollectKeitiTest(unittest.TestCase):
    def test_calculates_valid_until_from_valid_from(self):
        self.assertEqual("2026-12-31", calculate_valid_until("2024-01-01"))
        self.assertEqual("2027-02-28", calculate_valid_until("2024-02-29"))

    def test_normalizes_keiti_item_to_certification_contract(self):
        row = normalize_keiti_item(
            {
                "환경표지인증번호": "12345",
                "제품명": "재생 복사용지",
                "환경표지인증시작일자": "2024-01-01",
            }
        )

        self.assertEqual(
            {
                "cert_number": "EL12345",
                "issuer": "한국환경산업기술원",
                "cert_type": "환경표지",
                "valid_from": "2024-01-01",
                "valid_until": "2026-12-31",
                "product_name": "재생 복사용지",
                "status": "VALID",
            },
            row,
        )

    def test_parses_xml_items(self):
        xml = """
        <response>
          <body>
            <items>
              <item>
                <환경표지인증번호>12345</환경표지인증번호>
                <제품명>재생 복사용지</제품명>
                <환경표지인증시작일자>2024-01-01</환경표지인증시작일자>
              </item>
            </items>
          </body>
        </response>
        """

        self.assertEqual(1, len(parse_keiti_response(xml)))
        self.assertEqual("12345", parse_keiti_response(xml)[0]["환경표지인증번호"])

    def test_falls_back_to_mock_when_api_key_is_missing(self):
        calls = []

        result = collect_from_keiti(
            api_key="",
            data_source="api",
            seed_mock=lambda: calls.append("seeded"),
        )

        self.assertEqual(["seeded"], calls)
        self.assertEqual("mock", result["source"])
        self.assertIn("Mock", result["message"])

    def test_seeds_mock_without_api_call_when_data_source_is_mock(self):
        calls = []

        result = collect_from_keiti(
            api_key="sample-api-key",
            data_source="mock",
            fetch_items=lambda **_: self.fail("Mock 모드에서는 API를 호출하면 안 됩니다."),
            seed_mock=lambda: calls.append("seeded"),
        )

        self.assertEqual(["seeded"], calls)
        self.assertEqual("mock", result["source"])
        self.assertIn("강제", result["message"])

    def test_rejects_unsupported_data_source(self):
        with self.assertRaisesRegex(ValueError, "지원하지 않는 인증 데이터 소스"):
            collect_from_keiti(data_source="unknown")

    def test_collects_api_rows_and_upserts_when_fetch_succeeds(self):
        upserted_rows = []

        result = collect_from_keiti(
            api_key="sample-api-key",
            data_source="api",
            fetch_items=lambda **_: [
                {
                    "환경표지인증번호": "12345",
                    "제품명": "재생 복사용지",
                    "환경표지인증시작일자": "2024-01-01",
                }
            ],
            upsert_rows=lambda rows: upserted_rows.extend(rows),
            seed_mock=lambda: self.fail("API 수집 성공 시 Mock fallback은 실행되면 안 됩니다."),
        )

        self.assertEqual("keiti_api", result["source"])
        self.assertEqual(1, result["count"])
        self.assertEqual("EL12345", upserted_rows[0]["cert_number"])

    def test_falls_back_to_mock_when_api_fetch_fails(self):
        calls = []

        result = collect_from_keiti(
            api_key="sample-api-key",
            data_source="api",
            fetch_items=lambda **_: (_ for _ in ()).throw(RuntimeError("API 오류")),
            seed_mock=lambda: calls.append("seeded"),
        )

        self.assertEqual(["seeded"], calls)
        self.assertEqual("mock", result["source"])
        self.assertIn("API 수집 실패", result["message"])


if __name__ == "__main__":
    unittest.main()
