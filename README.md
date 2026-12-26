<h1 align="center">Gramify</h1>

<p align="center">
  <a href="https://github.com/fakeskyline/gramify/releases/latest"><img src="https://img.shields.io/github/v/release/fakeskyline/gramify?display_name=tag&style=flat-square&color=8B5CF6" alt="Latest release"></a>
  <a href="https://github.com/fakeskyline/gramify/stargazers"><img src="https://img.shields.io/github/stars/fakeskyline/gramify?style=flat-square&color=E3A008" alt="GitHub stars"></a>
  <a href="https://pypi.org/project/gramify/"><img src="https://img.shields.io/pypi/v/gramify?style=flat-square&color=F0A23A" alt="PyPI version"></a>
  <br>
  <img src="https://img.shields.io/badge/Python-3.9%20%E2%80%93%203.13-3776AB?style=flat-square" alt="Python 3.9–3.13">
  <a href="https://github.com/fakeskyline/gramify/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/fakeskyline/gramify/ci.yml?branch=main&style=flat-square&label=build" alt="Build status"></a>
  <a href="https://core.telegram.org/bots/api"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffakeskyline%2FGramify%2Fmain%2F.github%2Fbadges%2Fbot-api-version.json&style=flat-square" alt="Supported Telegram Bot API version"></a>
  <br>
  <img src="https://img.shields.io/badge/status-stable-2DA44E?style=flat-square" alt="Stable release">
  <a href="https://github.com/fakeskyline/gramify/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-2DA44E?style=flat-square" alt="MIT License"></a>
  <a href="https://fakeskyline.github.io/GramifyWeb"><img src="https://img.shields.io/badge/Gramify-Site-6C5CE7?style=flat-square" alt="Gramify Site"></a>
</p>

**Gramify** is a lightweight, synchronous Python framework for building Telegram bots with the official Telegram Bot API. It is designed for developers who prefer a straightforward Python workflow without needing an asynchronous HTTP stack.

Gramify uses **urllib3** with a keep-alive connection pool as its default transport, keeping the required runtime dependencies minimal. An optional **Requests** fallback is available for projects that need an alternative HTTP transport. The framework includes bot handlers, typed Telegram models, FSM storage, middleware, filters, inline mode, long polling, and webhook support.

### Why choose Gramify?

- **Synchronous by design** — write bot handlers using familiar, straightforward Python.
- **Lightweight dependencies** — urllib3 is the only required runtime dependency; Requests is optional.
- **Flexible bot architecture** — use handler routing, filters, middleware, conversations, and finite-state machines.
- **Practical storage options** — choose in-memory, JSON-file, or SQLite-backed FSM storage.
- **Telegram Bot API compatibility** — supports Bot API versions **6.0–10.5**, with dynamic method calls for additional flexibility.
- **Python compatibility** — supports Python **3.9–3.13**.

### Installation

Install the latest stable release from PyPI:

```bash
python -m pip install --upgrade gramify
```

To include the optional Requests transport:

```bash
python -m pip install "gramify[requests]"
```

### Quick start

```python
from gramify import Bot

bot = Bot("YOUR_BOT_TOKEN", parse_mode="HTML")

@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(
        message.chat.id,
        f"Hello, <b>{message.from_user.first_name}</b>!"
    )

@bot.message_handler(content_types=["text"])
def echo(message):
    bot.send_message(message.chat.id, message.text)

if __name__ == "__main__":
    bot.run_polling()
```

Run the example with `python bot.py`. Keep your bot token private and never commit it to source control.

### Documentation

Read the [Gramify documentation and beginner's guide](https://github.com/fakeskyline/Gramify/blob/main/ABOUT.md), or choose your language:

- 🇬🇧 [English documentation](https://github.com/fakeskyline/Gramify/blob/main/ABOUT.md)
- 🇷🇺 [Документация на русском](https://github.com/fakeskyline/Gramify/blob/main/ABOUT.ru.md)
- 🇺🇦 [Документація українською](https://github.com/fakeskyline/Gramify/blob/main/ABOUT.uk.md)

More resources: [Examples](https://github.com/fakeskyline/Gramify/tree/main/examples) · [Changelog](https://github.com/fakeskyline/Gramify/blob/main/CHANGELOG.md) · [Migration guide](https://github.com/fakeskyline/Gramify/blob/main/MIGRATION.md) · [Issue tracker](https://github.com/fakeskyline/Gramify/issues)

## Why gramify?

Gramify uses `urllib3` with a keep-alive connection pool by default. Its only
required runtime dependency is urllib3; Requests is an optional fallback.

- **Small** — one required runtime dependency
- **Sync** — straightforward handlers and debugging
- **Flexible** — typed models and dynamic access to Telegram Bot API methods

## Install

Install the latest stable release from PyPI:

```bash
pip install gramify
```

To install Gramify with the optional Requests transport:

```bash
pip install "gramify[requests]"
```

Requires Python 3.9 or newer. To install a specific release:

```bash
python -m pip install "gramify==1.5.65"
```

PyPI is the official package distribution channel. The source code and
development history are available in the
[GitHub repository](https://github.com/fakeskyline/gramify).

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

## Honest framework comparison

| Area | Gramify | pyTelegramBotAPI (TeleBot) | aiogram |
|---|---|---|---|
| Programming model | Synchronous | Primarily synchronous; also offers async APIs | Asynchronous (asyncio) |
| Required runtime dependencies | urllib3 | Check the installed release metadata | Check the installed release metadata |
| Built-in FSM | Yes: memory, JSON file, SQLite | State and storage facilities; details vary by release | Yes: FSM with configurable storage |
| Telegram API compatibility | Typed models, dynamic method calls, unknown Update fields preserved | Methods and types supplied by the installed release | Typed methods and models supplied by the installed release |
| Best fit | Small synchronous bots and straightforward deployment | Developers already using the TeleBot API | Async applications and larger async bot systems |

This is an orientation, not a benchmark or a claim that one framework is
universally faster. Dependency counts and supported Bot API methods change
between releases; compare the exact versions you plan to deploy. Gramify's
dynamic call path is a forward-compatibility option, not a guarantee that
Telegram accepts every new method or parameter.

## Documentation

- [Full beginner's guide (ABOUT.md)](ABOUT.md)
- [Русское руководство](ABOUT.ru.md) · [Український посібник](ABOUT.uk.md)
- [Changelog](CHANGELOG.md) · [История изменений](CHANGELOG.ru.md) · [Історія змін](CHANGELOG.uk.md)
- [Native extension](native/README.md)
- [Examples directory](examples/README.md)
- [Optional performance and memory benchmarks](benchmarks/README.md)
- [TeleBot migration guide](MIGRATION.md)
- [Security policy](SECURITY.md)
- [Contributing and pre-commit setup](CONTRIBUTING.md)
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

PyPI is the official distribution channel for released Gramify packages. Install with `python -m pip install --upgrade gramify`. GitHub Releases remain available for source archives, SHA-256 checksums, and Sigstore signature bundles.
