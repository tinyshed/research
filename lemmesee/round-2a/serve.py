"""Round 2a: the page that people answer on.

    python -I serve.py                                   on this machine, http://127.0.0.1:8765/
    python -I serve.py --host 0.0.0.0 --port 80 --token <random> --data <dir> --answers <dir>
                                                         on a server, http://<address>/<random>/

Under the token's path (or at the root when there is none):

GET  ./                   the page
GET  ./items              items.json
GET  ./glosses            glosses.json, Russian glosses of names that are not English
GET  ./answers?who=NAME   what NAME has answered so far
POST ./answers            {"who": NAME, "id": ..., "answer": "yes" | "no" | "unsure" | null, "seconds": ...};
                          null takes an answer back
GET  ./export?who=NAME    NAME's answers as a file to save

Each person's answers are written to <answers>/NAME.json as they arrive, with the time
each was given, so the page can be closed and opened again. Any other path is a plain 404,
so the address cannot be found without its token. Standard library only.
"""

import argparse
import json
import re
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
NAME = re.compile(r"[a-z0-9а-яё_-]{1,24}")
LOCK = threading.Lock()
MAX_PEOPLE = 40


def who_of(text) -> str | None:
    text = (text or "").strip().lower().replace(" ", "-")
    return text if NAME.fullmatch(text) else None


class Handler(BaseHTTPRequestHandler):
    server_version = "x"
    sys_version = ""

    def send(self, body: bytes, kind: str, code: int = 200, extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def route(self) -> tuple[str, dict] | None:
        """The path under the token and the query, or None when the request is not for us."""
        u = urlparse(self.path)
        prefix = self.server.prefix
        if not u.path.startswith(prefix):
            return None
        return u.path[len(prefix):], parse_qs(u.query)

    def file_of(self, who: str) -> Path:
        return self.server.answers / f"{who}.json"

    def read(self, who: str) -> dict:
        f = self.file_of(who)
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

    def do_GET(self) -> None:  # noqa: N802
        r = self.route()
        if r is None:
            if self.server.prefix != "/" and urlparse(self.path).path + "/" == self.server.prefix:
                self.send(b"", "text/plain", 301, {"Location": self.server.prefix})
            else:
                self.send(b"not found", "text/plain", 404)
            return
        path, query = r
        who = who_of((query.get("who") or [""])[0]) or self.server.default_who
        if path in ("", "index.html"):
            self.send((HERE / "page.html").read_bytes(), "text/html; charset=utf-8")
        elif path == "items":
            self.send((self.server.data / "items.json").read_bytes(), "application/json")
        elif path == "glosses":
            g = self.server.data / "glosses.json"
            self.send(g.read_bytes() if g.exists() else b"{}", "application/json")
        elif path == "answers" and who:
            self.send(json.dumps(self.read(who)).encode(), "application/json")
        elif path == "export" and who:
            body = json.dumps({"who": who, "answers": self.read(who)}, ensure_ascii=False, indent=1).encode()
            self.send(body, "application/json", 200, {"Content-Disposition": f'attachment; filename="answers-{who}.json"'})
        else:
            self.send(b"not found", "text/plain", 404)

    def do_POST(self) -> None:  # noqa: N802
        r = self.route()
        length = int(self.headers.get("Content-Length", 0) or 0)
        if r is None or r[0] != "answers" or not 0 < length <= 2048:
            self.send(b"not found", "text/plain", 404)
            return
        try:
            got = json.loads(self.rfile.read(length))
        except ValueError:
            self.send(b"bad answer", "text/plain", 400)
            return
        who = who_of(got.get("who")) or self.server.default_who
        if not who or got.get("id") not in self.server.known or got.get("answer") not in ("yes", "no", "unsure", None):
            self.send(b"bad answer", "text/plain", 400)
            return
        with LOCK:
            if not self.file_of(who).exists() and len(list(self.server.answers.glob("*.json"))) >= MAX_PEOPLE:
                self.send(b"too many people", "text/plain", 429)
                return
            a = self.read(who)
            if got["answer"] is None:
                a.pop(got["id"], None)
            else:
                seconds = got.get("seconds")
                a[got["id"]] = {"answer": got["answer"], "seconds": seconds if isinstance(seconds, (int, float)) else None,
                                "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            tmp = self.file_of(who).with_suffix(".tmp")
            tmp.write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
            tmp.replace(self.file_of(who))
        self.send(json.dumps({"answered": len(a)}).encode(), "application/json")

    def log_message(self, *args) -> None:
        pass


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("port_positional", nargs="?", type=int, help="the port, as the first version of this script took it")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--token", default="", help="a random word that the address must carry")
    ap.add_argument("--data", type=Path, default=HERE.parent / "corpus" / "round-2a", help="where items.json and glosses.json are")
    ap.add_argument("--answers", type=Path, help="where each person's answers go; <data>/answers by default")
    ap.add_argument("--default-who", default="", help="the name to save under when a request gives none (a page opened "
                                                      "before names were asked for)")
    a = ap.parse_args()
    server = ThreadingHTTPServer((a.host, a.port_positional or a.port), Handler)
    server.default_who = who_of(a.default_who)
    server.prefix = f"/{a.token}/" if a.token else "/"
    server.data = a.data
    server.answers = a.answers or a.data / "answers"
    server.answers.mkdir(parents=True, exist_ok=True)
    server.known = {i["id"] for i in json.loads((a.data / "items.json").read_text(encoding="utf-8"))}
    print(f"http://{a.host}:{server.server_port}{server.prefix}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
