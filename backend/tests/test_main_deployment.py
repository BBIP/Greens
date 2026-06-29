import logging
import os
import sys
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch

from starlette.exceptions import StarletteDeprecationWarning

warnings.filterwarnings("ignore", category=StarletteDeprecationWarning)
logging.getLogger("httpx").setLevel(logging.WARNING)

from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["CORS_ORIGINS"] = "https://greens-b2b-demo.vercel.app,http://localhost:5173"

from app import main


class MainDeploymentTest(unittest.TestCase):
    def test_health_endpoint_reports_ok(self):
        response = TestClient(main.app).get("/health")

        self.assertEqual(200, response.status_code)
        self.assertEqual({"status": "ok"}, response.json())

    def test_scheduler_failure_does_not_stop_application_startup(self):
        with self.assertLogs("app.main", level="ERROR") as captured:
            with patch.object(main, "start_scheduler", side_effect=RuntimeError("scheduler unavailable")):
                main.on_startup()

        self.assertIn("Background scheduler failed to start", captured.output[0])

    def test_cors_uses_configured_origins(self):
        middleware = next(item for item in main.app.user_middleware if item.cls is CORSMiddleware)

        self.assertEqual(
            ["https://greens-b2b-demo.vercel.app", "http://localhost:5173"],
            middleware.kwargs["allow_origins"],
        )


if __name__ == "__main__":
    unittest.main()
