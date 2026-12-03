"""Serve the Kestrine launch page and collect email signups using the standard library."""

import argparse
from contextlib import closing
from functools import partial
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import re
import sqlite3
from urllib.parse import parse_qs, urlsplit


SITE = Path(__file__).resolve().parent
INDEX = SITE / "index.html"
PUBLIC_ASSETS = {
    "/assets/" + path.name: path
    for path in (SITE / "assets").iterdir()
    if path.is_file() and path.suffix.lower() in {".jpg", ".png"}
}
LOCAL_MODE = b'data-storage="device"'
SHARED_MODE = b'data-storage="server"'
DOMAIN_LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
EMAIL = re.compile(
    r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@" + DOMAIN_LABEL + r"(?:\." + DOMAIN_LABEL + r")*",
    re.IGNORECASE | re.ASCII,
)


def prepare_database(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(
            """CREATE TABLE IF NOT EXISTS waitlist (
                email TEXT PRIMARY KEY COLLATE NOCASE,
                joined_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
            )"""
        )


def save_email(path, email):
    # The unique key also makes simultaneous submissions and retries idempotent.
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        db.execute("INSERT INTO waitlist(email) VALUES (?) ON CONFLICT(email) DO NOTHING", (email,))


class LaunchHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, database, **kwargs):
        self.database = database
        super().__init__(*args, **kwargs)

    def reply(self, status, body, content_type, *, head_only=False):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store" if content_type.startswith(("application/json", "text/html")) else "no-cache")
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def json_reply(self, status, **payload):
        self.reply(status, json.dumps(payload).encode(), "application/json; charset=utf-8")

    def page_or_asset(self, head_only=False):
        url = urlsplit(self.path)
        if url.path in ("/", "/index.html"):
            body = INDEX.read_bytes().replace(LOCAL_MODE, SHARED_MODE, 1)
            if parse_qs(url.query).get("joined") == ["1"]:
                body = body.replace(
                    b"<!-- signup-receipt -->",
                    b'<p class="signup-receipt" role="status">You&#8217;re on the Kestrine Cold Brew waitlist.</p>',
                    1,
                )
            self.reply(HTTPStatus.OK, body, "text/html; charset=utf-8", head_only=head_only)
            return
        asset = PUBLIC_ASSETS.get(url.path)
        if asset:
            content_type = mimetypes.guess_type(asset.name)[0] or "application/octet-stream"
            self.reply(HTTPStatus.OK, asset.read_bytes(), content_type, head_only=head_only)
            return
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_GET(self):
        self.page_or_asset()

    def do_HEAD(self):
        self.page_or_asset(head_only=True)

    def do_POST(self):
        if urlsplit(self.path).path != "/api/waitlist":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if not 0 < length <= 4096:
            self.json_reply(HTTPStatus.BAD_REQUEST, error="Invalid signup request.")
            return
        media_type = self.headers.get_content_type()
        try:
            text = self.rfile.read(length).decode("utf-8")
            if media_type == "application/json":
                payload = json.loads(text)
                email = payload.get("email") if isinstance(payload, dict) else None
            elif media_type == "application/x-www-form-urlencoded":
                email = parse_qs(text).get("email", [""])[0]
            else:
                self.json_reply(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, error="Unsupported form format.")
                return
        except (UnicodeDecodeError, ValueError):
            self.json_reply(HTTPStatus.BAD_REQUEST, error="Invalid signup request.")
            return

        email = email.strip() if isinstance(email, str) else ""
        if len(email) > 254 or not EMAIL.fullmatch(email):
            self.json_reply(HTTPStatus.UNPROCESSABLE_ENTITY, error="Enter a valid email address.")
            return
        try:
            save_email(self.database, email)
        except sqlite3.Error:
            self.json_reply(HTTPStatus.SERVICE_UNAVAILABLE, error="Please try again.")
            return

        if media_type == "application/x-www-form-urlencoded":
            self.send_response(HTTPStatus.SEE_OTHER)
            self.send_header("Location", "/?joined=1#waitlist")
            self.send_header("Content-Length", "0")
            self.end_headers()
        else:
            self.json_reply(HTTPStatus.OK, subscribed=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--database", type=Path, default=SITE.parent / "kestrine-waitlist.sqlite3")
    args = parser.parse_args()
    prepare_database(args.database)
    handler = partial(LaunchHandler, database=args.database)
    with ThreadingHTTPServer((args.host, args.port), handler) as server:
        print(f"Kestrine Cold Brew is at http://{args.host}:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
