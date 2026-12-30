"""FindIt local development server. Run with python app.py."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from contextlib import closing, contextmanager
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import sqlite3

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "findit.sqlite3"
FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/static/style.css": ("style.css", "text/css; charset=utf-8"),
    "/static/app.js": ("app.js", "text/javascript; charset=utf-8"),
}


@contextmanager
def connect():
    with closing(sqlite3.connect(DATABASE)) as db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL, item TEXT NOT NULL, description TEXT NOT NULL,
            location TEXT NOT NULL, date TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        with db:
            yield db


def find_matches(db, report_id):
    source = db.execute("SELECT * FROM reports WHERE id=?", (report_id,)).fetchone()
    if source is None:
        return None
    candidates = db.execute("SELECT * FROM reports WHERE kind != ? ORDER BY id DESC", (source["kind"],)).fetchall()
    def words(value):
        return set(re.findall(r"[\w\u0900-\u097f]+", value.casefold(), re.UNICODE))
    aliases = {
        "बटुआ": "wallet", "बटुवा": "wallet", "batua": "wallet",
        "चाबी": "keys", "चाबियां": "keys", "chabi": "keys", "key": "keys",
        "मोबाइल": "phone", "mobile": "phone", "फोन": "phone",
        "बैग": "bag", "bagpack": "backpack", "किताब": "book", "kitab": "book",
    }
    ignored = {"black", "white", "blue", "red", "green", "brown", "my", "a", "the", "काला", "काली", "kala", "kali"}
    def item_words(value):
        return {aliases.get(word, word) for word in words(value) if word not in ignored}
    ranked = []
    for row in candidates:
        overlap = item_words(source["item"]) & item_words(row["item"])
        if overlap:
            score = len(overlap) * 3 + len(words(source["location"]) & words(row["location"]))
            ranked.append((score, dict(row)))
    ranked.sort(key=lambda pair: pair[0], reverse=True)
    return [row for _, row in ranked]


def save_report(data):
    fields = ("kind", "item", "description", "location", "date")
    if not isinstance(data, dict) or any(not isinstance(data.get(k), str) or not data[k].strip() or len(data[k]) > 500 for k in fields):
        raise ValueError("Complete all fields (maximum 500 characters each).")
    values = [data[k].strip() for k in fields]
    if values[0] not in ("lost", "found"):
        raise ValueError("Choose lost or found.")
    with connect() as db:
        cursor = db.execute("INSERT INTO reports (kind,item,description,location,date) VALUES (?,?,?,?,?)", values)
        return dict(db.execute("SELECT * FROM reports WHERE id=?", (cursor.lastrowid,)).fetchone())


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, data, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def json(self, status, data):
        self.respond(status, json.dumps(data, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in FILES:
            filename, content_type = FILES[path]
            self.respond(200, (ROOT / "static" / filename).read_bytes(), content_type)
        elif path == "/api/reports":
            with connect() as db:
                self.json(200, [dict(row) for row in db.execute("SELECT * FROM reports ORDER BY id DESC")])
        elif path.startswith("/api/matches/") and path.rsplit("/", 1)[-1].isdigit():
            with connect() as db:
                result = find_matches(db, int(path.rsplit("/", 1)[-1]))
                self.json(404 if result is None else 200, {"error": "Report not found."} if result is None else result)
        else:
            self.json(404, {"error": "Not found."})

    def do_POST(self):
        if urlsplit(self.path).path != "/api/reports":
            self.json(404, {"error": "Not found."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16384:
                raise ValueError()
            data = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeDecodeError):
            self.json(400, {"error": "Invalid report."})
            return
        try:
            row = save_report(data)
        except ValueError as error:
            self.json(400, {"error": str(error)})
            return
        self.json(201, row)


if __name__ == "__main__":
    print("FindIt is running at http://127.0.0.1:5000", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 5000), Handler).serve_forever()
