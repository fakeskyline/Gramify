import io
from types import SimpleNamespace

import pytest

import gramify.api as api_module
from gramify import Bot, MemoryStorage, SecurityError, TelegramError, Update
from gramify.api import TelegramAPI
from gramify.conversation import ConversationManager
from gramify.utils import chunked, split_message


def _message(text, chat_id=10, user_id=20):
    return Update.from_dict({
        "update_id": 1,
        "message": {
            "message_id": 1,
            "date": 0,
            "chat": {"id": chat_id, "type": "private"},
            "from": {
                "id": user_id,
                "is_bot": False,
                "first_name": "Tester",
            },
            "text": text,
        },
    })


def _conversation_bot():
    bot = Bot.__new__(Bot)
    bot._handlers = []
    bot._middlewares = []
    bot.fsm_storage = MemoryStorage()
    bot._conversation_manager = ConversationManager(bot)
    return bot


def test_bot_conversation_decorator_is_wired_into_dispatch():
    bot = _conversation_bot()
    sent = []
    fallback = []
    bot.send_message = lambda chat_id, text, **kwargs: sent.append(
        (chat_id, text)
    )

    @bot.conversation(commands=["register"])
    def registration(conv):
        name = yield "What is your name?"
        conv.reply(f"Hello, {name}!")

    @bot.message_handler(content_types=["text"])
    def catch_all(message):
        fallback.append(message.text)

    bot._dispatch(_message("/register"))
    bot._dispatch(_message("Alice"))

    assert sent == [(10, "What is your name?"), (10, "Hello, Alice!")]
    assert fallback == []


def test_bot_conversation_cancel_command_is_handled():
    bot = _conversation_bot()
    sent = []
    bot.send_message = lambda chat_id, text, **kwargs: sent.append(
        (chat_id, text)
    )

    @bot.conversation(commands=["register"])
    def registration(conv):
        yield "Step one"

    bot._dispatch(_message("/register"))
    bot._dispatch(_message("/cancel"))

    assert sent == [(10, "Step one"), (10, "Cancelled.")]
    assert bot._conversation_manager.has_active(
        _message("anything")
    ) is False


@pytest.mark.parametrize("explicit, configured", [
    (None, []),
    ([], None),
])
def test_polling_preserves_explicit_empty_allowed_updates(explicit, configured):
    bot = Bot.__new__(Bot)
    bot._running = False
    bot._executor = None
    bot._offset = None
    bot._dedup = SimpleNamespace(seen=lambda update_id: False)
    bot._handlers = [SimpleNamespace(kind="message")]
    bot._allowed_updates_override = configured
    captured = {}

    class API:
        def call(self, method, **params):
            captured.update(params)
            bot._running = False
            return []

    bot.api = API()
    bot.polling(
        timeout=0,
        skip_delete_webhook=True,
        allowed_updates=explicit,
    )
    assert captured["allowed_updates"] == []


def test_multipart_stream_is_read_only_one_byte_past_limit(monkeypatch):
    monkeypatch.setattr(api_module, "MAX_UPLOAD_BYTES", 4)
    stream = io.BytesIO(b"12345")

    with pytest.raises(SecurityError, match="File too large"):
        TelegramAPI._build_multipart({"document": stream}, {})

    assert stream.tell() == 5


@pytest.mark.parametrize("raw", [b"[]", b'"not an object"', b"null"])
def test_api_parse_rejects_non_object_json(raw):
    with pytest.raises(TelegramError, match="expected an object"):
        TelegramAPI._parse(raw)


def test_api_parse_rejects_missing_result_field():
    with pytest.raises(TelegramError, match="missing result"):
        TelegramAPI._parse(b'{"ok": true}')


@pytest.mark.parametrize("limit", [0, -1, 1.5, True])
def test_split_message_rejects_invalid_limits(limit):
    with pytest.raises(ValueError, match="positive integer"):
        split_message("text", limit=limit)


@pytest.mark.parametrize("size", [0, -1, 1.5, True])
def test_chunked_rejects_invalid_sizes(size):
    with pytest.raises(ValueError, match="positive integer"):
        list(chunked([1, 2, 3], size))


def test_conversation_registration_requests_message_updates():
    bot = _conversation_bot()

    @bot.conversation(commands=["register"])
    def registration(conv):
        yield "Name?"

    assert bot._collect_allowed_updates() == ["message"]


def test_multipart_stream_handles_short_reads(monkeypatch):
    monkeypatch.setattr(api_module, "MAX_UPLOAD_BYTES", 8)

    class ShortReader:
        name = "short.bin"

        def __init__(self):
            self.data = b"12345678"

        def read(self, size):
            result = self.data[:1]
            self.data = self.data[1:]
            return result

    fields = TelegramAPI._build_multipart(
        {"document": ShortReader()}, {}
    )
    assert fields["document"][1] == b"12345678"
