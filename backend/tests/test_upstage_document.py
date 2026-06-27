import sys
import tempfile
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.certification.upstage_document import parse_document


class FakeResponse:
    def raise_for_status(self):
        return None

    def json(self):
        return {"content": {"markdown": "# 환경표지 인증서\n제 13982 호"}}


class UpstageDocumentTest(unittest.TestCase):
    def test_extracts_markdown_without_environment_api_key(self):
        captured = {}

        def fake_post(url, **kwargs):
            captured.update({"url": url, **kwargs})
            return FakeResponse()

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "certificate.pdf"
            pdf_path.write_bytes(b"%PDF-test")
            result = parse_document(
                str(pdf_path),
                api_key="test-key",
                post=fake_post,
            )

        self.assertIn("제 13982 호", result)
        self.assertEqual("Bearer test-key", captured["headers"]["Authorization"])
        self.assertEqual("document-parse", captured["data"]["model"])
        self.assertEqual("force", captured["data"]["ocr"])

    def test_rejects_empty_markdown(self):
        class EmptyResponse(FakeResponse):
            def json(self):
                return {"content": {"markdown": ""}}

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "certificate.pdf"
            pdf_path.write_bytes(b"%PDF-test")
            with self.assertRaisesRegex(ValueError, "Markdown 결과가 비어"):
                parse_document(
                    str(pdf_path),
                    api_key="test-key",
                    post=lambda *args, **kwargs: EmptyResponse(),
                )

    def test_labels_document_parse_http_failure(self):
        import requests

        class ErrorResponse(FakeResponse):
            status_code = 502

            def raise_for_status(self):
                raise requests.HTTPError("Bad Gateway")

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "certificate.pdf"
            pdf_path.write_bytes(b"%PDF-test")
            with self.assertRaisesRegex(RuntimeError, "Document Parse 호출 실패.*502"):
                parse_document(
                    str(pdf_path),
                    api_key="test-key",
                    post=lambda *args, **kwargs: ErrorResponse(),
                )


if __name__ == "__main__":
    unittest.main()
