import http.client
import json
import logging
import socket

import pytest

import gramify.api as api_module
from gramify import Bot, SecurityError, TelegramError, ValidationError, WebhookServer
from gramify.api import TelegramAPI
from gramify.filters import (
    BaseFilter,
    CallbackDataPrefix,
    ChatId,
    ChatType,
    Command,
    ContentTypes,
    Func,
    InlineQueryText,
    Text,
    UserId,
    _ensure,
    build_named,
)
from gramify.objects import (
    MODEL_REGISTRY,
    TelegramObject,
    model_for,
    object_from_dict,
)
from gramify.types import CallbackQuery, InlineQuery, Message


def make_message(text="/start", chat_type="private", chat_id=10, user_id=20,
                 **extra):
    raw = {
        "message_id": 1,
        "date": 0,
        "chat": {"id": chat_id, "type": chat_type},
        "from": {"id": user_id, "is_bot": False, "first_name": "Tester"},
    }
    if text is not None:
        raw["text"] = text
    raw.update(extra)
    return Message.from_dict(raw)


def test_filter_edge_cases_and_named_builder():
    with pytest.raises(NotImplementedError):
        BaseFilter()("event")
    with pytest.raises(TypeError):
        _ensure(object())
    assert isinstance(_ensure(lambda event: True), Func)
    assert _ensure(Func(lambda event: True)) is not None

    assert Command("start", prefix="!") (make_message("!START"))
    assert not Command("start")(make_message(None))
    assert Text("Exact", ignore_case=False)(make_message("Exact"))
    assert not Text("Exact", ignore_case=False)(make_message("exact"))
    assert ContentTypes("photo")(make_message(None, photo=[{"file_id": "x"}]))
    assert ChatType("private")(make_message())
    assert ChatId(10)(make_message())
    assert UserId(20)(make_message())

    query = InlineQuery.from_dict({
        "id": "q",
        "from": {"id": 20, "is_bot": False, "first_name": "Tester"},
        "query": "Gramify",
    })
    assert InlineQueryText("gramify")(query)
    assert InlineQueryText("Gramify", ignore_case=False)(query)
    assert CallbackDataPrefix("menu:")(
        CallbackQuery.from_dict({
            "id": "cb",
            "from": {"id": 20, "is_bot": False, "first_name": "Tester"},
            "data": "menu:open",
        })
    )
    assert not CallbackDataPrefix("menu:")(
        CallbackQuery.from_dict({"id": "cb", "data": None})
    )

    combined = build_named(
        commands=["start"],
        content_types=["text"],
        chat_types=["private"],
        chat_id=10,
        user_id=20,
        text=" /start ",
        callback_data="ok",
        callback_data_prefix="menu:",
        inline_query_text="query",
        regexp="start",
        func=lambda event: True,
    )
    assert combined is not None
    with pytest.raises(TypeError):
        build_named(unknown_filter=True)


def test_telegram_object_protocol_and_conversion():
    child = TelegramObject(value=1)
    obj = TelegramObject(
        child=child,
        items=[child, {"nested": (child,)}],
        custom=type("Convertible", (), {"to_dict": lambda self: {"ok": True}})(),
    )
    obj.extra = "field"
    assert obj["extra"] == "field"
    assert "extra" in obj
    assert "extra" in dir(obj)
    assert list(obj)
    assert obj.to_dict() == {
        "child": {"value": 1},
        "items": [{"value": 1}, {"nested": [{"value": 1}]}],
        "custom": {"ok": True},
        "extra": "field",
    }
    assert obj == obj.to_dict()
    assert obj == TelegramObject.from_dict(obj.to_dict())
    assert repr(obj).startswith("TelegramObject(")
    assert TelegramObject.from_dict(obj) is obj
    with pytest.raises(TypeError):
        TelegramObject.from_dict([])
    assert model_for("UnknownTelegramObject") is TelegramObject
    assert object_from_dict("Message", None) is None
    assert object_from_dict("Message", child) is child
    assert object_from_dict("Message", "raw-value") == "raw-value"
    assert object_from_dict("BotCommand", {"command": "start"}).command == "start"
    assert len(MODEL_REGISTRY) >= 400


class DispatchBot:
    def __init__(self, fail=False):
        self.updates = []
        self.fail = fail
        self.installed = None

    def _dispatch(self, update):
        if self.fail:
            raise RuntimeError("handler failed")
        self.updates.append(update)

    def _collect_allowed_updates(self):
        return ["message"]

    def set_webhook(self, **kwargs):
        self.installed = kwargs
        return True


def request(server, method, path, body=b"", headers=None):
    connection = http.client.HTTPConnection(
        "127.0.0.1", server._server.server_address[1], timeout=3
    )
    connection.request(method, path, body=body, headers=headers or {})
    response = connection.getresponse()
    status, payload = response.status, response.read()
    connection.close()
    return status, payload


def test_webhook_paths_auth_validation_dispatch_and_health():
    bot = DispatchBot()
    server = WebhookServer(
        bot, host="127.0.0.1", port=0, path="/hook",
        secret_token="sixteen-characters",
    )
    server.start(blocking=False)
    try:
        assert request(server, "POST", "/wrong", b"{}")[0] == 404
        assert request(server, "POST", "/hook", b"{}")[0] == 403
        auth = {"X-Telegram-Bot-Api-Secret-Token": "sixteen-characters"}
        assert request(server, "POST", "/hook", b"", auth)[0] == 413
        assert request(server, "POST", "/hook", b"{}", auth)[0] == 400
        assert request(server, "POST", "/hook", b'{"update_id": 1}', auth)[0] == 200
        assert len(bot.updates) == 1
        assert request(server, "GET", "/health")[0] == 200
        assert request(server, "GET", "/other")[0] == 404
        bot.fail = True
        assert request(server, "POST", "/hook", b'{"update_id": 2}', auth)[0] == 500
    finally:
        server.stop()


def test_webhook_bad_content_length_and_install_validation():
    bot = DispatchBot()
    with pytest.raises(ValueError):
        WebhookServer(bot, secret_token="short")
    server = WebhookServer(bot, host="127.0.0.1", port=0)
    server.start(blocking=False)
    try:
        conn = http.client.HTTPConnection(
            "127.0.0.1", server._server.server_address[1], timeout=3
        )
        conn.putrequest("POST", "/webhook")
        conn.putheader("Content-Length", "not-a-number")
        conn.endheaders(b"x")
        response = conn.getresponse()
        assert response.status == 400
        response.read()
        conn.close()
    finally:
        server.stop()

    with pytest.raises(ValueError):
        server.install("http://example.test/webhook")
    assert server.install("https://example.test/webhook") is True
    assert bot.installed == {
        "url": "https://example.test/webhook",
        "secret_token": None,
        "allowed_updates": ["message"],
    }


class Response:
    def __init__(self, content):
        self.content = content


class Session:
    def __init__(self, response=None, error=None):
        self.response = response or Response(b'{"ok": true, "result": "ok"}')
        self.error = error
        self.calls = []

    def request(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        if self.error:
            raise self.error
        return self.response


def test_api_constructor_request_backends_and_error_paths():
    with pytest.raises(SecurityError):
        TelegramAPI("", http_backend="urllib3")
    with pytest.raises(SecurityError):
        TelegramAPI("token-without-colon")
    with pytest.raises(ValidationError):
        TelegramAPI("123:token", http_backend="invalid")

    api = TelegramAPI.__new__(TelegramAPI)
    api._active_backend = "requests"
    api._requests_session = Session()
    api.connect_timeout = 2
    api.timeout = 3
    assert api._request("POST", "https://example.test", body=b"{}", headers={}) == (
        b'{"ok": true, "result": "ok"}'
    )
    api._requests_session = Session(error=api_module.requests.RequestException("offline"))
    with pytest.raises(TelegramError, match="HTTP error"):
        api._request("POST", "https://example.test")

    api = TelegramAPI.__new__(TelegramAPI)
    api._active_backend = "urllib3"
    api._requested_backend = "urllib3"
    api._http = type("Pool", (), {
        "request": lambda self, *a, **kw: type("R", (), {"data": b"ok"})()
    })()
    assert api._request("GET", "https://example.test") == b"ok"


def test_api_call_json_multipart_and_requests_field_split():
    api = TelegramAPI.__new__(TelegramAPI)
    api.base_url = "https://api.example/bot123:token"
    api._request = lambda method, url, **kwargs: (
        b'{"ok": true, "result": {"sent": true}}'
    )
    assert api.call("send_message", chat_id=1, text="hi") == {"sent": True}

    api = TelegramAPI.__new__(TelegramAPI)
    api.base_url = "https://api.example/bot123:token"
    api._request = lambda method, url, **kwargs: (
        b'{"ok": true, "result": true}'
    )
    assert api.call("send_photo", files={"photo": b"data"}, chat_id=1) is True

    session = Session()
    api = TelegramAPI.__new__(TelegramAPI)
    api._requests_session = session
    api.connect_timeout = 2
    api.timeout = 3
    api._requests_call(
        "POST", "https://example.test",
        fields={"caption": "hello", "photo": ("photo.bin", b"data")},
    )
    _, _, kwargs = session.calls[-1]
    assert kwargs["data"] == {"caption": "hello"}
    assert kwargs["files"] == {"photo": ("photo.bin", b"data")}

def test_fastpath_import_falls_back_when_native_extension_is_missing(monkeypatch):
    import builtins
    import importlib
    import gramify._fastpath as fastpath

    original_import = builtins.__import__

    def without_native(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "_native" and level == 1:
            raise ImportError("native extension unavailable")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", without_native)
    importlib.reload(fastpath)
    assert fastpath._native_camel_case is None
    assert fastpath.camel_case("send_message") == "sendMessage"
