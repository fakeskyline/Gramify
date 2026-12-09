import json
import pytest
import urllib3
from gramify.api import TelegramAPI, _camel
from gramify.exceptions import TelegramError

class FakeResponse:
    def __init__(self, data):
        self.content = self.data = data

class BlockedPool:
    def request(self, *args, **kwargs):
        raise urllib3.exceptions.HTTPError("simulated transport failure")
    def clear(self):
        pass

class FallbackSession:
    def __init__(self):
        self.calls = []
    def request(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        return FakeResponse(json.dumps({"ok": True, "result": {"id": 42}}).encode())
    def close(self):
        pass

def test_camel_case():
    assert _camel("get_me") == "getMe"
    assert _camel("send_message") == "sendMessage"

def test_auto_fallback(monkeypatch):
    api = TelegramAPI("123:token", http_backend="auto")
    fake = FallbackSession()
    monkeypatch.setattr(api, "_http", BlockedPool())
    def activate():
        api._requests_session = fake
        api._active_backend = "requests"
    monkeypatch.setattr(api, "_activate_requests", activate)
    assert api.call("get_me") == {"id": 42}
    assert api._active_backend == "requests"
    assert fake.calls[0][0] == "POST"
    api.close()

def test_forced_urllib3_no_fallback(monkeypatch):
    api = TelegramAPI("123:token", http_backend="urllib3")
    monkeypatch.setattr(api, "_http", BlockedPool())
    with pytest.raises(TelegramError):
        api.call("get_me")
    api.close()

def test_invalid_backend():
    with pytest.raises(Exception):
        TelegramAPI("123:token", http_backend="unknown")
