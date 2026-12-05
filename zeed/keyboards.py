"""Telegram reply and inline keyboards, including Bot API 9.4–10.3 fields."""

from .exceptions import ValidationError

_STYLES = ("primary", "success", "danger")


class DisabledButton:
    """Marker object for an inline button that is visible but does nothing."""

    def to_dict(self):
        return {}


class InlineKeyboardButton:
    def __init__(self, text, callback_data=None, url=None,
                 web_app=None, login_url=None,
                 switch_inline_query=None,
                 switch_inline_query_current_chat=None,
                 switch_inline_query_chosen_chat=None,
                 callback_game=None, pay=None, copy_text=None,
                 disabled=None, icon_custom_emoji_id=None, style=None,
                 **extra):
        if not text or not isinstance(text, str):
            raise ValidationError("Button text required")
        self.data = {"text": text[:64]}
        actions = {
            "callback_data": callback_data, "url": url, "web_app": web_app,
            "login_url": login_url, "switch_inline_query": switch_inline_query,
            "switch_inline_query_current_chat": switch_inline_query_current_chat,
            "switch_inline_query_chosen_chat": switch_inline_query_chosen_chat,
            "callback_game": callback_game, "pay": pay, "copy_text": copy_text,
        }
        for key, value in actions.items():
            if value is not None:
                self.data[key] = _to_dict(value)
        if url is not None and not (
            url.startswith("https://") or url.startswith("http://")
            or url.startswith("tg://")
        ):
            raise ValidationError("URL must start with https://, http:// or tg://")
        if icon_custom_emoji_id is not None:
            self.data["icon_custom_emoji_id"] = icon_custom_emoji_id
        if style is not None:
            if style not in _STYLES:
                raise ValidationError(f"style must be one of {_STYLES}")
            self.data["style"] = style
        if disabled is not None:
            self.data["disabled"] = _to_dict(disabled)
        self.data.update({k: _to_dict(v) for k, v in extra.items()})

    def to_dict(self):
        return dict(self.data)


class InlineKeyboardMarkup:
    def __init__(self, keyboard=None, force_reply=False):
        self.keyboard = list(keyboard or [])
        self.force_reply = force_reply

    def add(self, *buttons):
        self.keyboard.append([_to_dict(b) for b in buttons])
        return self

    row = add

    def to_dict(self):
        result = {"inline_keyboard": self.keyboard}
        if self.force_reply:
            result["force_reply"] = True
        return result

    def __iter__(self):
        return iter(self.keyboard)


class KeyboardButton:
    def __init__(self, text, request_contact=None, request_location=None,
                 request_poll=None, web_app=None, request_users=None,
                 request_chat=None, request_managed_bot=None,
                 icon_custom_emoji_id=None, style=None, **extra):
        if not text:
            raise ValidationError("Button text required")
        self.data = {"text": str(text)[:64]}
        values = {
            "request_contact": request_contact,
            "request_location": request_location,
            "request_poll": request_poll,
            "web_app": web_app,
            "request_users": request_users,
            "request_chat": request_chat,
            "request_managed_bot": request_managed_bot,
            "icon_custom_emoji_id": icon_custom_emoji_id,
        }
        for key, value in values.items():
            if value is not None:
                self.data[key] = _to_dict(value)
        if style is not None:
            if style not in _STYLES:
                raise ValidationError(f"style must be one of {_STYLES}")
            self.data["style"] = style
        self.data.update({k: _to_dict(v) for k, v in extra.items()})

    def to_dict(self):
        return dict(self.data)


class ReplyKeyboardMarkup:
    def __init__(self, resize_keyboard=True, one_time_keyboard=False,
                 selective=False, input_field_placeholder=None,
                 is_persistent=None, keyboard=None, force_reply=False):
        self.keyboard = list(keyboard or [])
        self.resize_keyboard = resize_keyboard
        self.one_time_keyboard = one_time_keyboard
        self.selective = selective
        self.input_field_placeholder = input_field_placeholder
        self.is_persistent = is_persistent
        self.force_reply = force_reply

    def add(self, *buttons):
        self.keyboard.append([_to_dict(b) for b in buttons])
        return self

    row = add

    def to_dict(self):
        d = {
            "keyboard": self.keyboard,
            "resize_keyboard": bool(self.resize_keyboard),
            "one_time_keyboard": bool(self.one_time_keyboard),
            "selective": bool(self.selective),
        }
        if self.input_field_placeholder:
            d["input_field_placeholder"] = str(self.input_field_placeholder)[:64]
        if self.is_persistent is not None:
            d["is_persistent"] = bool(self.is_persistent)
        if self.force_reply:
            d["force_reply"] = True
        return d


class ForceReply:
    def __init__(self, selective=False, input_field_placeholder=None):
        self.selective = selective
        self.input_field_placeholder = input_field_placeholder

    def to_dict(self):
        d = {"force_reply": True, "selective": bool(self.selective)}
        if self.input_field_placeholder:
            d["input_field_placeholder"] = str(self.input_field_placeholder)[:64]
        return d


class RemoveKeyboard:
    def __init__(self, selective=False):
        self.selective = selective

    def to_dict(self):
        return {"remove_keyboard": True, "selective": bool(self.selective)}


class InlineKeyboardBuilder:
    def __init__(self):
        self._rows = []

    def button(self, text, **kwargs):
        self._rows.append([InlineKeyboardButton(text, **kwargs).to_dict()])
        return self

    def add(self, *buttons):
        self._rows.append([_to_dict(b) for b in buttons])
        return self

    def row(self, *buttons):
        return self.add(*buttons)

    def grid(self, buttons, columns=2):
        if columns < 1:
            raise ValidationError("columns must be >= 1")
        row = []
        for button in buttons:
            row.append(_to_dict(button))
            if len(row) == columns:
                self._rows.append(row)
                row = []
        if row:
            self._rows.append(row)
        return self

    def build(self):
        return InlineKeyboardMarkup(self._rows)


def _to_dict(obj):
    return obj.to_dict() if hasattr(obj, "to_dict") else obj
