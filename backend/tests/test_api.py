import sys
import unittest
from pathlib import Path
from unittest.mock import patch

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from fastapi.testclient import TestClient  # noqa: E402
from app import app  # noqa: E402


class ApiTests(unittest.TestCase):
    client = TestClient(app)

    def test_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_rejects_non_pdf_resume(self):
        response = self.client.post(
            "/upload-resume",
            files={"file": ("resume.txt", b"not a PDF", "text/plain")},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("PDF", response.json()["detail"])

    def test_copilot_requires_resume_context(self):
        with patch("app.retrieve", return_value=""):
            response = self.client.post("/ask", json={"question": "What are the skills?"})
        self.assertEqual(response.status_code, 409)


if __name__ == "__main__":
    unittest.main()
