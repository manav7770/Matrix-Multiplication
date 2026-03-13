"""
App server — serves static files + the /api/manim/render endpoint.
"""
from __future__ import annotations

import json
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from manim_bridge import render_manim_preview

WORKSPACE_ROOT = Path(__file__).resolve().parent


class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WORKSPACE_ROOT), **kwargs)

    def _json(self, payload: dict, status: int = HTTPStatus.OK):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/api/manim/render":
            self._json({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            return

        try:
            raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            body = json.loads(raw.decode())

            media_path, media_type = render_manim_preview(
                workspace_root=WORKSPACE_ROOT,
                matrix_a=body["matrixA"],
                matrix_b=body["matrixB"],
                dimension=int(body.get("dimension", 2)),
            )

            self._json({"ok": True, "mediaPath": media_path, "mediaType": media_type})
        except Exception as exc:
            self._json({"ok": False, "error": str(exc)}, HTTPStatus.BAD_REQUEST)


def run(port: int = 8080):
    server = ThreadingHTTPServer(("0.0.0.0", port), AppHandler)
    print(f"✦  Matrix Transform Lab running at  http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    import sys
    p = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run(p)
