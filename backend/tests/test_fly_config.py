import tomllib
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]


class FlyConfigTest(unittest.TestCase):
    def test_dockerfile_runs_uvicorn_on_the_fly_port(self):
        dockerfile = (BACKEND_DIR / "Dockerfile").read_text(encoding="utf-8")

        self.assertIn("FROM python:3.12-slim", dockerfile)
        self.assertIn("uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}", dockerfile)

    def test_docker_context_excludes_secrets_and_local_state(self):
        ignored = (BACKEND_DIR / ".dockerignore").read_text(encoding="utf-8").splitlines()

        self.assertIn(".env", ignored)
        self.assertIn(".venv", ignored)
        self.assertIn("tests", ignored)

    def test_fly_service_exposes_the_application_port(self):
        with (BACKEND_DIR / "fly.toml").open("rb") as config_file:
            config = tomllib.load(config_file)

        self.assertEqual("nrt", config["primary_region"])
        self.assertEqual(8080, config["http_service"]["internal_port"])
        self.assertTrue(config["http_service"]["force_https"])
        self.assertEqual("stop", config["http_service"]["auto_stop_machines"])
        self.assertEqual("/health", config["http_service"]["checks"][0]["path"])


if __name__ == "__main__":
    unittest.main()
