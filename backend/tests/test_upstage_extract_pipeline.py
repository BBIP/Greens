import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.extract import extract


EXPECTED = {
    "cert_number": "EL13982",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_from": "2024-06-30",
    "valid_until": "2027-06-29",
    "product_name": "화장지",
}


class UpstageExtractPipelineTest(unittest.TestCase):
    def test_connects_document_parse_to_solar_without_api_key(self):
        calls = []

        def fake_document_parser(pdf_path):
            calls.append(("document", pdf_path))
            return "# 환경표지 인증서\n제 13982 호"

        def fake_llm_parser(markdown):
            calls.append(("llm", markdown))
            return EXPECTED

        result = extract(
            "certificate.pdf",
            document_parser=fake_document_parser,
            llm_parser=fake_llm_parser,
        )

        self.assertEqual(EXPECTED, result)
        self.assertEqual("document", calls[0][0])
        self.assertEqual("llm", calls[1][0])
        self.assertEqual("# 환경표지 인증서\n제 13982 호", calls[1][1])


if __name__ == "__main__":
    unittest.main()
