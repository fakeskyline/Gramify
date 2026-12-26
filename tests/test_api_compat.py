from gramify import Bot, ChecklistTask, MIN_SUPPORTED_BOT_API_VERSION, SUPPORTED_BOT_API_VERSION
from gramify.api import _serialize
from gramify.types import Update


class FakeAPI:
    def __init__(self):
        self.calls = []

    def call(self, method, **params):
        self.calls.append((method, params))
        return {"ok": True}


def test_dynamic_api_method():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    assert bot.set_my_settings(callback_query_mode="all") == {"ok": True}
    assert bot.api.calls == [("set_my_settings", {"callback_query_mode": "all"})]


def test_nested_object_serialization():
    assert _serialize({"tasks": [ChecklistTask("x", True)]}) == {
        "tasks": [{"text": "x", "is_completed": True}]
    }


def test_update_retains_new_fields():
    update = Update.from_dict({"update_id": 1, "widget_query": {"id": "w"}})
    assert update.update_type == "widget_query"
    assert update.widget_query == {"id": "w"}


def test_generic_update_handler_dispatch():
    bot = Bot.__new__(Bot)
    bot._handlers, bot._middlewares, bot.fsm_storage = [], [], None
    seen = []

    @bot.update_handler("message_reaction")
    def on_reaction(update):
        seen.append(update.message_reaction.to_dict())

    bot._dispatch(Update.from_dict({
        "update_id": 2, "message_reaction": {"reaction": "👍"}
    }))
    assert seen == [{"reaction": "👍"}]


def test_api_version_range():
    assert MIN_SUPPORTED_BOT_API_VERSION == "6.0"
    assert SUPPORTED_BOT_API_VERSION == "10.5"


def test_static_bot_api_stub_is_packaged():
    from pathlib import Path

    package = Path(__file__).resolve().parents[1] / "gramify"
    stub = package / "bot.pyi"
    assert stub.is_file()
    assert (package / "py.typed").is_file()
    assert (package / "objects.pyi").is_file()
    content = stub.read_text(encoding="utf-8")
    assert "def set_my_settings(" in content
    assert "def send_widget(" in content
    assert content.count("    def ") >= 190


def test_large_typed_object_registry():
    from gramify import BusinessConnection, WidgetQuery
    from gramify.objects import MODEL_REGISTRY

    assert len(MODEL_REGISTRY) >= 400
    assert BusinessConnection.from_dict({"id": "x"}).id == "x"
    assert WidgetQuery.from_dict({"id": "w"}).id == "w"



def test_edit_message_text_uses_chat_first_positional_arguments():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    bot.parse_mode = None
    bot.disable_web_page_preview = None
    bot.api.call = lambda method, **params: (
        bot.api.calls.append((method, params)) or None
    )

    bot.edit_message_text(-100123, 456, "Gramify edit")

    assert bot.api.calls == [(
        "edit_message_text",
        {"chat_id": -100123, "message_id": 456, "text": "Gramify edit"},
    )]


def test_edit_message_text_supports_named_arguments():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    bot.parse_mode = None
    bot.disable_web_page_preview = None
    bot.api.call = lambda method, **params: (
        bot.api.calls.append((method, params)) or None
    )

    bot.edit_message_text(
        chat_id="@example_channel",
        message_id=789,
        text="Updated text",
    )

    assert bot.api.calls == [(
        "edit_message_text",
        {
            "chat_id": "@example_channel",
            "message_id": 789,
            "text": "Updated text",
        },
    )]



def test_get_me_caches_first_result():
    from gramify import BotFullInfo

    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    bot._me = None
    bot.api.call = lambda method, **params: (
        bot.api.calls.append((method, params))
        or {"id": 123, "is_bot": True, "first_name": "Gramify"}
    )

    first = bot.get_me()
    second = bot.get_me()

    assert first is second
    assert isinstance(first, BotFullInfo)
    assert first.id == 123
    assert bot.api.calls == [("get_me", {})]


def test_get_me_force_refreshes_cache():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    bot._me = None
    responses = iter([
        {"id": 123, "is_bot": True, "first_name": "Old"},
        {"id": 123, "is_bot": True, "first_name": "New"},
    ])
    bot.api.call = lambda method, **params: (
        bot.api.calls.append((method, params)) or next(responses)
    )

    original = bot.get_me()
    refreshed = bot.get_me(force=True)

    from gramify import BotFullInfo

    assert isinstance(original, BotFullInfo)
    assert original.first_name == "Old"
    assert refreshed.first_name == "New"
    assert bot._me is refreshed
    assert bot.api.calls == [("get_me", {}), ("get_me", {})]


def test_refresh_me_updates_cached_identity():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    bot._me = None
    responses = iter([
        {"id": 123, "is_bot": True, "first_name": "Before"},
        {"id": 123, "is_bot": True, "first_name": "After"},
    ])
    bot.api.call = lambda method, **params: (
        bot.api.calls.append((method, params)) or next(responses)
    )

    bot.get_me()
    refreshed = bot.refresh_me()

    from gramify import BotFullInfo

    assert isinstance(refreshed, BotFullInfo)
    assert refreshed.first_name == "After"
    assert bot._me is refreshed
    assert len(bot.api.calls) == 2



def test_get_me_parses_bot_full_info_fields():
    from gramify import BotFullInfo

    payload = {
        "id": 123,
        "is_bot": True,
        "first_name": "Gramify",
        "username": "gramify_bot",
        "active_usernames": ["gramify_bot", "gramify_helper_bot"],
        "can_join_groups": True,
        "can_read_all_group_messages": False,
        "supports_guest_queries": False,
        "supports_inline_queries": True,
        "inline_query_placeholder": "Search",
        "needs_inline_query_location": False,
        "can_connect_to_business": True,
        "has_main_web_app": False,
        "has_topics_enabled": True,
        "allows_users_to_create_topics": True,
        "has_topic_sidebar": True,
        "can_manage_bots": False,
        "supports_join_request_queries": True,
        "future_field": {"enabled": True},
    }
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    bot._me = None
    bot.api.call = lambda method, **params: payload

    info = bot.get_me()

    assert isinstance(info, BotFullInfo)
    assert info.active_usernames == ["gramify_bot", "gramify_helper_bot"]
    assert info.has_topic_sidebar is True
    assert info.future_field == {"enabled": True}
    assert info.to_dict() == payload


def test_set_my_settings_forwards_bot_api_10_5_parameters():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    params = {
        "supports_inline_queries": True,
        "inline_query_placeholder": "Find things",
        "needs_inline_query_location": False,
        "inline_feedback_share_denominator": 100,
        "can_join_groups": True,
        "can_read_all_group_messages": False,
        "can_connect_to_business": True,
        "can_manage_bots": False,
        "supports_guest_queries": True,
        "supports_join_request_queries": True,
        "has_topics_enabled": True,
        "allows_users_to_create_topics": True,
        "has_topic_sidebar": True,
        "can_communicate_with_bots": False,
        "callback_query_mode": "auto",
    }

    assert bot.set_my_settings(**params) == {"ok": True}
    assert bot.api.calls == [("set_my_settings", params)]


def test_expandable_rich_block_uses_nested_blocks():
    from gramify import InputRichBlockExpandableBlockQuotation
    from gramify.api import _serialize

    quotation = InputRichBlockExpandableBlockQuotation(
        blocks=[
            {"type": "paragraph", "text": "A quoted paragraph"},
            {"type": "divider"},
        ]
    )
    assert _serialize(quotation) == {
        "blocks": [
            {"type": "paragraph", "text": "A quoted paragraph"},
            {"type": "divider"},
        ]
    }


def test_write_access_allowed_preserves_inviter_field():
    from gramify import WriteAccessAllowed

    allowed = WriteAccessAllowed.from_dict({
        "web_app_name": "Gramify",
        "from_request": False,
        "inviter": {"id": 42, "is_bot": False, "first_name": "Owner"},
    })
    assert allowed.inviter == {
        "id": 42, "is_bot": False, "first_name": "Owner"
    }


def test_public_model_exports_match_runtime_registry_and_stubs():
    import gramify
    from pathlib import Path
    from gramify.objects import MODEL_REGISTRY

    core_models = {
        "Chat", "ForceReply", "InlineKeyboardButton", "InlineKeyboardMarkup",
        "InlineQuery", "InlineQueryResultArticle", "InlineQueryResultGif",
        "InlineQueryResultPhoto", "KeyboardButton", "Message",
        "ReplyKeyboardMarkup", "Update", "User", "CallbackQuery",
        "Checklist", "ChecklistTask", "DisabledButton",
    }
    for name, model in MODEL_REGISTRY.items():
        assert hasattr(gramify, name)
        assert name in gramify.__all__
        if name not in core_models:
            assert getattr(gramify, name) is model

    package = Path(__file__).resolve().parents[1] / "gramify"
    bot_stub = (package / "bot.pyi").read_text(encoding="utf-8")
    assert "drop_pending_updates: bool" in bot_stub
    assert "skip_delete_webhook: bool" in bot_stub
    assert 'type: str = "regular"' in bot_stub
    assert "correct_option_id: Optional[int] = None" in bot_stub



def test_guest_message_update_is_parsed_as_message():
    from gramify import Message

    update = Update.from_dict({
        "update_id": 8,
        "guest_message": {
            "message_id": 19,
            "date": 1,
            "chat": {"id": -1001, "type": "supergroup"},
            "guest_query_id": "guest-query",
            "text": "hello",
        },
    })

    assert isinstance(update.guest_message, Message)
    assert update.guest_message.guest_query_id == "guest-query"
    assert update.guest_message.text == "hello"


def test_message_content_type_includes_bot_api_10_5_service_events():
    from gramify import Message

    for field_name in (
        "community_chat_added",
        "community_chat_joined",
        "community_chat_removed",
        "managed_bot_created",
        "suggested_post_approved",
        "ton_wallet_transfer",
    ):
        message = Message.from_dict({
            "message_id": 1,
            "date": 1,
            "chat": {"id": -1001, "type": "supergroup"},
            field_name: {},
        })
        assert message.content_type == field_name


def test_send_ephemeral_message_uses_send_message_parameters():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    bot.parse_mode = None
    bot.disable_web_page_preview = None
    response = {
        "message_id": 1,
        "date": 1,
        "chat": {"id": -1001, "type": "supergroup"},
        "text": "Secret",
    }
    bot.api.call = lambda method, **params: (
        bot.api.calls.append((method, params)) or response
    )

    message = bot.send_ephemeral_message(
        -1001,
        "Secret",
        receiver_user_id="42",
        callback_query_id="callback-1",
        replace_callback_query_message=True,
    )

    assert message.text == "Secret"
    assert bot.api.calls == [(
        "send_message",
        {
            "text": "Secret",
            "ephemeral_message_parameters": {
                "receiver_user_id": 42,
                "callback_query_id": "callback-1",
                "replace_callback_query_message": True,
            },
            "chat_id": -1001,
        },
    )]


def test_send_ephemeral_callback_reply_does_not_require_chat_id():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    bot.parse_mode = None
    bot.disable_web_page_preview = None
    response = {
        "message_id": 0,
        "date": 1,
        "chat": {"id": 9, "type": "private"},
        "text": "Private callback reply",
    }
    bot.api.call = lambda method, **params: (
        bot.api.calls.append((method, params)) or response
    )

    bot.send_ephemeral_message(
        text="Private callback reply",
        callback_query_id="callback-2",
    )

    assert bot.api.calls == [(
        "send_message",
        {
            "text": "Private callback reply",
            "ephemeral_message_parameters": {
                "callback_query_id": "callback-2",
            },
        },
    )]


def test_close_api_is_separate_from_local_cleanup():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()

    assert bot.close_api() == {"ok": True}
    assert bot.api.calls == [("close", {})]


def test_request_timeout_is_not_sent_as_telegram_parameter():
    import json
    from gramify.api import TelegramAPI

    api = TelegramAPI.__new__(TelegramAPI)
    api.base_url = "https://api.telegram.org/bot123:token"
    calls = []

    def fake_request(method, url, body=None, headers=None, fields=None,
                     request_timeout=None):
        calls.append({
            "method": method,
            "url": url,
            "body": json.loads(body.decode()) if body is not None else None,
            "request_timeout": request_timeout,
        })
        return b'{"ok":true,"result":true}'

    api._request = fake_request

    assert api.call("get_me", request_timeout=7.5) is True
    assert calls == [{
        "method": "POST",
        "url": "https://api.telegram.org/bot123:token/getMe",
        "body": {},
        "request_timeout": 7.5,
    }]



def test_get_updates_uses_signature_parameters_and_returns_typed_updates():
    from gramify import Message, Update

    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()
    bot._offset = 12
    response = [{
        "update_id": 12,
        "message": {
            "message_id": 5,
            "date": 1,
            "chat": {"id": 77, "type": "private"},
            "text": "hello",
        },
    }]
    bot.api.call = lambda method, **params: (
        bot.api.calls.append((method, params)) or response
    )

    result = bot.get_updates(limit=20, timeout=10, request_timeout=2.5)

    assert len(result) == 1
    assert isinstance(result[0], Update)
    assert isinstance(result[0].message, Message)
    assert result[0].message.text == "hello"
    assert bot.api.calls == [(
        "get_updates",
        {
            "offset": 12,
            "timeout": 10,
            "limit": 20,
            "request_timeout": 2.5,
        },
    )]


def test_delete_webhook_forwards_transport_timeout():
    bot = Bot.__new__(Bot)
    bot.api = FakeAPI()

    assert bot.delete_webhook(
        drop_pending_updates=True,
        request_timeout=3.5,
    ) == {"ok": True}
    assert bot.api.calls == [(
        "delete_webhook",
        {
            "drop_pending_updates": True,
            "request_timeout": 3.5,
        },
    )]
