<h1 align="center">Gramify</h1>

<p align="center">
  <a href="https://github.com/fakeskyline/Gramify/releases/latest"><img src="https://img.shields.io/github/v/release/fakeskyline/Gramify?display_name=tag&style=flat-square&color=8B5CF6" alt="Latest release"></a>
  <a href="https://github.com/fakeskyline/Gramify/stargazers"><img src="https://img.shields.io/github/stars/fakeskyline/Gramify?style=flat-square&color=E3A008" alt="GitHub stars"></a>
  <a href="https://pypi.org/project/gramify/"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffakeskyline%2FGramify%2Fmain%2F.github%2Fbadges%2Fpypi-version.json&style=flat-square&cacheSeconds=300" alt="PyPI version"></a>
  <br>
  <img src="https://img.shields.io/badge/Python-3.9%20%E2%80%93%203.13-3776AB?style=flat-square" alt="Python 3.9–3.13">
  <a href="https://github.com/fakeskyline/Gramify/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/fakeskyline/Gramify/ci.yml?branch=main&style=flat-square&label=build" alt="Build status"></a>
  <a href="https://core.telegram.org/bots/api"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffakeskyline%2FGramify%2Fmain%2F.github%2Fbadges%2Fbot-api-version.json&style=flat-square" alt="Supported Telegram Bot API version"></a>
  <br>
  <img src="https://img.shields.io/badge/status-stable-2DA44E?style=flat-square" alt="Stable release">
  <a href="https://github.com/fakeskyline/Gramify/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-2DA44E?style=flat-square" alt="MIT License"></a>
  <a href="https://fakeskyline.github.io/GramifyWeb"><img src="https://img.shields.io/badge/Gramify-Site-6C5CE7?style=flat-square" alt="Gramify Site"></a>
</p>

**Gramify** is a lightweight, synchronous Python framework for building Telegram bots with the official Telegram Bot API. It is designed for developers who want a clear, familiar Python workflow without introducing an asynchronous HTTP stack.

By default, Gramify uses **urllib3** with a keep-alive connection pool. This keeps the required runtime dependency set small while providing reusable HTTP connections. An optional **Requests** transport is available for projects that prefer it.

The framework brings together message and update handlers, filters, middleware, finite-state machines (FSM), conversations, typed Telegram objects, inline mode, long polling, and webhook support. Built-in FSM storage options include in-memory, JSON-file, and SQLite backends.

### Why choose Gramify?

- **Synchronous by design** — write handlers with ordinary Python functions and straightforward control flow.
- **Lightweight runtime** — `urllib3` is the only required runtime dependency; `Requests` is optional.
- **Flexible handler system** — register handlers for messages, callbacks, inline queries, and other Bot API updates.
- **Filters and middleware** — organize bot logic with reusable filters, logging, throttling, and timing middleware.
- **FSM and conversations** — manage user flows with state storage and generator-based multi-step conversations.
- **Persistent storage** — choose memory, JSON-file, or SQLite storage depending on your application.
- **Modern Telegram support** — supports Telegram Bot API **10.5**, with dynamic API method access for additional flexibility.
- **Python compatibility** — supports Python **3.9–3.13**.

### Installation

Install the latest stable release:

```bash
python -m pip install --upgrade gramify
```

To enable the optional Requests transport:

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

Replace `YOUR_BOT_TOKEN` with the token provided by BotFather. Keep it private and never commit it to source control.

### Documentation and resources

Choose the documentation language that works best for you:

- 🇬🇧 [English documentation](https://github.com/fakeskyline/Gramify/blob/main/ABOUT.md)
- 🇷🇺 [Документация на русском](https://github.com/fakeskyline/Gramify/blob/main/ABOUT.ru.md)
- 🇺🇦 [Документація українською](https://github.com/fakeskyline/Gramify/blob/main/ABOUT.uk.md)

Additional project resources:

- [Official Gramify website](https://fakeskyline.github.io/GramifyWeb/)
- [Examples](https://github.com/fakeskyline/Gramify/tree/main/examples)
- [Changelog](https://github.com/fakeskyline/Gramify/blob/main/CHANGELOG.md)
- [Migration guide](https://github.com/fakeskyline/Gramify/blob/main/MIGRATION.md)
- [Contributing guide](https://github.com/fakeskyline/Gramify/blob/main/CONTRIBUTING.md)
- [Report a bug or request a feature](https://github.com/fakeskyline/Gramify/issues)

### License

Gramify is open-source software distributed under the [MIT License](https://github.com/fakeskyline/Gramify/blob/main/LICENSE).
