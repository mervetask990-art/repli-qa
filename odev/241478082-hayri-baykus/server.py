#!/usr/bin/env python3
"""Baykuş Hayri yerel sunucusu (yalnızca standart kütüphane).

  python server.py            -> http://127.0.0.1:8000
  GET /api/route?q=...        -> SPEC §3 JSON sözleşmesi
Diğer yollar: index.html, catalog.json ve klipler/ statik olarak sunulur.
.env, src/ ve tests/ dışarıya kapalıdır.
"""

from __future__ import annotations

import json
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "src"))

from router import Router  # noqa: E402

ROUTER = Router()
BLOCKED = ("/.env", "/src/", "/tests/", "/.git")


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/api/route":
            res = ROUTER.route(parse_qs(url.query).get("q", [""])[0])
            body = json.dumps(res, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            print(f"[route] {res['latency_ms']:8.2f} ms  {res['layer']:8s} {res['clip_id']}")
            return
        if any(url.path.startswith(p) for p in BLOCKED):
            self.send_error(404)
            return
        super().do_GET()

    def log_message(self, fmt, *args):   # statik dosya loglarını sustur
        pass


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    port = int(os.environ.get("PORT", "8000"))
    mode = f"hibrit (LLM: {ROUTER.llm.model})" if ROUTER.llm else "kural + güvenli fallback (LLM anahtarı yok)"
    print(f"Baykuş Hayri -> http://127.0.0.1:{port}   mod: {mode}")
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(HERE))).serve_forever()
