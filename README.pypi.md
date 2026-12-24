# Gramify

**Gramify** is a fast, dependency-light Python framework for working with the Telegram Bot API.

It provides a simple bot interface, update handlers, filters, middleware, FSM support, and flexible HTTP transport.

## Features

- Telegram Bot API support, including modern API features.
- Simple message, command, callback query, and update handlers.
- Filters and middleware for organizing bot logic.
- Finite State Machine (FSM) support.
- Memory, file, and SQLite storage options.
- Lightweight HTTP transport based on `urllib3`.
- Optional `requests` transport fallback.
- Python 3.9+ support.

## Installation

Install the latest version:

```bash
pip install gramify
```

To install with the optional Requests transport:

```bash
pip install "gramify[requests]"
```

## Quick start

```python
from gramify import Bot

bot = Bot("YOUR_BOT_TOKEN", parse_mode="HTML")

@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(message.chat.id, "Hello from Gramify!")

bot.polling()
```

Replace `YOUR_BOT_TOKEN` with your Telegram bot token.

## Documentation

- [GitHub repository](https://github.com/fakeskyline/Gramify)
- [English documentation](https://github.com/fakeskyline/Gramify/blob/main/README.md)
- [Русская документация](https://github.com/fakeskyline/Gramify/blob/main/README.ru.md)
- [Українська документація](https://github.com/fakeskyline/Gramify/blob/main/README.uk.md)
- [Changelog](https://github.com/fakeskyline/Gramify/blob/main/CHANGELOG.md)
- [Releases](https://github.com/fakeskyline/Gramify/releases)
- [Report an issue](https://github.com/fakeskyline/Gramify/issues)

## License

Gramify is distributed under the [MIT License](https://github.com/fakeskyline/Gramify/blob/main/LICENSE).

**Developer:** Shapex

- [PyPI project](https://pypi.org/project/gramify/)
- [GitHub](https://github.com/fakeskyline/Gramify)
