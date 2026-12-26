"""Telegram types with support for recent Bot API additions."""

from dataclasses import dataclass, field
from typing import Optional

from .objects import (
    BotSubscriptionUpdated,
    BusinessConnection,
    BusinessMessagesDeleted,
    ChatBoostRemoved,
    ChatBoostUpdated,
    ChatJoinRequest,
    ChatMemberUpdated,
    ChosenInlineResult,
    ManagedBotUpdated,
    MessageGenerationStopped,
    MessageReactionCountUpdated,
    MessageReactionUpdated,
    PaidMediaPurchased,
    Poll,
    PollAnswer,
    PreCheckoutQuery,
    SharedWidgetQuery,
    ShippingQuery,
    WidgetQuery,
)


@dataclass
class User:
    id: int
    is_bot: bool
    first_name: str
    last_name: Optional[str] = None
    username: Optional[str] = None
    language_code: Optional[str] = None
    is_premium: bool = False
    has_topics_enabled: bool = False
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d):
        return cls(
            id=d["id"],
            is_bot=d.get("is_bot", False),
            first_name=d.get("first_name", ""),
            last_name=d.get("last_name"),
            username=d.get("username"),
            language_code=d.get("language_code"),
            is_premium=d.get("is_premium", False),
            has_topics_enabled=d.get("has_topics_enabled", False),
            raw=d,
        )


@dataclass
class Chat:
    id: int
    type: str
    title: Optional[str] = None
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    is_forum: bool = False
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d):
        return cls(
            id=d["id"],
            type=d.get("type", "private"),
            title=d.get("title"),
            username=d.get("username"),
            first_name=d.get("first_name"),
            last_name=d.get("last_name"),
            is_forum=d.get("is_forum", False),
            raw=d,
        )


_CONTENT_TYPES = (
    "text", "audio", "document", "photo", "sticker", "video",
    "video_note", "voice", "location", "contact", "venue",
    "animation", "poll", "dice", "new_chat_members",
    "left_chat_member", "new_chat_title", "new_chat_photo",
    "delete_chat_photo", "group_chat_created",
    "supergroup_chat_created", "channel_chat_created",
    "pinned_message", "invoice", "successful_payment",
    "proximity_alert_triggered", "video_chat_scheduled",
    "video_chat_started", "video_chat_ended",
    "video_chat_participants_invited", "web_app_data",
    "checklist", "rich_message", "ephemeral_message", "live_photo",
    "paid_media", "widget", "users_shared", "chat_shared", "write_access_allowed",
    "forum_topic_created", "forum_topic_edited", "forum_topic_closed",
    "forum_topic_reopened", "gift", "unique_gift", "gift_upgrade",
    "gift_purchased", "giveaway", "giveaway_winners", "boost_added",
    "message_auto_delete_timer_changed", "passport_data",
    "chat_owner_left", "chat_owner_changed", "refunded_payment",
    "connected_website", "story", "gift_upgrade_sent",
    "chat_background_set", "checklist_tasks_done", "checklist_tasks_added",
    "community_chat_added", "community_chat_joined", "community_chat_removed",
    "direct_message_price_changed", "general_forum_topic_hidden",
    "general_forum_topic_unhidden", "giveaway_created", "giveaway_completed",
    "managed_bot_created", "paid_message_price_changed", "paid_messages_waived",
    "poll_option_added", "poll_option_deleted", "suggested_post_approved",
    "suggested_post_approval_failed", "suggested_post_declined",
    "suggested_post_paid", "suggested_post_refunded", "ton_wallet_transfer",
    "migrate_to_chat_id", "migrate_from_chat_id",
)


@dataclass
class ChecklistTask:
    text: str
    is_completed: bool = False

    def to_dict(self):
        return {"text": self.text, "is_completed": self.is_completed}

    @classmethod
    def from_dict(cls, d):
        return cls(
            text=d.get("text", ""),
            is_completed=d.get("is_completed", False),
        )


@dataclass
class Checklist:
    title: str
    tasks: list = field(default_factory=list)

    def to_dict(self):
        return {
            "title": self.title,
            "tasks": [
                t.to_dict() if hasattr(t, "to_dict") else t
                for t in self.tasks
            ],
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            title=d.get("title", ""),
            tasks=[ChecklistTask.from_dict(t) for t in d.get("tasks", [])],
        )


@dataclass
class RichMessageBlock:
    type: str
    content: dict = field(default_factory=dict)

    def to_dict(self):
        return {"type": self.type, **self.content}

    @classmethod
    def from_dict(cls, d):
        d = dict(d)
        kind = d.pop("type", "paragraph")
        return cls(type=kind, content=d)


@dataclass
class Message:
    message_id: int
    date: int
    chat: Chat
    from_user: Optional[User] = None
    text: Optional[str] = None
    caption: Optional[str] = None
    entities: Optional[list] = None
    caption_entities: Optional[list] = None
    reply_to_message: Optional["Message"] = None
    ephemeral: bool = False
    raw: dict = field(default_factory=dict)

    @property
    def content_type(self) -> str:
        for ct in _CONTENT_TYPES:
            if self.raw.get(ct) is not None:
                return ct
        return "unknown"

    @classmethod
    def from_dict(cls, d):
        return cls(
            message_id=d["message_id"],
            date=d.get("date", 0),
            chat=Chat.from_dict(d["chat"]),
            from_user=User.from_dict(d["from"]) if "from" in d else None,
            text=d.get("text"),
            caption=d.get("caption"),
            entities=d.get("entities"),
            caption_entities=d.get("caption_entities"),
            reply_to_message=(Message.from_dict(d["reply_to_message"])
                              if "reply_to_message" in d else None),
            ephemeral=d.get("ephemeral", False),
            raw=d,
        )

    def __getattr__(self, item):
        if item == "from_":
            item = "from"
        raw = self.__dict__.get("raw", {})
        if item in raw:
            return raw[item]
        raise AttributeError(item)


@dataclass
class CallbackQuery:
    id: str
    from_user: Optional[User] = None
    chat_instance: Optional[str] = None
    data: Optional[str] = None
    message: Optional[Message] = None
    inline_message_id: Optional[str] = None
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d):
        return cls(
            id=d["id"],
            from_user=User.from_dict(d["from"]) if "from" in d else None,
            chat_instance=d.get("chat_instance"),
            data=d.get("data"),
            message=Message.from_dict(d["message"]) if "message" in d else None,
            inline_message_id=d.get("inline_message_id"),
            raw=d,
        )

    def __getattr__(self, item):
        if item == "from_":
            item = "from"
        raw = self.__dict__.get("raw", {})
        if item in raw:
            return raw[item]
        raise AttributeError(item)


@dataclass
class InlineQuery:
    id: str
    from_user: Optional[User] = None
    query: str = ""
    offset: str = ""
    chat_type: Optional[str] = None
    location: Optional[dict] = None
    raw: dict = field(default_factory=dict)

    @classmethod
    def from_dict(cls, d):
        return cls(
            id=d["id"],
            from_user=User.from_dict(d["from"]) if "from" in d else None,
            query=d.get("query", ""),
            offset=d.get("offset", ""),
            chat_type=d.get("chat_type"),
            location=d.get("location"),
            raw=d,
        )

    def __getattr__(self, item):
        if item == "from_":
            item = "from"
        raw = self.__dict__.get("raw", {})
        if item in raw:
            return raw[item]
        raise AttributeError(item)


@dataclass
class Update:
    update_id: int
    message: Optional[Message] = None
    edited_message: Optional[Message] = None
    channel_post: Optional[Message] = None
    edited_channel_post: Optional[Message] = None
    business_connection: Optional[BusinessConnection] = None
    business_message: Optional[Message] = None
    edited_business_message: Optional[Message] = None
    deleted_business_messages: Optional[BusinessMessagesDeleted] = None
    guest_message: Optional[Message] = None
    message_reaction: Optional[MessageReactionUpdated] = None
    message_reaction_count: Optional[MessageReactionCountUpdated] = None
    inline_query: Optional[InlineQuery] = None
    chosen_inline_result: Optional[ChosenInlineResult] = None
    callback_query: Optional[CallbackQuery] = None
    widget_query: Optional[WidgetQuery] = None
    shared_widget_query: Optional[SharedWidgetQuery] = None
    shipping_query: Optional[ShippingQuery] = None
    pre_checkout_query: Optional[PreCheckoutQuery] = None
    purchased_paid_media: Optional[PaidMediaPurchased] = None
    poll: Optional[Poll] = None
    poll_answer: Optional[PollAnswer] = None
    my_chat_member: Optional[ChatMemberUpdated] = None
    chat_member: Optional[ChatMemberUpdated] = None
    chat_join_request: Optional[ChatJoinRequest] = None
    chat_boost: Optional[ChatBoostUpdated] = None
    removed_chat_boost: Optional[ChatBoostRemoved] = None
    managed_bot: Optional[ManagedBotUpdated] = None
    subscription: Optional[BotSubscriptionUpdated] = None
    stopped_message_generation: Optional[MessageGenerationStopped] = None
    raw: dict = field(default_factory=dict)

    @property
    def update_type(self):
        return next((key for key in self.raw if key != "update_id"), None)

    @property
    def event_types(self):
        return tuple(key for key in self.raw if key != "update_id")

    def __getattr__(self, item):
        raw = self.__dict__.get("raw", {})
        if item in raw:
            return raw[item]
        raise AttributeError(item)

    @classmethod
    def from_dict(cls, d):
        def _msg(key):
            return Message.from_dict(d[key]) if key in d else None

        return cls(
            update_id=d["update_id"],
            message=_msg("message"),
            edited_message=_msg("edited_message"),
            channel_post=_msg("channel_post"),
            edited_channel_post=_msg("edited_channel_post"),
            callback_query=(CallbackQuery.from_dict(d["callback_query"])
                            if "callback_query" in d else None),
            inline_query=(InlineQuery.from_dict(d["inline_query"])
                          if "inline_query" in d else None),
            chosen_inline_result=d.get("chosen_inline_result"),
            shipping_query=d.get("shipping_query"),
            pre_checkout_query=d.get("pre_checkout_query"),
            poll=d.get("poll"),
            guest_message=d.get("guest_message"),
            raw=d,
        )


@dataclass
class InlineQueryResultArticle:
    id: str
    title: str
    input_message_content: dict
    description: Optional[str] = None
    thumbnail_url: Optional[str] = None
    reply_markup: Optional[dict] = None

    def to_dict(self):
        d = {
            "type": "article",
            "id": self.id,
            "title": self.title,
            "input_message_content": self.input_message_content,
        }
        if self.description is not None:
            d["description"] = self.description
        if self.thumbnail_url is not None:
            d["thumbnail_url"] = self.thumbnail_url
        if self.reply_markup is not None:
            d["reply_markup"] = self.reply_markup
        return d


@dataclass
class InlineQueryResultPhoto:
    id: str
    photo_url: str
    thumbnail_url: str
    title: Optional[str] = None
    description: Optional[str] = None
    caption: Optional[str] = None
    parse_mode: Optional[str] = None
    reply_markup: Optional[dict] = None

    def to_dict(self):
        d = {
            "type": "photo",
            "id": self.id,
            "photo_url": self.photo_url,
            "thumbnail_url": self.thumbnail_url,
        }
        if self.title is not None:
            d["title"] = self.title
        if self.description is not None:
            d["description"] = self.description
        if self.caption is not None:
            d["caption"] = self.caption
        if self.parse_mode is not None:
            d["parse_mode"] = self.parse_mode
        if self.reply_markup is not None:
            d["reply_markup"] = self.reply_markup
        return d


@dataclass
class InlineQueryResultGif:
    id: str
    gif_url: str
    thumbnail_url: str
    title: Optional[str] = None
    caption: Optional[str] = None

    def to_dict(self):
        d = {
            "type": "gif",
            "id": self.id,
            "gif_url": self.gif_url,
            "thumbnail_url": self.thumbnail_url,
        }
        if self.title is not None:
            d["title"] = self.title
        if self.caption is not None:
            d["caption"] = self.caption
        return d


from .keyboards import (  # noqa: E402, F401
    InlineKeyboardButton, InlineKeyboardMarkup,
    KeyboardButton, ReplyKeyboardMarkup,
    ForceReply, RemoveKeyboard,
)

# Dedicated runtime models for the Bot API update payloads.
from .objects import object_from_dict as _object_from_dict

_UPDATE_MODEL_NAMES = {
    "business_connection": "BusinessConnection",
    "deleted_business_messages": "BusinessMessagesDeleted",
    "message_reaction": "MessageReactionUpdated",
    "message_reaction_count": "MessageReactionCountUpdated",
    "widget_query": "WidgetQuery",
    "shared_widget_query": "SharedWidgetQuery",
    "purchased_paid_media": "PaidMediaPurchased",
    "poll_answer": "PollAnswer",
    "my_chat_member": "ChatMemberUpdated",
    "chat_member": "ChatMemberUpdated",
    "chat_join_request": "ChatJoinRequest",
    "chat_boost": "ChatBoostUpdated",
    "removed_chat_boost": "ChatBoostRemoved",
    "managed_bot": "ManagedBotUpdated",
    "subscription": "BotSubscriptionUpdated",
    "stopped_message_generation": "MessageGenerationStopped",
    "shipping_query": "ShippingQuery",
    "pre_checkout_query": "PreCheckoutQuery",
    "chosen_inline_result": "ChosenInlineResult",
    "poll": "Poll",
}


def _typed_update_from_dict(cls, data):
    update = cls(update_id=data["update_id"], raw=data)
    for key, value in data.items():
        if key == "update_id":
            continue
        if key in ("message", "edited_message", "channel_post",
                   "edited_channel_post", "business_message",
                   "edited_business_message", "guest_message"):
            model = Message.from_dict(value)
        elif key == "callback_query":
            model = CallbackQuery.from_dict(value)
        elif key == "inline_query":
            model = InlineQuery.from_dict(value)
        else:
            model_name = _UPDATE_MODEL_NAMES.get(key)
            model = _object_from_dict(model_name, value) if model_name else value
        setattr(update, key, model)
    return update


Update.from_dict = classmethod(_typed_update_from_dict)
