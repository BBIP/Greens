import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.upstage_llm import parse_certificate_markdown


EXPECTED = {
    "cert_number": "EL13982",
    "issuer": "한국환경산업기술원",
    "cert_type": "환경표지",
    "valid_from": "2024-06-30",
    "valid_until": "2027-06-29",
    "product_name": "화장지",
}


class FakeCompletions:
    def __init__(self):
        self.last_kwargs = None

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        content = json.dumps(EXPECTED, ensure_ascii=False)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
        )


class FakeClient:
    def __init__(self):
        self.chat = SimpleNamespace(completions=FakeCompletions())


class UpstageLlmTest(unittest.TestCase):
    def test_requests_json_schema_and_parses_without_api_key(self):
        client = FakeClient()
        result = parse_certificate_markdown(
            "# 환경표지 인증서\n제 13982 호",
            client=client,
        )

        self.assertEqual(EXPECTED, result)
        self.assertEqual(
            "json_schema",
            client.chat.completions.last_kwargs["response_format"]["type"],
        )
        self.assertEqual("solar-pro3", client.chat.completions.last_kwargs["model"])
        self.assertFalse(client.chat.completions.last_kwargs["stream"])

    def test_rejects_invalid_date_from_solar(self):
        invalid = dict(EXPECTED, valid_until="2027년 6월 29일")

        class InvalidCompletions:
            def create(self, **kwargs):
                content = json.dumps(invalid, ensure_ascii=False)
                return SimpleNamespace(
                    choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
                )

        client = FakeClient()
        client.chat.completions = InvalidCompletions()
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            parse_certificate_markdown("인증서", client=client)

    def test_normalizes_issuer_title_and_certificate_type(self):
        raw_result = dict(
            EXPECTED,
            issuer="한국환경산업기술원장",
            cert_type="환경표지 인증서",
        )

        class RawCompletions:
            def create(self, **kwargs):
                content = json.dumps(raw_result, ensure_ascii=False)
                return SimpleNamespace(
                    choices=[SimpleNamespace(message=SimpleNamespace(content=content))]
                )

        client = FakeClient()
        client.chat.completions = RawCompletions()

        self.assertEqual(EXPECTED, parse_certificate_markdown("인증서", client=client))

    def test_rejects_invalid_json(self):
        client = FakeClient()
        client.chat.completions.create = lambda **kwargs: SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="JSON 아님"))]
        )
        with self.assertRaises(json.JSONDecodeError):
            parse_certificate_markdown("인증서", client=client)

    def test_labels_solar_call_failure(self):
        client = FakeClient()
        client.chat.completions.create = lambda **kwargs: (_ for _ in ()).throw(
            RuntimeError("connection failed")
        )
        with self.assertRaisesRegex(RuntimeError, "Solar Pro3 호출 실패"):
            parse_certificate_markdown("인증서", client=client)


if __name__ == "__main__":
    unittest.main()
