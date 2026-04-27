#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""StockSage-Local local web dashboard server.

Runs on localhost only. No external exposure (PRD P1 — local-only).
Stdlib-only HTTP — no FastAPI/uvicorn dependency until the data layer
demands it. The dashboard is a thin UI: three fixed control buttons plus a
universal chat field. All other features are accessed by typing intent.

Endpoints:
    GET  /                     → static dashboard HTML
    GET  /static/<file>        → static assets (CSS/JS)
    GET  /api/menu             → product execution mode menu (Smart Router)
    GET  /api/state            → SOT summary (read-only)
    GET  /api/chat             → recent chat history
    POST /api/chat             → append a chat message; returns ack envelope
    POST /api/control          → start/stop/pause control intents

Why stdlib: the dashboard must boot on a fresh Windows install with only a
base Python toolchain. PyYAML is optional (state read returns degraded
summary if absent). When the data layer needs heavier serving (websocket,
streaming charts), this module migrates to FastAPI without changing the
client contract.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
PROJECT_ROOT = HERE.parent
STATIC_DIR = HERE / "static"

sys.path.insert(0, str(PROJECT_ROOT / ".claude" / "hooks" / "scripts"))
sys.path.insert(0, str(HERE))

import start_router  # type: ignore[import-not-found]  # noqa: E402
from state import (  # type: ignore[import-not-found]  # noqa: E402
    SOT_PATH,
    append_chat,
    read_chat,
    state_summary,
)

LOG = logging.getLogger("stocksage.dashboard")

# Rotate stdout/stderr to UTF-8 on Windows for safe Korean output.
for _stream in (sys.stdout, sys.stderr):
    _reconf = getattr(_stream, "reconfigure", None)
    if callable(_reconf):
        try:
            _reconf(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            pass

ALLOWED_CONTROL_INTENTS = {"start", "stop", "pause", "resume"}
MAX_CHAT_LEN = 4000

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".ico": "image/x-icon",
}


class DashboardHandler(BaseHTTPRequestHandler):
    server_version = "StockSageDashboard/0.1"

    # Suppress the default verbose request log; we use structured logging.
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        LOG.debug("%s - %s", self.address_string(), format % args)

    # ---- routing ---------------------------------------------------------

    def do_GET(self) -> None:  # noqa: N802 (BaseHTTPRequestHandler API)
        if self.path == "/" or self.path == "/index.html":
            self._serve_static("index.html")
            return
        if self.path.startswith("/static/"):
            self._serve_static(self.path[len("/static/"):])
            return
        if self.path == "/api/menu":
            self._serve_json(self._menu_payload())
            return
        if self.path == "/api/state":
            self._serve_json(state_summary())
            return
        if self.path == "/api/chat":
            self._serve_json({"messages": read_chat()})
            return
        self._send_error(HTTPStatus.NOT_FOUND, "not found")

    def do_POST(self) -> None:  # noqa: N802
        if self.path == "/api/chat":
            self._handle_chat()
            return
        if self.path == "/api/control":
            self._handle_control()
            return
        self._send_error(HTTPStatus.NOT_FOUND, "not found")

    # ---- handlers --------------------------------------------------------

    def _menu_payload(self) -> dict[str, Any]:
        sot_path = SOT_PATH if SOT_PATH.exists() else None
        return start_router.build_menu(sot_path)

    def _handle_chat(self) -> None:
        body = self._read_json()
        if body is None:
            return
        message = body.get("message", "")
        if not isinstance(message, str) or not message.strip():
            self._send_error(HTTPStatus.BAD_REQUEST, "message is required")
            return
        if len(message) > MAX_CHAT_LEN:
            self._send_error(HTTPStatus.BAD_REQUEST, f"message exceeds {MAX_CHAT_LEN} chars")
            return

        user_entry = append_chat(message.strip(), role="user")

        # If the message is a start trigger, route to product execution mode
        # immediately rather than handing off to the LLM. This makes the
        # "시작" → menu path deterministic and instant.
        if start_router.is_start_command(message.strip()):
            menu = self._menu_payload()
            ack_text = (
                "Product Execution Mode 메뉴를 열었습니다. "
                "사용자 안내 모드부터 시작하거나, 원하는 기능을 자연어로 입력하세요."
            )
            assistant_entry = append_chat(ack_text, role="assistant")
            self._serve_json({
                "user": user_entry,
                "assistant": assistant_entry,
                "action": "open_menu",
                "menu": menu,
            })
            return

        # Default path: acknowledge receipt. The actual LLM call is performed
        # by Claude Code in the surrounding harness; the dashboard is a thin
        # UI and does not embed an LLM client.
        ack_text = (
            "메시지를 받았습니다. 이 화면은 얇은 UI 계층이며, 실제 응답은 "
            "Claude Code 워크플로우가 처리합니다. 워크플로우가 실행 중이 아니면 "
            "먼저 '시작'이라고 입력하거나 Start 버튼을 누르세요."
        )
        assistant_entry = append_chat(ack_text, role="assistant")
        self._serve_json({
            "user": user_entry,
            "assistant": assistant_entry,
            "action": "ack",
        })

    def _handle_control(self) -> None:
        body = self._read_json()
        if body is None:
            return
        intent = body.get("intent")
        if intent not in ALLOWED_CONTROL_INTENTS:
            self._send_error(
                HTTPStatus.BAD_REQUEST,
                f"intent must be one of {sorted(ALLOWED_CONTROL_INTENTS)}",
            )
            return
        # Persist as a chat-side log so Claude Code / the workflow can pick it up.
        log_msg = f"[control] intent={intent}"
        append_chat(log_msg, role="system")
        self._serve_json({"ok": True, "intent": intent})

    # ---- helpers ---------------------------------------------------------

    def _serve_static(self, rel: str) -> None:
        # Defense in depth — refuse traversal even though the dispatch path
        # only ever reaches here for /static/<rel> or the root index.
        rel_path = Path(rel)
        if rel_path.is_absolute() or ".." in rel_path.parts:
            self._send_error(HTTPStatus.BAD_REQUEST, "invalid path")
            return
        target = (STATIC_DIR / rel_path).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())):
            self._send_error(HTTPStatus.BAD_REQUEST, "invalid path")
            return
        if not target.is_file():
            self._send_error(HTTPStatus.NOT_FOUND, "not found")
            return
        suffix = target.suffix.lower()
        ctype = CONTENT_TYPES.get(suffix, "application/octet-stream")
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _serve_json(self, payload: Any, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any] | None:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 1_000_000:
            self._send_error(HTTPStatus.BAD_REQUEST, "invalid Content-Length")
            return None
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_error(HTTPStatus.BAD_REQUEST, "invalid JSON")
            return None
        if not isinstance(payload, dict):
            self._send_error(HTTPStatus.BAD_REQUEST, "JSON object required")
            return None
        return payload

    def _send_error(self, status: HTTPStatus, message: str) -> None:
        self._serve_json({"error": message}, status=status)


def serve(host: str, port: int) -> None:
    if host not in {"127.0.0.1", "localhost", "::1"}:
        # PRD P1: local-only. Refuse non-loopback bind to make accidental
        # exposure impossible.
        raise SystemExit(f"refusing to bind to non-loopback host {host!r} (P1: local-only)")
    httpd = ThreadingHTTPServer((host, port), DashboardHandler)
    LOG.info("StockSage-Local dashboard on http://%s:%d", host, port)
    print(f"StockSage-Local dashboard listening on http://{host}:{port}", flush=True)
    print("Ctrl+C to stop.", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="StockSage-Local dashboard server")
    parser.add_argument("--host", default="127.0.0.1", help="loopback host (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="port (default 8765)")
    parser.add_argument("--log-level", default="INFO")
    args = parser.parse_args(argv)
    logging.basicConfig(level=args.log_level.upper(), format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    serve(args.host, args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
