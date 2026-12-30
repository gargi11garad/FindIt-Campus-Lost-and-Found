import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from http.server import ThreadingHTTPServer
import app


class FindItTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.original_db = app.DATABASE
        app.DATABASE = Path(cls.temp.name) / "test.sqlite3"
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = "http://127.0.0.1:" + str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()
        app.DATABASE = cls.original_db
        cls.temp.cleanup()

    def api(self, path, data=None):
        body = None if data is None else json.dumps(data).encode()
        req = Request(self.base + path, data=body, headers={"Content-Type": "application/json"})
        with urlopen(req) as response:
            return json.load(response)

    def test_report_lifecycle_and_matches(self):
        base = dict(item="black wallet", description="Leather wallet", location="Library", date="Yesterday")
        lost = self.api("/api/reports", dict(base, kind="lost"))
        found = self.api("/api/reports", dict(base, kind="found", item="wallet"))
        self.assertIn(lost["id"], [r["id"] for r in self.api("/api/reports")])
        self.assertEqual(self.api("/api/matches/" + str(lost["id"]))[0]["id"], found["id"])
        self.assertEqual(self.api("/api/matches/" + str(found["id"]))[0]["id"], lost["id"])

    def test_invalid_report(self):
        with self.assertRaises(HTTPError) as result:
            self.api("/api/reports", {"kind": "lost"})
        self.assertEqual(result.exception.code, 400)

    def test_hindi_match(self):
        base = dict(description="Blue", location="Library", date="Today")
        lost = self.api("/api/reports", dict(base, kind="lost", item="मोबाइल"))
        found = self.api("/api/reports", dict(base, kind="found", item="phone"))
        self.assertIn(found["id"], [r["id"] for r in self.api("/api/matches/" + str(lost["id"]))])

    def test_home_page(self):
        with urlopen(self.base + "/") as response:
            self.assertIn(b"FindIt Assistant", response.read())


if __name__ == "__main__":
    unittest.main()
