import sys
import unittest
from pathlib import Path
from unittest.mock import patch

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.settings import get_cors_origins


class DeploymentSettingsTest(unittest.TestCase):
    def test_defaults_to_local_vite_origin(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertEqual(["http://localhost:5173"], get_cors_origins())

    def test_parses_and_normalizes_comma_separated_origins(self):
        with patch.dict(
            "os.environ",
            {"CORS_ORIGINS": "https://greens.vercel.app/, http://localhost:5173"},
            clear=True,
        ):
            self.assertEqual(
                ["https://greens.vercel.app", "http://localhost:5173"],
                get_cors_origins(),
            )


if __name__ == "__main__":
    unittest.main()
