import io
import logging
from types import SimpleNamespace

import pytest

import gramify._fastpath as fastpath
from gramify import (
    BaseMiddleware,
    Bot,
    DisabledButton,
    ForceReply,
    InlineKeyboardBuilder,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    LoggingMiddleware,
    RemoveKeyboard,
    ReplyKeyboardMarkup,
    SecurityError,
    TelegramError,
    ThrottlingMiddleware,
    TimingMiddleware,
    ValidationError,
    chunked,
    escape_html,
    escape_markdown,
    quiet,
    safe_text,
    setup_logging,
    split_message,
    truncate,
    user_mention,
)
from gramify.api import TelegramAPI, _serialize
from gramify.logger import get_logger
from gramify.types import InlineQueryResultArticle


MESSAGE = {
    "message_id": 1,
    "date": 0,
    "chat": {"id": 55, "type": "private"},
    "text": "ok",
}


class RecordingAPI:
    def __init__(self, result=None):
        self.calls = []
        self.result = result if result is not None else dict(MESSAGE)
        self.closed = False

    def call(self, method, **params):
        self.calls.append((method, params))
        return self.result

    def close(self):
        self.closed = True


def make_bot():
    bot = Bot("123:token")
    fake = RecordingAPI()
    bot.api.close()
    bot.api = fake
    return bot, fake


def test_fastpath_python_and_native_paths(monkeypatch):
    monkeypatch.setattr(fastpath, "_native_camel_case", None)
    assert fastpath.camel_case("send_message") == "sendMessage"
    monkeypatch.setattr(fastpath, "_native_camel_case", lambda value: "native")
    assert fastpath.camel_case("send_message") == "native"


def test_keyboard_button_validation_and_serialization():
    with pytest.raises(ValidationError):
        InlineKeyboardButton("")
    with pytest.raises(ValidationError):
        InlineKeyboardButton("go", url="javascript:alert(1)")
    with pytest.raises(ValidationError):
        InlineKeyboardButton("go", style="unknown")

    button = InlineKeyboardButton(
        "x" * 70,
        callback_data="ok",
        url=None,
        icon_custom_emoji_id="emoji",
        style="success",
        disabled=DisabledButton(),
        custom_field={"nested": True},
    )
    data = button.to_dict()
    assert len(data["text"]) == 64
    assert data["callback_data"] == "ok"
    assert data["style"] == "success"
    assert data["disabled"] == {}
    assert data["custom_field"] == {"nested": True}
    assert DisabledButton().to_dict() == {}


def test_keyboard_markup_builder_and_reply_objects():
    inline = InlineKeyboardMarkup(force_reply=True).row(
        InlineKeyboardButton("A", callback_data="a"),
        {"text": "B", "callback_data": "b"},
    )
    assert inline.to_dict()["force_reply"] is True
    assert len(list(inline)) == 1

    builder = InlineKeyboardBuilder().button("one", callback_data="1")
    builder.add(InlineKeyboardButton("two", callback_data="2"))
    builder.grid(
        [InlineKeyboardButton(str(i), callback_data=str(i)) for i in range(3)],
        columns=2,
    )
    assert len(builder.build().to_dict()["inline_keyboard"]) == 4
    with pytest.raises(ValidationError):
        InlineKeyboardBuilder().grid([], columns=0)

    reply = ReplyKeyboardMarkup(
        input_field_placeholder="x" * 80,
        is_persistent=True,
        force_reply=True,
    ).add(KeyboardButton("Share", request_contact=True))
    data = reply.to_dict()
    assert data["is_persistent"] is True
    assert len(data["input_field_placeholder"]) == 64
    assert data["keyboard"][0][0]["request_contact"] is True
    assert ForceReply(True, "Name").to_dict()["force_reply"] is True
    assert RemoveKeyboard(True).to_dict()["remove_keyboard"] is True
    assert KeyboardButton("X", style="danger").to_dict()["style"] == "danger"
    with pytest.raises(ValidationError):
        KeyboardButton("X", style="invalid")


def test_utils_helpers_cover_edge_cases():
    assert safe_text(None) is None
    assert safe_text("<x>") == "&lt;x&gt;"
    assert safe_text("a.b", "MarkdownV2") == r"a\.b"
    assert safe_text("a.b", "other") == "a.b"
    assert escape_html("&<>") == "&amp;&lt;&gt;"
    assert escape_markdown("_x") == r"\_x"
    assert list(chunked(range(5), 2)) == [[0, 1], [2, 3], [4]]
    assert split_message("abcdefgh", limit=3) == ["abc", "def", "gh"]
    assert truncate("abcdef", 4) == "abc…"
    assert truncate("abc", 4) == "abc"
    assert truncate("abcdef", 2, suffix="") == "ab"
    user = SimpleNamespace(id=9, first_name="A&B", last_name="User", username="tester")
    assert user_mention(user) == '<a href="tg://user?id=9">A&amp;B User</a>'
    assert user_mention(user, html=False) == "@tester"
    user.username = None
    assert user_mention(user, html=False) == "A&B User"


def test_logger_redacts_and_quiet_changes_level(capsys):
    logger = setup_logging(level=logging.DEBUG, fmt="%(message)s")
    logger.warning("token %s", "123456:abcdefghijklmnopqrstuvwxyz")
    output = capsys.readouterr().out
    assert "123456:abcdefghijklmnopqrstuvwxyz" not in output
    assert "***REDACTED***" in output
    assert get_logger("gramify.child").name == "gramify.child"
    quiet()
    assert logger.level == logging.CRITICAL
    setup_logging(level=logging.INFO, redact_secrets=False)


def test_middlewares_success_exception_throttle_and_timing(monkeypatch):
    event = SimpleNamespace(from_user=SimpleNamespace(id=7))
    def handler(item, data):
        return ("ok", item, data)

    assert BaseMiddleware()(handler, event, {})[0] == "ok"

    records = []
    logger = SimpleNamespace(
        debug=lambda *args: records.append(("debug", args)),
        exception=lambda *args: records.append(("exception", args)),
        warning=lambda *args: records.append(("warning", args)),
    )
    logging_mw = LoggingMiddleware(logger)
    assert logging_mw(handler, event, {})[0] == "ok"
    with pytest.raises(RuntimeError):
        logging_mw(lambda *_: (_ for _ in ()).throw(RuntimeError("bad")), event, {})
    assert any(item[0] == "exception" for item in records)

    ticks = iter([100.0, 100.8])
    monkeypatch.setattr("gramify.middleware.time.perf_counter", lambda: next(ticks))
    TimingMiddleware(logger, threshold=0.5)(handler, event, {})
    assert any(item[0] == "warning" for item in records)

    times = iter([10.0, 10.1, 11.0, 11.6])
    monkeypatch.setattr("gramify.middleware.time.monotonic", lambda: next(times))
    throttle = ThrottlingMiddleware(rate=0.5, cleanup_every=2)
    calls = []
    def callback(*_):
        calls.append("called")
        return True
    assert throttle(callback, event, {}) is True
    assert throttle(callback, event, {}) is None
    assert throttle(callback, event, {}) is True
    no_user = SimpleNamespace(from_user=None)
    assert throttle(callback, no_user, {}) is True
    assert len(calls) == 3


def test_bot_wrappers_and_defaults():
    bot, api = make_bot()
    markup = InlineKeyboardMarkup().row(InlineKeyboardButton("go", callback_data="go"))
    bot.parse_mode = "HTML"
    bot.disable_web_page_preview = True
    bot.send_message(55, "hello", reply_markup=markup)
    method, params = api.calls[-1]
    assert method == "send_message"
    assert params["parse_mode"] == "HTML"
    assert params["disable_web_page_preview"] is True
    assert params["reply_markup"]["inline_keyboard"]

    bot.send_long_message(55, "one\ntwo\nthree", limit=5)
    assert api.calls[-1][0] == "send_message"
    bot.send_message_draft(55, 1, "draft")
    assert api.calls[-1][0] == "send_message_draft"
    with pytest.raises(ValidationError):
        bot.send_message_draft(-55, 1, "draft")
    with pytest.raises(ValidationError):
        bot.send_message_draft(55, 0, "draft")

    with pytest.raises(ValidationError):
        bot.send_ephemeral_message(55, "private", receiver_user_id=7)
    with pytest.raises(ValidationError):
        bot.send_ephemeral_message(-55, "private")
    bot.send_ephemeral_message(-55, "private", receiver_user_id="7")
    assert api.calls[-1][1]["ephemeral_message_parameters"]["receiver_user_id"] == 7
    bot.send_ephemeral_message(-55, "private", callback_query_id="q")
    assert api.calls[-1][1]["ephemeral_message_parameters"]["callback_query_id"] == "q"
    assert "receiver_user_id" not in api.calls[-1][1]
    assert "callback_query_id" not in api.calls[-1][1]

    with pytest.raises(SecurityError):
        bot.send_rich_message(55, "not-a-list")
    bot.send_rich_message(55, [{"type": "paragraph"}])
    bot.send_checklist(55, {"title": "List", "tasks": []})
    bot.edit_message_checklist(55, 1, {"title": "List", "tasks": []})
    bot.edit_message_text(55, 1, "changed")
    bot.edit_message_text(text="inline", inline_message_id="inline-id")
    bot.edit_message_reply_markup(55, 1, reply_markup=markup)
    bot.delete_message(55, 1)
    bot.send_chat_action(55, "typing")
    bot.answer_callback_query("q", text="done", show_alert=True, cache_time="2")
    result = InlineQueryResultArticle(
        id="one", title="One", input_message_content={"message_text": "one"}
    )
    bot.answer_inline_query("q", [result], next_offset="n", button={"text": "More"})
    api.result = [{
        "update_id": 1,
        "message": {
            "message_id": 1,
            "date": 0,
            "chat": {"id": 55, "type": "private"},
            "text": "ok",
        },
    }]
    bot.get_updates(timeout=1, allowed_updates=["message"])
    bot.set_webhook("https://example.test/hook", secret_token="secret")
    bot.delete_webhook(drop_pending_updates=True)
    bot.call("custom_method", value=1)
    bot.custom_method(value=2)
    with pytest.raises(TypeError):
        bot.custom_method(1)
    with pytest.raises(AttributeError):
        bot._unknown
    assert api.calls[-1] == ("custom_method", {"value": 2})
    bot.close()
    assert api.closed


def test_bot_file_wrappers_and_other_api_methods(tmp_path):
    bot, api = make_bot()
    bot.send_photo(55, "https://example.test/image.png", caption="photo")
    assert api.calls[-1][0] == "send_photo"

    path = tmp_path / "upload.bin"
    path.write_bytes(b"data")
    bot.send_document(55, str(path))
    assert api.calls[-1][0] == "send_document"
    assert "files" in api.calls[-1][1]

    stream = io.BytesIO(b"hello")
    bot.send_voice(55, stream)
    assert api.calls[-1][0] == "send_voice"
    bot.send_video(55, b"video")
    bot.send_audio(55, b"audio")
    bot.send_sticker(55, "sticker-id")
    bot.send_location(55, "1.5", "2.5", horizontal_accuracy="3", live_period="60")
    assert api.calls[-1][1]["latitude"] == 1.5
    bot.send_contact(55, "+100000000", "Name", last_name="User", vcard="vcard")
    bot.send_dice(55, emoji="🎲")
    bot.get_managed_bot_token(1)
    bot.replace_managed_bot_token(1, "new-token")
    bot.close()


def test_api_serialization_parse_and_multipart(monkeypatch):
    assert _serialize({"nested": [InlineQueryResultArticle(
        id="a", title="A", input_message_content={"message_text": "x"}
    )]})["nested"][0]["type"] == "article"
    with pytest.raises(TelegramError):
        TelegramAPI._parse(b"not-json")
    with pytest.raises(TelegramError):
        TelegramAPI._parse(b'{"ok": false, "description": "bad"}')
    assert TelegramAPI._parse(b'{"ok": true, "result": 1}') == 1

    monkeypatch.setattr("gramify.api.MAX_UPLOAD_BYTES", 4)
    fields = TelegramAPI._build_multipart(
        {"raw": b"123", "url": "https://example.test/file"},
        {"flag": True, "skip": None, "nested": {"x": 1}},
    )
    assert fields["flag"] == "true"
    assert fields["nested"] == '{"x": 1}'
    assert fields["raw"][1] == b"123"
    assert fields["url"].startswith("https://")
    with pytest.raises(SecurityError):
        TelegramAPI._build_multipart({"url": "http://example.test/file"}, {})
    with pytest.raises(SecurityError):
        TelegramAPI._build_multipart({"raw": b"12345"}, {})
    with pytest.raises(SecurityError):
        TelegramAPI._build_multipart({"bad": object()}, {})


def test_api_file_response_checks():
    with pytest.raises(TelegramError):
        TelegramAPI._check_file_response(404, {"Content-Type": "application/json"},
                                         b'{"ok": false, "description": "missing"}')
    with pytest.raises(TelegramError):
        TelegramAPI._check_file_response(200, {"Content-Type": "application/json"},
                                         b'{"ok": true, "result": "unexpected"}')


def test_bot_dedup_cache_and_handler_registration():
    bot, _ = make_bot()
    from gramify.bot import _DedupCache, _Handler

    cache = _DedupCache(max_size=2)
    assert cache.seen(1) is False
    assert cache.seen(1) is True
    cache.seen(2)
    cache.seen(3)
    assert cache.seen(1) is False

    one = _Handler("message", lambda event: event)
    assert one.invoke("event", {}) == "event"
    two = _Handler("message", lambda event, data: data)
    assert two.invoke("event", {"x": 1}) == {"x": 1}

    @bot.message_handler(commands=["start"])
    def start(message):
        return None

    @bot.callback_query_handler()
    def callback(query):
        return None

    @bot.inline_query_handler()
    def inline(query):
        return None

    @bot.update_handler("message_reaction")
    def any_update(update):
        return None

    bot.middleware(BaseMiddleware())
    bot.close()
