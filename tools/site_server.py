"""Standards studio: serves site/index.html, keeps the comments made on it, and lets the
page create, change and delete the things it shows.

Usage: python3 tools/site_server.py [--port 8767]

What can be edited is what lives in standard/flow/tags.yaml and standard/flow/documents.yaml: tags, tag groups, things,
roles, functions and autonomy levels. Every save copies the file to .history/ first, rebuilds
the page, and is undone if the rebuild fails, so a save can never leave the page broken.
Rules and tiers are not edited here; they stay in standard/rules/*.yaml and maturity-matrix.md.

A comment points at one place on the page. With its text it records what was on screen: the
view, the tier, the tags, the autonomy level, the element under the pointer and where it was.
That is enough for `tools/comment-shots.mjs` to redraw the same screen and cut out the area.
Comments are saved in site-comments.yaml. The server listens on this machine only.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "site" / "index.html"
MAX_BODY = 64 * 1024
MAX_TEXT = 4000
# What the page may send with a comment. Anything else is dropped.
FIELDS = ("text", "view", "tier", "tags", "auto", "agent", "selector", "snippet", "rect", "point", "scroll", "viewport")


# Each kind of thing the page may edit: the file it lives in and the key it sits under there.
KINDS = {
    "tags": ("standard/flow/tags.yaml", "tags"), "groups": ("standard/flow/tags.yaml", "groups"),
    "documents": ("standard/flow/documents.yaml", "documents"), "roles": ("standard/flow/documents.yaml", "roles"),
    "functions": ("standard/flow/documents.yaml", "functions"), "autonomy": ("standard/flow/documents.yaml", "autonomy"),
}
KEY = re.compile(r"[a-z][a-z0-9_-]{0,39}")


class Studio:
    """Changes tags.yaml and documents.yaml one entry at a time, and keeps the page in step."""

    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.lock = threading.Lock()

    def data(self):
        out = {}
        for kind, (name, section) in KINDS.items():
            out[kind] = yaml.safe_load((self.root / name).read_text())[section]
        return out

    def _rebuild(self):
        run = subprocess.run([sys.executable, str(self.root / "tools" / "build_site.py")], capture_output=True, text=True, cwd=self.root)
        return run.returncode == 0, (run.stderr.strip().splitlines() or [run.stdout.strip()])[-1]

    def _write(self, name, change):
        """Apply `change` to the file's contents, keep its opening comment, rebuild; undo on failure."""
        path = self.root / name
        before = path.read_text()
        head = "".join(line for line in before.splitlines(keepends=True)[: next((i for i, line in enumerate(before.splitlines()) if line and not line.startswith("#")), 0)])
        content = yaml.safe_load(before)
        change(content)
        history = self.root / ".history"
        history.mkdir(exist_ok=True)
        shutil.copy2(path, history / f"{Path(name).name}.{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}")
        path.write_text(head + yaml.safe_dump(content, sort_keys=False, allow_unicode=True, width=110))
        ok, message = self._rebuild()
        if not ok:
            path.write_text(before)
            self._rebuild()
            raise ValueError(message)

    def save(self, kind, key, entry, new_key=None):
        if kind not in KINDS:
            raise KeyError(kind)
        new_key = new_key or key
        if not KEY.fullmatch(new_key):
            raise ValueError("a key is lower-case letters, digits, hyphens or underscores, starting with a letter")
        if not isinstance(entry, dict) or not str(entry.get("name", "")).strip():
            raise ValueError("an entry needs a name")
        name, section = KINDS[kind]

        def change(content):
            entries = content[section]
            if new_key != key and new_key in entries:
                raise ValueError(f"{new_key} already exists")
            if new_key != key and key in entries:
                # Keep the entry's place in the file when it is renamed.
                content[section] = {(new_key if k == key else k): (entry if k == key else v) for k, v in entries.items()}
            else:
                entries[new_key] = entry
        with self.lock:
            self._write(name, change)

    def delete(self, kind, key):
        if kind not in KINDS:
            raise KeyError(kind)
        name, section = KINDS[kind]

        def change(content):
            if key not in content[section]:
                raise ValueError(f"{key} does not exist")
            del content[section][key]
        with self.lock:
            self._write(name, change)


class Store:
    """Reads and writes site-comments.yaml. One writer at a time."""

    def __init__(self, path=None):
        self.path = Path(path) if path else ROOT / "standard" / "reviews" / "site-comments.yaml"
        self.lock = threading.Lock()

    def comments(self):
        if not self.path.exists():
            return []
        return (yaml.safe_load(self.path.read_text()) or {}).get("comments", [])

    def _save(self, comments):
        self.path.write_text(yaml.safe_dump({"comments": comments}, sort_keys=False, allow_unicode=True, width=100))

    def add(self, body):
        text = str(body.get("text", "")).strip()
        if not text or len(text) > MAX_TEXT:
            raise ValueError(f"a comment needs 1 to {MAX_TEXT} characters of text")
        with self.lock:
            comments = self.comments()
            number = 1 + max([int(c["id"][1:]) for c in comments], default=0)
            comment = {"id": f"s{number}", "status": "open", "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            comment.update({k: body[k] for k in FIELDS if k in body})
            comment["text"] = text
            self._save(comments + [comment])
        return comment

    def set_status(self, comment_id, status):
        if status not in ("open", "resolved"):
            raise ValueError("status is open or resolved")
        with self.lock:
            comments = self.comments()
            for comment in comments:
                if comment["id"] == comment_id:
                    comment["status"] = status
                    self._save(comments)
                    return comment
        raise KeyError(comment_id)


def make_handler(store, studio):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, body, kind="application/json"):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _body(self):
            length = int(self.headers.get("Content-Length") or 0)
            if not 0 < length <= MAX_BODY:
                raise ValueError("the request body is empty or too large")
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError("the request body is a JSON object")
            return body

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/", "/index.html"):
                # Read on every request, so a rebuild shows on reload.
                self._send(200, PAGE.read_bytes(), "text/html")
            elif path == "/comments":
                self._send(200, store.comments())
            elif path == "/data":
                self._send(200, studio.data())
            else:
                self._send(404, {"error": "not found"})

        def do_POST(self):
            try:
                if self.path == "/comments":
                    return self._send(201, store.add(self._body()))
                match = re.fullmatch(r"/comments/(s\d+)", self.path)
                if match:
                    return self._send(200, store.set_status(match.group(1), self._body().get("status")))
                match = re.fullmatch(r"/entity/([a-z]+)/([^/]+)(/delete)?", self.path)
                if match:
                    kind, key, delete = match.groups()
                    if delete:
                        studio.delete(kind, key)
                    else:
                        body = self._body()
                        studio.save(kind, key, body.get("entry"), body.get("key"))
                    return self._send(200, {"ok": True})
                self._send(404, {"error": "not found"})
            except KeyError:
                self._send(404, {"error": "not found"})
            except (ValueError, json.JSONDecodeError) as error:
                self._send(400, {"error": str(error)})

        def log_message(self, *args):
            pass

    return Handler


def main():
    parser = argparse.ArgumentParser(description="Serve the standards site and keep the comments made on it.")
    parser.add_argument("--port", type=int, default=8767)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(Store(), Studio()))
    print(f"Standards studio at http://127.0.0.1:{args.port}  (comments in site-comments.yaml, earlier versions in .history/)")
    server.serve_forever()


if __name__ == "__main__":
    main()
