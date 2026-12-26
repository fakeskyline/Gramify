import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from .logger import get_logger
from .security import MAX_WEBHOOK_BYTES, constant_time_eq
from .types import Update

log = get_logger("gramify.webhook")


class _WebhookHTTPServer(ThreadingHTTPServer):
    def __init__(self, address, handler, serving_event):
        self._serving_event = serving_event
        super().__init__(address, handler)

    def service_actions(self):
        self._serving_event.set()


class WebhookServer:
    def __init__(self, bot, host="127.0.0.1", port=8080, path="/webhook",
                 secret_token=None, max_bytes=MAX_WEBHOOK_BYTES):
        if secret_token is not None:
            if not isinstance(secret_token, str) or len(secret_token) < 16:
                raise ValueError("secret_token must be a string of at least 16 chars")
        if (not isinstance(max_bytes, int) or isinstance(max_bytes, bool)
                or max_bytes < 1):
            raise ValueError("max_bytes must be a positive integer")
        if not isinstance(path, str) or not path.startswith("/") or "?" in path or "#" in path:
            raise ValueError("path must be an absolute URL path without query or fragment")
        if (not isinstance(port, int) or isinstance(port, bool)
                or not 0 <= port <= 65535):
            raise ValueError("port must be an integer between 0 and 65535")
        if not isinstance(host, str) or not host.strip():
            raise ValueError("host must be a non-empty string")
        self.bot = bot
        self.host = host
        self.port = port
        self.path = path
        self.secret_token = secret_token
        self.max_bytes = max_bytes
        self._server = None
        self._thread = None
        self._lock = threading.RLock()
        self._serving = threading.Event()

    def _make_handler(self):
        bot = self.bot
        expected_path = self.path
        secret = self.secret_token
        max_bytes = self.max_bytes

        class Handler(BaseHTTPRequestHandler):
            server_version = "gramify"
            sys_version = ""

            def do_POST(self):
                if self.path != expected_path:
                    self._reply(404, {"ok": False, "error": "not found"})
                    return

                if secret:
                    got = self.headers.get(
                        "X-Telegram-Bot-Api-Secret-Token", ""
                    )
                    if not constant_time_eq(got, secret):
                        log.warning("webhook forbidden from %s",
                                    self.client_address[0])
                        self._reply(403, {"ok": False, "error": "forbidden"})
                        return

                try:
                    length = int(self.headers.get("Content-Length", "0"))
                except ValueError:
                    self._reply(400, {"ok": False, "error": "bad length"})
                    return

                if length <= 0 or length > max_bytes:
                    self._reply(413, {"ok": False, "error": "payload too large"})
                    return

                raw = self.rfile.read(length)
                if len(raw) != length:
                    self._reply(400, {"ok": False, "error": "incomplete body"})
                    return
                try:
                    data = json.loads(raw)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    self._reply(400, {"ok": False, "error": "bad json"})
                    return

                if (not isinstance(data, dict)
                        or isinstance(data.get("update_id"), bool)
                        or not isinstance(data.get("update_id"), int)):
                    self._reply(400, {"ok": False, "error": "bad update"})
                    return

                try:
                    bot._dispatch(Update.from_dict(data))
                except Exception:
                    log.exception("webhook dispatch failed")
                    self._reply(500, {"ok": False})
                    return

                self._reply(200, {"ok": True})

            def do_GET(self):
                if self.path == "/health":
                    self._reply(200, {"ok": True, "bot": "gramify"})
                else:
                    self._reply(404, {"ok": False})

            def _reply(self, code, payload):
                body = json.dumps(payload).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                log.debug("webhook %s", args[0] if args else "")

        return Handler

    def _serve(self, server):
        try:
            server.serve_forever(poll_interval=0.05)
        finally:
            server.server_close()
            with self._lock:
                if self._server is server:
                    self._server = None
                    self._thread = None
                    self._serving.clear()

    def start(self, blocking=True):
        with self._lock:
            if self._server is not None:
                raise RuntimeError("Webhook server is already running")
            self._serving.clear()
            server = _WebhookHTTPServer(
                (self.host, self.port), self._make_handler(), self._serving
            )
            self._server = server

        log.info("webhook server on %s:%s%s",
                 self.host, self.port, self.path)
        if blocking:
            self._serve(server)
        else:
            thread = threading.Thread(
                target=self._serve, args=(server,), daemon=True
            )
            with self._lock:
                self._thread = thread
            thread.start()

    def stop(self):
        with self._lock:
            server = self._server
            thread = self._thread
        if server is None:
            return

        self._serving.wait()
        server.shutdown()
        if thread is not None and thread is not threading.current_thread():
            thread.join()
        else:
            server.server_close()
            with self._lock:
                if self._server is server:
                    self._server = None
                    self._thread = None
                    self._serving.clear()

    def install(self, public_url):
        if not isinstance(public_url, str):
            raise ValueError("Webhook URL must be an HTTPS URL")
        parsed = urlsplit(public_url)
        if (parsed.scheme != "https" or not parsed.hostname
                or parsed.username is not None or parsed.password is not None
                or parsed.fragment):
            raise ValueError("Webhook URL must be a valid HTTPS URL without credentials or fragment")
        return self.bot.set_webhook(
            url=public_url,
            secret_token=self.secret_token,
            allowed_updates=self.bot._collect_allowed_updates(),
        )