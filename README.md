# zeed

**Fast, dependency-light Telegram Bot API framework with an optional Requests fallback.**
No aiohttp or httpx.

![PyPI](https://img.shields.io/badge/PyPI-Unavailable-red)
![Python](https://img.shields.io/pypi/pyversions/zeed.svg)
[![License](https://img.shields.io/badge/License-GPL--3.0-blue)](LICENSE)

## Why zeed?

Most Telegram Python libraries pull in `aiohttp` or `requests`. zeed
uses `urllib3` with a keep-alive connection pool by default. With the optional
Requests dependency, `http_backend="auto"` can switch clients after a transport
error. That means:

- **Small** — `urllib3` is the only required runtime dependency
- **Fast** — direct JSON requests, no middleware layers
- **Sync** — simple, predictable, easy to debug

## Install

Zeed is distributed **only through GitHub Releases**. Install the latest
release directly from its source archive:

```bash
python -m pip install --upgrade https://github.com/fakeskyline/zeed/releases/download/v1.5.2/zeed-1.5.2.tar.gz
```

To install the optional Requests transport fallback as well:

```bash
python -m pip install --upgrade "zeed[requests] @ https://github.com/fakeskyline/zeed/releases/download/v1.5.2/zeed-1.5.2.tar.gz"
```

Requires Python 3.9+.

**PyPI is unavailable for this project.** The version currently listed there is
old and will remain outdated: the maintainer lost access to the PyPI account,
so new versions cannot be published to that account. All new releases,
downloads and installation instructions are published exclusively on
[GitHub Releases](https://github.com/fakeskyline/zeed/releases). Do not install by package name from the default package index: that would
select the obsolete PyPI package instead of the current GitHub release.

## Quick start

```python
from zeed import Bot

bot = Bot("YOUR_TOKEN", parse_mode="HTML")

@bot.message_handler(commands=["start"])
def start(msg):
    bot.send_message(msg.chat.id, f"Hi, <b>{msg.from_user.first_name}</b>!")

@bot.message_handler(content_types=["text"])
def echo(msg):
    bot.send_message(msg.chat.id, f"You said: <b>{msg.text}</b>")

if __name__ == "__main__":
    bot.run_polling()
```

## FSM example

```python
from zeed import Bot, RemoveKeyboard, State, StatesGroup

bot = Bot("YOUR_TOKEN", parse_mode="HTML")

class Form(StatesGroup):
    name = State()
    age = State()

@bot.message_handler(commands=["start"])
def start(msg, data):
    data["state"].set_state(Form.name)
    bot.send_message(msg.chat.id, "What's your name?")

@bot.message_handler(state=Form.name)
def on_name(msg, data):
    data["state"].update_data(name=msg.text)
    data["state"].set_state(Form.age)
    bot.send_message(msg.chat.id, f"Nice to meet you, {msg.text}. How old are you?")

@bot.message_handler(state=Form.age)
def on_age(msg, data):
    ctx = data["state"]
    if not msg.text.isdigit():
        bot.send_message(msg.chat.id, "Please enter a number.")
        return
    ctx.update_data(age=int(msg.text))
    info = ctx.get_data()
    ctx.clear()
    bot.send_message(
        msg.chat.id,
        f"Done!\nName: {info['name']}\nAge: {info['age']}",
        reply_markup=RemoveKeyboard(),
    )

bot.run_polling()
```

## Inline mode

```python
from zeed import Bot, InlineQueryResultArticle

bot = Bot("YOUR_TOKEN")

@bot.inline_query_handler()
def on_inline(q):
    results = [
        InlineQueryResultArticle(
            id="hello",
            title="Send hello",
            input_message_content={"message_text": "Hello!"},
        ),
    ]
    bot.answer_inline_query(q.id, results)

bot.run_polling()
```

## Middleware

```python
from zeed import Bot, LoggingMiddleware, ThrottlingMiddleware

bot = Bot("YOUR_TOKEN")
bot.middleware(LoggingMiddleware())
bot.middleware(ThrottlingMiddleware(rate=0.5))

@bot.message_handler(content_types=["text"])
def echo(msg):
    bot.send_message(msg.chat.id, msg.text)

bot.run_polling(workers=4)
```

## Webhook

```python
from zeed import Bot, WebhookServer

bot = Bot("YOUR_TOKEN")

@bot.message_handler(commands=["start"])
def start(msg):
    bot.send_message(msg.chat.id, "Hello via webhook!")

if __name__ == "__main__":
    server = WebhookServer(
        bot,
        host="0.0.0.0",
        port=8080,
        path="/webhook",
        secret_token="change-me-to-random-32-chars",
    )
    server.install("https://your-domain.com/webhook")
    server.start(blocking=True)
```
## Features

- Long-polling and webhook (pure stdlib `http.server`)
- Inline mode: `@yourbot query` with results
- FSM: `State`, `StatesGroup`, `MemoryStorage`, `FileStorage`, `SQLiteStorage`
- Conversation handler using Python generators
- Middleware: logging, throttling, timing
- Filters: `Command`, `Text`, `Regexp`, `ContentTypes`, `ChatType`,
  `ChatId`, `UserId`, `CallbackData`, `CallbackDataPrefix`, `Func`
- Filter operators: `&` (and), `|` (or), `~` (not)
- File sending: photo, document, video, audio, voice, sticker
- Extras: poll, location, contact, dice
- Auto-split for long messages: `send_long_message`
- Security: path traversal guard, size limits, ReDoS protection,
  token redaction, dedup, safe SQLite
- Required dependency: `urllib3`; optional fallback: `requests`

## Bot API 6.0–10.5 compatibility

Zeed covers the Telegram Bot API method surface from **6.0 through 10.5**.
Existing convenience wrappers remain available; any endpoint can also be
called dynamically using keyword arguments, without waiting for a wrapper
release when Telegram adds a method.

```python
bot.set_my_settings(callback_query_mode="all")  # Bot API 10.5
result = bot.send_widget(chat_id=123456, widget={...})  # Bot API 10.4
result = bot.call("someNewMethod", required_parameter="value")
```

Dynamic methods return Telegram's raw result. Pass parameters by name.
New fields in `Update` are preserved in `Update.raw` and exposed as
attributes. Use `@bot.update_handler("message_reaction")` to receive newer
and current Bot API 10.5 update types, including categories Telegram
excludes from its default subscription. For a newly added excluded update
category, pass it explicitly through `allowed_updates` until Zeed refreshes
the update-type list.

The convenience API includes common features such as checklists, rich
messages, guest messages, managed bots, drafts and ephemeral messages.
The generic bridge forwards the remaining methods and fields. Telegram
still validates method parameters and availability server-side.

### Chat-type limitations

Two of the newest methods are restricted by Telegram, and `zeed 1.5.2`
checks this **before** the request:

| Method | Only works in |
|---|---|
| `send_message_draft` | **private chats** (positive `chat_id`) |
| `send_ephemeral_message` | **groups / supergroups** (negative `chat_id`) |

Invalid input raises `ValidationError` with a clear message instead of
a cryptic HTTP 400.

### Typed Telegram objects and event handlers

Known Bot API objects have distinct runtime model classes. The package also ships a generated static typing interface for 194 Bot API endpoint methods, including parameter names, optionality, and supported primitive/model annotations. For example:

```python
from zeed import Bot, BusinessConnection, WidgetQuery

@bot.business_connection_handler()
def on_business(connection: BusinessConnection):
    print(connection.id, connection.user)

@bot.widget_query_handler()
def on_widget(query: WidgetQuery):
    print(query.id, query.data)

@bot.stopped_message_generation_handler()
def on_stop(event):
    print(event)
```

All documented Update types from Bot API 6.0–10.5 have dedicated handler
decorators. The generic `@bot.update_handler()` remains available for events
that are not yet known to this release. Model instances preserve unrecognized
fields and can be converted back to JSON-compatible dictionaries with
`to_dict()`. The signatures are provided by `zeed/bot.pyi` and the `py.typed` marker; runtime requests still use Zeed's synchronous transport.

`InlineKeyboardButton.style` accepts only `primary`, `success`, and
`danger`. `KeyboardButton` does not have a style field. Disabled inline
buttons use `DisabledButton()`.

## Security

- **Path traversal** — `safe_path()` rejects `/etc`, `/proc`, `/sys`, `/root`, `/dev`
- **Upload size** — 50 MB limit enforced
- **Callback data** — validated to ≤64 UTF-8 bytes
- **ReDoS** — `compile_safe_regex()` rejects nested quantifiers
- **Webhook forgery** — `hmac.compare_digest` on secret token
- **Token leakage** — bot tokens redacted from logs
- **Idempotency** — duplicate `update_id` dropped via LRU
- **SQL injection** — parameterized queries only

## Documentation

Full beginner's guide: [ABOUT.md](https://github.com/fakeskyline/zeed/blob/main/ABOUT.md).

Changelog: [CHANGELOG.md](https://github.com/fakeskyline/zeed/blob/main/CHANGELOG.md).

## License

GNU GPL v3.0 (GPL-3.0) — see [LICENSE](LICENSE).


## HTTP transport fallback

The default backend is `auto`: zeed uses urllib3 first and switches to
Requests after a transport-level failure if Requests is installed. Select
`http_backend="urllib3"` or `http_backend="requests"` to force a backend.

Install the fallback from the same GitHub Release archive with:

```bash
python -m pip install --upgrade "zeed[requests] @ https://github.com/fakeskyline/zeed/releases/download/v1.5.2/zeed-1.5.2.tar.gz"
```

Requests itself uses urllib3 internally, so this can help with zeed's direct
client path or compatibility problems; it cannot bypass an unavailable/broken
urllib3 package, a network or proxy restriction, or a Telegram outage. Since a
transport error can happen after a POST reached Telegram, automatic fallback
can rarely repeat a request. Use `http_backend="urllib3"` to disable fallback
where duplicate POSTs are unacceptable.

## Native acceleration

An optional C++ CPython extension accelerates Telegram method-name conversion.
It builds when a C++ compiler is available and falls back to Python otherwise.
See [native/README.md](native/README.md). Native code helps CPU-bound work;
network latency is still the main cost of Telegram API calls.

## Releases and package source

GitHub Releases are the **only official distribution channel** for Zeed.
Each versioned GitHub Release includes an installable source archive
(`.tar.gz`). Use the version-specific command in the Install section above.
The PyPI listing is an old, abandoned package entry and will not receive
updates because the maintainer no longer has access to that PyPI account.
