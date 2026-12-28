"""Local interactive simulator and read-only batch inspection."""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

os.environ["LIVE_MODEL"] = "0"
os.environ["LANGSMITH_TRACING"] = "false"
from agent import ASK, INITIAL, MENU, graph, run


class Demo(BaseHTTPRequestHandler):
    def reply(self, data, mime="application/json"):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.reply(Path("dashboard.html").read_bytes(), "text/html")
        elif self.path == "/batch":
            rows, board = run()
            self.reply(
                dict(rows=rows, board=board, initial=INITIAL, menu=MENU, ask=ASK)
            )
        elif self.path in ("/Flow.pdf", "/Integration.pdf"):
            self.reply(Path(self.path[1:]).read_bytes(), "application/pdf")
        elif self.path == "/evidence":
            path = Path("evidence/database.json")
            self.reply(
                json.loads(path.read_text(encoding="utf8")) if path.exists() else {}
            )
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/call" or self.headers.get("Origin") not in (
            "http://localhost:8501",
            "http://127.0.0.1:8501",
        ):
            return self.send_error(403)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 8192:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            key = data["key"] or None
            text = data["text"] if key in ("1", "3") else ""
            if not isinstance(text, str) or key not in ("1", "2", "3", "7", None):
                raise ValueError
            board = data["board"]
            if (
                not isinstance(board, dict)
                or len(board) > 12
                or any(type(v) != int for v in board.values())
            ):
                raise ValueError
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        self.reply(
            graph.invoke(dict(id=101 + len(board), key=key, text=text, board=board))
        )


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 8501), Demo) as server:
        print("RepairDesk running at http://localhost:8501")
        server.serve_forever()
