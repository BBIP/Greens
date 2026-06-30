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
        from datetime import date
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
            today=date(2024, 1, 15),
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

    def test_recent_one_month_filtering(self):
        upserted = []
        from datetime import date

        # today = 2026-06-27 이므로 1개월 전은 2026-05-28
        # 2026-06-15는 최근 1개월 이내(수집 대상), 2026-05-20은 1개월 초과(필터 대상)
        result = collect_from_keiti(
            api_key="sample-api-key",
            data_source="api",
            fetch_items=lambda **_: [
                {
                    "환경표지인증번호": "11111",
                    "제품명": "최근 1개월 이내 제품",
                    "환경표지인증시작일자": "2026-06-15",
                },
                {
                    "환경표지인증번호": "22222",
                    "제품명": "1개월 초과 제품",
                    "환경표지인증시작일자": "2026-05-20",
                }
            ],
            upsert_rows=lambda rows: upserted.extend(rows),
            seed_mock=lambda: self.fail("Mock fallback should not run"),
            today=date(2026, 6, 27),
        )

        self.assertEqual("keiti_api", result["source"])
        self.assertEqual(1, result["count"])
        self.assertEqual(1, len(upserted))
        self.assertEqual("EL11111", upserted[0]["cert_number"])

    def test_pagination_stops_and_collects(self):
        pages_requested = []
        from datetime import date

        def mock_fetch_items(api_key, page_no, num_of_rows, **kwargs):
            pages_requested.append(page_no)
            if page_no == 1:
                return [
                    {
                        "환경표지인증번호": f"P1-{i}",
                        "제품명": f"제품-{i}",
                        "환경표지인증시작일자": "2026-06-25",
                    }
                    for i in range(100)  # num_of_rows 기본값 100과 동일하게 설정하여 2페이지 조회를 유도
                ]
            else:
                return []  # 2페이지는 빈 리스트 반환 -> 중단

        upserted = []
        result = collect_from_keiti(
            api_key="sample-api-key",
            data_source="api",
            fetch_items=mock_fetch_items,
            upsert_rows=lambda rows: upserted.extend(rows),
            seed_mock=lambda: self.fail("Mock fallback should not run"),
            today=date(2026, 6, 27),
            max_pages=5,
        )

        self.assertEqual([1, 2], pages_requested)
        self.assertEqual(100, len(upserted))
        self.assertEqual("keiti_api", result["source"])

    def test_pagination_stops_when_entire_page_is_older_than_one_month(self):
        pages_requested = []
        from datetime import date

        def mock_fetch_items(api_key, page_no, num_of_rows, **kwargs):
            pages_requested.append(page_no)
            return [
                {
                    "환경표지인증번호": f"OLD-{page_no}-{i}",
                    "제품명": f"오래된 제품-{i}",
                    "환경표지인증시작일자": "2026-05-10",  # 모두 1개월 초과
                }
                for i in range(5)
            ]

        mock_seeded = []
        result = collect_from_keiti(
            api_key="sample-api-key",
            data_source="api",
            fetch_items=mock_fetch_items,
            upsert_rows=lambda rows: self.fail("No rows should be upserted"),
            seed_mock=lambda: mock_seeded.append("seeded"),
            today=date(2026, 6, 27),
            max_pages=5,
        )

        # 1페이지 호출 결과 전체가 오래된 데이터이므로 2페이지를 호출하지 않고 조기 종료
        self.assertEqual([1], pages_requested)
        self.assertEqual("mock", result["source"])
        self.assertEqual(["seeded"], mock_seeded)

    def test_retry_mechanism_on_api_error(self):
        from unittest.mock import patch, MagicMock
        from app.certification.collect_keiti import fetch_keiti_items

        mock_response = MagicMock()
        mock_response.__enter__.return_value = mock_response
        mock_response.read.return_value = b"<response><body><items><item><elCertNo>123</elCertNo><prodNm>A</prodNm><elCertBgngYmd>20260601</elCertBgngYmd></item></items></body></response>"
        
        # 2번 실패 후 3번째 성공하는 urlopen 모사
        with patch("urllib.request.urlopen") as mock_urlopen:
            mock_urlopen.side_effect = [
                RuntimeError("Network timeout"),
                RuntimeError("502 Bad Gateway"),
                mock_response
            ]
            
            items = fetch_keiti_items(
                api_key="key",
                max_retries=3,
                retry_delay=0.01  # 테스트 속도를 위해 0.01초 대기
            )
            
            self.assertEqual(1, len(items))
            self.assertEqual("123", items[0]["elCertNo"])
            self.assertEqual(3, mock_urlopen.call_count)


if __name__ == "__main__":
    unittest.main()
