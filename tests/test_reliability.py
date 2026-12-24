import http.client
import json
import threading
import time

import pytest

from gramify import Bot, WebhookServer
from gramify.api import TelegramAPI
from gramify.exceptions import TelegramError, ValidationError


class _PollingAPI:
    def __init__(self, bot):
        self.bot = bot
        self.closed = False
        self.calls = 0

    def call(self, method, **params):
        if method == "get_me":
            return {"id": 1, "is_bot": True, "first_name": "Test"}
        if method == "getUpdates":
            self.calls += 1
            self.bot._running = False
            return [{
                "update_id": 1,
                "message": {
                    "message_id": 1,
                    "date": 1,
                    "chat": {"id": 1, "type": "private"},
                },
            }]
        raise AssertionError(method)

    def close(self):
        self.closed = True


class _Storage:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


def test_polling_waits_for_active_handlers_before_closing_resources():
    bot = Bot.__new__(Bot)
    bot._running = False
    bot._executor = None
    bot._me = None
    bot._offset = None
    bot._handlers = []
    bot._middlewares = []
    bot._allowed_updates_override = None
    from gramify.bot import _DedupCache
    bot._dedup = _DedupCache()
    storage = _Storage()
    api = _PollingAPI(bot)
    bot.api = api
    bot.fsm_storage = storage

    entered = threading.Event()
    release = threading.Event()
    completed = threading.Event()

    def dispatch(update):
        entered.set()
        assert release.wait(3)
        completed.set()

    bot._dispatch = dispatch
    runner = threading.Thread(
        target=lambda: bot.run_polling(
            skip_delete_webhook=True, workers=2, allowed_updates=[], timeout=0
        )
    )
    runner.start()

    assert entered.wait(2)
    time.sleep(0.05)
    assert runner.is_alive()
    assert not api.closed
    assert not storage.closed

    release.set()
    runner.join(3)
    assert not runner.is_alive()
    assert completed.is_set()
    assert api.closed
    assert storage.closed


class _WebhookBot:
    def __init__(self):
        self.updates = []

    def _dispatch(self, update):
        self.updates.append(update)


def _post(server, body):
    port = server._server.server_address[1]
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    connection.request(
        "POST", "/webhook", body=body,
        headers={"Content-Length": str(len(body)),
                 "Content-Type": "application/json"},
    )
    response = connection.getresponse()
    result = response.status, response.read()
    connection.close()
    return result


def test_webhook_rejects_invalid_utf8_and_invalid_json():
    server = WebhookServer(_WebhookBot(), host="127.0.0.1", port=0)
    server.start(blocking=False)
    try:
        assert _post(server, b"\xff")[0] == 400
        assert _post(server, b"{not-json")[0] == 400
    finally:
        server.stop()


def test_webhook_rejects_oversized_payload_and_repeated_start():
    server = WebhookServer(
        _WebhookBot(), host="127.0.0.1", port=0, max_bytes=16
    )
    server.start(blocking=False)
    with pytest.raises(RuntimeError, match="already running"):
        server.start(blocking=False)
    try:
        assert _post(server, b"x" * 17)[0] == 413
    finally:
        server.stop()


def test_webhook_can_restart_after_stop():
    server = WebhookServer(_WebhookBot(), host="127.0.0.1", port=0)
    server.start(blocking=False)
    server.stop()
    assert server._server is None
    server.start(blocking=False)
    try:
        assert _post(server, b"{}")[0] == 400
    finally:
        server.stop()


class _FakeHTTPResponse:
    def __init__(self, body, status=200, content_type="application/octet-stream"):
        self.body = body
        self.status = status
        self.headers = {"Content-Type": content_type}
        self.released = False

    def read(self, size=-1):
        body, self.body = self.body, b""
        return body

    def release_conn(self):
        self.released = True


class _FakePool:
    def __init__(self, response):
        self.response = response

    def request(self, *args, **kwargs):
        return self.response


class _FakeRequestsResponse:
    def __init__(self, body, status=200, content_type="application/octet-stream"):
        self.body = body
        self.status_code = status
        self.headers = {"Content-Type": content_type}
        self.closed = False

    @property
    def content(self):
        return self.body

    def iter_content(self, chunk_size):
        yield self.body

    def close(self):
        self.closed = True


class _FakeRequestsSession:
    def __init__(self, response):
        self.response = response

    def get(self, *args, **kwargs):
        return self.response


def _bare_api(backend):
    api = TelegramAPI.__new__(TelegramAPI)
    api.file_url = "https://example.test/file"
    api.connect_timeout = 1
    api.timeout = 1
    api._active_backend = backend
    api._requested_backend = backend
    return api


@pytest.mark.parametrize("backend", ["urllib3", "requests"])
def test_stream_file_raises_telegram_error_for_api_error_response(backend):
    body = json.dumps({
        "ok": False, "error_code": 404, "description": "File not found"
    }).encode()
    api = _bare_api(backend)

    if backend == "urllib3":
        response = _FakeHTTPResponse(
            body, status=404, content_type="application/json"
        )
        api._http = _FakePool(response)
    else:
        response = _FakeRequestsResponse(
            body, status=404, content_type="application/json"
        )
        api._requests_session = _FakeRequestsSession(response)

    with pytest.raises(TelegramError, match="File download failed"):
        list(api.stream_file("missing/file"))

    if backend == "urllib3":
        assert response.released
    else:
        assert response.closed


@pytest.mark.parametrize("backend", ["urllib3", "requests"])
def test_stream_file_yields_successful_download(backend):
    api = _bare_api(backend)
    response_body = b"file-bytes"

    if backend == "urllib3":
        response = _FakeHTTPResponse(response_body)
        api._http = _FakePool(response)
    else:
        response = _FakeRequestsResponse(response_body)
        api._requests_session = _FakeRequestsSession(response)

    assert b"".join(api.stream_file("valid/file")) == response_body
    if backend == "urllib3":
        assert response.released
    else:
        assert response.closed


class _PollAPI:
    def __init__(self):
        self.calls = []

    def call(self, method, **params):
        self.calls.append((method, params))
        return {
            "message_id": 1,
            "date": 1,
            "chat": {"id": 1, "type": "private"},
        }


def _poll_bot():
    bot = Bot.__new__(Bot)
    bot.api = _PollAPI()
    bot.parse_mode = None
    bot.disable_web_page_preview = None
    return bot


@pytest.mark.parametrize("question", ["", "q" * 301])
def test_send_poll_rejects_invalid_question(question):
    with pytest.raises(ValidationError):
        _poll_bot().send_poll(1, question, ["Yes", "No"])


@pytest.mark.parametrize("options", [[], ["Only one"], ["x"] * 13])
def test_send_poll_rejects_invalid_option_count(options):
    with pytest.raises(ValidationError):
        _poll_bot().send_poll(1, "Question", options)


def test_send_poll_rejects_overlong_option_and_explanation():
    with pytest.raises(ValidationError):
        _poll_bot().send_poll(1, "Question", ["x" * 101, "No"])
    with pytest.raises(ValidationError):
        _poll_bot().send_poll(
            1, "Question", ["Yes", "No"], explanation="x" * 201
        )


def test_send_poll_validates_correct_option_and_preserves_text():
    bot = _poll_bot()
    with pytest.raises(ValidationError):
        bot.send_poll(
            1, "Question", ["Yes", "No"], correct_option_id=0
        )
    with pytest.raises(ValidationError):
        bot.send_poll(
            1, "Question", ["Yes", "No"], type="quiz", correct_option_id=2
        )
    with pytest.raises(ValidationError, match="must be an integer"):
        bot.send_poll(
            1, "Question", ["Yes", "No"], type="quiz",
            correct_option_id="not-an-index"
        )

    bot.send_poll(
        1, "Question", ["Yes", "No"], type="quiz", correct_option_id=1
    )
    params = bot.api.calls[-1][1]
    assert params["question"] == "Question"
    assert params["options"] == [{"text": "Yes"}, {"text": "No"}]
    assert params["correct_option_id"] == 1
