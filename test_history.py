import os
import unittest
from unittest.mock import patch
from base64 import b64encode

# A separate process and an in-memory database keep tests away from local data.
os.environ.update(DATABASE_URL="sqlite://", ADMIN_USER="test", ADMIN_PASS="test")
from app import app, db, TargetURL
from tasks import ping_url, requests


class HistoryTest(unittest.TestCase):
    def setUp(self):
        with app.app_context():
            db.drop_all()
            db.create_all()
            db.session.add(TargetURL(url="https://example.test"))
            db.session.commit()
        self.client = app.test_client()
        self.headers = {"Authorization": "Basic " + b64encode(b"test:test").decode()}
        self.path = "/api/targets/1/history"

    def test_access(self):
        self.assertEqual(self.client.get(self.path).status_code, 401)
        self.assertEqual(self.client.get(self.path, headers=self.headers).json, [])

    @patch("tasks.requests.get")
    def test_recent_first(self, get):
        for status in [200, 503]:
            get.return_value.__enter__.return_value.status_code = status
            ping_url.run(1)
        get.side_effect = requests.Timeout()
        ping_url.run(1)
        rows = self.client.get(self.path, headers=self.headers).json
        self.assertEqual([r["status"] for r in rows], [None, 503, 200])
        self.assertEqual([r["ok"] for r in rows], [False, False, True])
        self.assertTrue(all(r["elapsed_ms"] >= 0 for r in rows))

    @patch("tasks.requests.get")
    def test_pause(self, get):
        self.client.patch("/toggle_target/1", headers=self.headers)
        ping_url.run(1)
        get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
