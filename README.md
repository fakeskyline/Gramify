# gramify

**Fast, dependency-light Telegram Bot API framework with an optional Requests fallback.**
Synchronous Python. No aiohttp or httpx.

[![CI](https://github.com/fakeskyline/gramify/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/fakeskyline/gramify/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/fakeskyline/gramify?display_name=tag&cacheSeconds=300)](https://github.com/fakeskyline/gramify/releases/latest)
![Python](https://img.shields.io/badge/CI_Python-3.10%20%7C%203.12%20%7C%203.13-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
![PyPI](https://img.shields.io/badge/PyPI-Unavailable-red)
[![Glory to Ukraine](https://img.shields.io/badge/Glory%20to%20Ukraine-%F0%9F%87%BA%F0%9F%87%A6-0057B7?style=flat)](https://en.wikipedia.org/wiki/Ukraine)

[English](README.md) | [Русский](README.ru.md) | [Українська](README.uk.md)

## Why gramify?

Gramify uses `urllib3` with a keep-alive connection pool by default. Its only
required runtime dependency is urllib3; Requests is an optional fallback.

- **Small** — one required runtime dependency
- **Sync** — straightforward handlers and debugging
- **Flexible** — typed models and dynamic access to Telegram Bot API methods

## Install

Install the latest stable source archive from GitHub Releases using this
version-independent URL:

```bash
python -m pip install --upgrade https://github.com/fakeskyline/gramify/releases/latest/download/gramify.tar.gz
```

For the optional Requests fallback:

```bash
python -m pip install --upgrade "gramify[requests] @ https://github.com/fakeskyline/gramify/releases/latest/download/gramify.tar.gz"
```

Requires Python 3.9+.

**Release security:** GitHub Releases provide source archives with SHA-256
checksums and keyless Sigstore signature bundles signed by the project's
GitHub Actions release workflow. Verify the checksum and signature before
installing.

**PyPI is unavailable for this project.** The existing listing is outdated
because the maintainer lost access to the PyPI account. New versions are
published only through [GitHub Releases](https://github.com/fakeskyline/gramify/releases);
do not install the obsolete package by name from the default package index.

## Quick start

```python
from gramify import Bot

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

Run it with `python bot.py`. Never commit your bot token to GitHub.

<details>
<summary>More examples: FSM, inline mode, middleware, and webhook</summary>

## FSM example

`Bot` creates a `MemoryStorage` automatically. You do not need to initialize FSM separately. Every handler that accepts the second `data` argument receives an `FSMContext` at `data["state"]`, even when the handler has no `state=` filter.

```python
from gramify import Bot, State, StatesGroup

bot = Bot("YOUR_TOKEN")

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
    bot.send_message(msg.chat.id, "How old are you?")

@bot.message_handler(state=Form.age)
def on_age(msg, data):
    ctx = data["state"]
    ctx.update_data(age=msg.text)
    info = ctx.get_data()
    ctx.clear()
    bot.send_message(msg.chat.id, f"Name: {info['name']}, age: {info['age']}")

bot.run_polling()
```

## FSM storage and persistence

`Bot` uses `MemoryStorage` by default. It is suitable for development and short,
single-process conversations, but its state and data are lost when the process
stops. `BaseStorage` is the interface for implementing a custom backend; it does
not store data by itself.

For conversations that must survive restarts, choose a persistent backend:

```python
from gramify import Bot, SQLiteStorage

bot = Bot("YOUR_TOKEN", storage=SQLiteStorage("bot_state.db"))
```

`SQLiteStorage` uses Python's standard-library `sqlite3` module, enables WAL
journaling, and serializes access to its connection across threads. It adds no
runtime dependency. `FileStorage("fsm.json")` is a lightweight JSON-file
alternative: writes use a unique temporary file and atomic replacement, and
threads sharing one instance are synchronized. Use one `FileStorage` instance
per file; separate processes or separate instances do not share its lock.
Both persistent backends propagate file, JSON, and database errors rather than
silently discarding progress. Keep storage files on persistent storage and
back them up. For multiple machines, implement `BaseStorage` with a shared
backend such as Redis. Call `bot.fsm_storage.close()` when shutting down a bot
that uses `SQLiteStorage`.

## Inline mode

```python
from gramify import Bot, InlineQueryResultArticle

bot = Bot("YOUR_TOKEN")

@bot.inline_query_handler()
def on_inline(query):
    result = InlineQueryResultArticle(
        id="hello",
        title="Send hello",
        input_message_content={"message_text": "Hello!"},
    )
    bot.answer_inline_query(query.id, [result])

bot.run_polling()
```

## Middleware

```python
from gramify import Bot, LoggingMiddleware, ThrottlingMiddleware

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
from gramify import Bot, WebhookServer

bot = Bot("YOUR_TOKEN")

@bot.message_handler(commands=["start"])
def start(msg):
    bot.send_message(msg.chat.id, "Hello via webhook!")

server = WebhookServer(
    bot, host="0.0.0.0", port=8080, path="/webhook",
    secret_token="change-me-to-random-32-chars",
)
server.install("https://your-domain.com/webhook")
server.start(blocking=True)
```

</details>

## Concurrency model

`run_polling(workers=1)` processes updates synchronously in the polling
thread by default. When `workers` is greater than 1, Gramify uses
`concurrent.futures.ThreadPoolExecutor` (**threads, not processes**) and
submits updates to the pool. Handlers may overlap and finish out of order.
Threads can help with I/O-bound handlers; the Python GIL limits parallel
execution of CPU-bound Python code.

Built-in FSM storages make each `update_data()` read-modify-write operation atomic (thread-safe; SQLite also uses a database transaction). A sequence of separate calls such as `set_state()` followed by `update_data()`, or a whole handler, is not one transaction. With multiple polling workers, handlers for the same user can overlap; use per-user/per-chat synchronization when you need ordered state transitions.

## Features

- Long-polling and webhook (stdlib `http.server`)
- Inline mode and conversation handler
- FSM: `MemoryStorage`, `FileStorage`, `SQLiteStorage`
- Middleware: logging, throttling, timing
- Filters: `Command`, `Text`, `Regexp`, `ContentTypes`, `ChatType`,
  `ChatId`, `UserId`, `CallbackData`, `Func`
- Filter operators: `&`, `|`, `~`
- File sending, polls, locations, contacts, dice
- Long-message splitting
- Security: path traversal guard, size limits, ReDoS protection,
  token redaction, deduplication, parameterized SQLite queries
- Required dependency: `urllib3`; optional fallback: `requests`

## Bot API 6.0–10.5 compatibility

Gramify covers the Telegram Bot API method surface from **6.0 through 10.5**.
Convenience wrappers remain available; methods can also be called dynamically:

```python
bot.set_my_settings(callback_query_mode="all")  # Bot API 10.5
result = bot.call("someNewMethod", required_parameter="value")
```

New fields in `Update` are preserved and exposed. Known objects have
distinct runtime model classes, and the generated `bot.pyi` provides
endpoint signatures. Telegram validates method parameters and availability
server-side.

## Documentation

- [Full beginner's guide (ABOUT.md)](ABOUT.md)
- [Changelog](CHANGELOG.md)
- [Native extension](native/README.md)
- [Echo bot example](examples/echo_bot.py)

## License

Gramify uses the permissive **MIT License** so it can be used in open-source
and proprietary projects, including commercial applications. Keep the
copyright and license notice with redistributed copies. See [LICENSE](LICENSE).

## HTTP transport fallback

The default backend is `auto`: Gramify uses urllib3 first and switches to
Requests after a transport-level failure if Requests is installed. Select
`http_backend="urllib3"` or `http_backend="requests"` to force a backend.

Requests itself uses urllib3 internally, so this can help with Gramify's direct
client path or compatibility problems; it cannot bypass a broken urllib3
package, network/proxy restriction, or Telegram outage. Since a transport
error can happen after a POST reached Telegram, automatic fallback can rarely
repeat a request. Use `http_backend="urllib3"` where duplicate POSTs are
unacceptable.

## Native acceleration

An optional C++ CPython extension accelerates method-name conversion. It
builds when a C++ compiler is available and falls back to Python otherwise.
It helps CPU-bound work; network latency remains the main cost of Telegram
API calls.

## Releases and package source

GitHub Releases are the only official distribution channel. Each release
includes a versioned source archive and the stable `gramify.tar.gz` asset
served from the latest-release URL, along with SHA-256 checksums and Sigstore
signature bundles.

The PyPI listing is an old, abandoned package entry and will not receive
updates because the maintainer no longer has access to that account.
