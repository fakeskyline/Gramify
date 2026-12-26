import pytest
from types import SimpleNamespace

from gramify import (
    Command,
    InlineQueryText,
    Regexp,
    TelegramError,
    ThrottlingMiddleware,
    TimingMiddleware,
    ValidationError,
    WebhookServer,
    escape_markdown,
)
from gramify.api import TelegramAPI


def test_command_filter_handles_prefix_without_command():
    command = Command("start")
    assert not command(SimpleNamespace(text="/"))
    assert not command(SimpleNamespace(text=""))
    assert command(SimpleNamespace(text="/start"))
    assert command(SimpleNamespace(text="/start@my_bot hello"))


def test_command_filter_supports_multi_character_prefix():
    command = Command("!!start", prefix="!!")
    assert command(SimpleNamespace(text="!!start"))
    assert not command(SimpleNamespace(text="!start"))


def test_command_filter_rejects_invalid_prefix_and_command():
    with pytest.raises(ValueError):
        Command("start", prefix="")
    with pytest.raises(TypeError):
        Command(123)
    with pytest.raises(ValueError):
        Command("")


def test_inline_query_text_requires_a_variant():
    with pytest.raises(ValueError, match="At least one variant"):
        InlineQueryText()


def test_callback_and_regex_filters_reject_invalid_inputs():
    from gramify import CallbackDataPrefix

    with pytest.raises(TypeError, match="prefixes must be strings"):
        CallbackDataPrefix(123)
    with pytest.raises(TypeError, match="string or compiled"):
        Regexp(object())


def test_markdown_v2_escapes_backslashes():
    assert escape_markdown(r"folder\\name") == r"folder\\\\name"


@pytest.mark.parametrize("rate", [-1, True, float("nan"), float("inf"), "bad"])
def test_throttling_middleware_rejects_invalid_rates(rate):
    with pytest.raises(ValueError, match="rate must be"):
        ThrottlingMiddleware(rate=rate)


@pytest.mark.parametrize("cleanup_every", [0, -1, 1.5, True])
def test_throttling_middleware_rejects_invalid_cleanup_interval(cleanup_every):
    with pytest.raises(ValueError, match="cleanup_every"):
        ThrottlingMiddleware(cleanup_every=cleanup_every)


@pytest.mark.parametrize("value", [0, -1, 1.5, True])
def test_stream_file_rejects_invalid_chunk_size(value):
    api = TelegramAPI.__new__(TelegramAPI)
    with pytest.raises(ValidationError, match="chunk_size"):
        list(api.stream_file("file/path", chunk_size=value))


def test_api_parse_handles_non_sliceable_invalid_input():
    with pytest.raises(TelegramError, match="Invalid JSON"):
        TelegramAPI._parse(None)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"pool_size": 0},
        {"pool_size": True},
        {"timeout": 0},
        {"timeout": float("nan")},
        {"connect_timeout": -1},
        {"retries": -1},
        {"retries": True},
    ],
)
def test_api_rejects_invalid_transport_configuration(kwargs):
    with pytest.raises(ValidationError):
        TelegramAPI("123:token", **kwargs)


@pytest.mark.parametrize("kwargs", [
    {"max_bytes": 0},
    {"max_bytes": -1},
    {"max_bytes": True},
    {"path": "webhook"},
    {"path": "/hook?token=secret"},
    {"port": -1},
    {"port": 65536},
    {"secret_token": 123},
])
def test_webhook_rejects_invalid_configuration(kwargs):
    class DummyBot:
        pass

    with pytest.raises(ValueError):
        WebhookServer(DummyBot(), **kwargs)


@pytest.mark.parametrize("kwargs", [
    {"timeout": -1},
    {"timeout": True},
    {"interval": -0.1},
    {"interval": float("inf")},
    {"workers": 0},
    {"workers": True},
    {"allowed_updates": "message"},
    {"allowed_updates": ["message", 123]},
])
def test_polling_rejects_invalid_configuration(kwargs):
    from gramify import Bot

    bot = Bot.__new__(Bot)
    with pytest.raises(ValidationError):
        bot.polling(**kwargs)


def test_send_poll_rejects_non_integer_correct_option_and_invalid_quiz_flags():
    from gramify import Bot

    bot = Bot.__new__(Bot)
    with pytest.raises(ValidationError, match="must be an integer"):
        bot.send_poll(
            1, "Question", ["Yes", "No"], type="quiz",
            correct_option_id=1.5,
        )
    with pytest.raises(ValidationError, match="must be an integer"):
        bot.send_poll(
            1, "Question", ["Yes", "No"], type="quiz",
            correct_option_id=True,
        )
    with pytest.raises(ValidationError, match="cannot allow multiple"):
        bot.send_poll(
            1, "Question", ["Yes", "No"], type="quiz",
            allows_multiple_answers=True,
        )
    with pytest.raises(ValidationError, match="only valid for quiz"):
        bot.send_poll(
            1, "Question", ["Yes", "No"], explanation="Details",
        )


@pytest.mark.parametrize("threshold", [-1, True, float("nan"), float("inf")])
def test_timing_middleware_rejects_invalid_threshold(threshold):
    with pytest.raises(ValueError, match="threshold"):
        TimingMiddleware(threshold=threshold)


@pytest.mark.parametrize("url", [
    "https://",
    "https://user:password@example.test/hook",
    "https://example.test/hook#fragment",
    "http://example.test/hook",
])
def test_webhook_install_rejects_malformed_or_unsafe_urls(url):
    class DummyBot:
        def set_webhook(self, **kwargs):
            raise AssertionError("invalid URL must be rejected before API call")

    server = WebhookServer(DummyBot())
    with pytest.raises(ValueError, match="HTTPS"):
        server.install(url)


def test_webhook_rejects_empty_host():
    class DummyBot:
        pass

    with pytest.raises(ValueError, match="host"):
        WebhookServer(DummyBot(), host=" ")
