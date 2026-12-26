import pytest
from types import SimpleNamespace

from gramify import (
    Command,
    InlineQueryText,
    Regexp,
    TelegramError,
    ThrottlingMiddleware,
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


@pytest.mark.parametrize("rate", [-1, float("nan"), float("inf"), "bad"])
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
