import json, os, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from rss_monitor import snapshot

_cache = {"at": 0, "data": None}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/health"):
            body = json.dumps({"ok": True, "service": "rss-robot"}).encode()
        else:
            if _cache["data"] is None or time.time() - _cache["at"] > 120:
                _cache["data"] = snapshot()
                _cache["at"] = time.time()
            body = json.dumps(_cache["data"], ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, fmt, *args):
        print(fmt % args, flush=True)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"rss-robot listening on 0.0.0.0:{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
