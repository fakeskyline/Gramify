# Migrating from TeleBot (pyTelegramBotAPI) to Gramify

This guide covers the common synchronous TeleBot style. It is not a drop-in
compatibility layer: review handler filters, return types, storage, and error
handling when porting a real bot.

## Quick comparison

| TeleBot | Gramify |
|---|---|
| import telebot | from gramify import Bot |
| bot = telebot.TeleBot(TOKEN) | bot = Bot(TOKEN) |
| @bot.message_handler(commands=["start"]) | Same decorator shape: @bot.message_handler(commands=["start"]) |
| bot.send_message(chat_id, text) | bot.send_message(chat_id, text) |
| bot.infinity_polling() / bot.polling() | bot.run_polling() |
| @bot.callback_query_handler(func=...) | @bot.callback_query_handler(func=...) |
| TeleBot state storage / custom FSM setup | State, StatesGroup, MemoryStorage, FileStorage, or SQLiteStorage |
| TeleBot-specific exception classes | TelegramError, ValidationError, SecurityError |

## Minimal port

TeleBot:

~~~python
import telebot

bot = telebot.TeleBot("TOKEN")

@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(message.chat.id, "Hello!")

bot.infinity_polling()
~~~

Gramify:

~~~python
from gramify import Bot

bot = Bot("TOKEN")

@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(message.chat.id, "Hello!")

if __name__ == "__main__":
    bot.run_polling()
~~~

## Important differences to review

- **Polling lifecycle:** use run_polling() for the managed lifecycle, including
  resource cleanup. polling() is the lower-level loop.
- **Handler arguments:** Gramify handlers can accept a second data argument.
  It contains bot, state, and update; data["state"] is an FSMContext.
- **FSM defaults:** Gramify creates in-memory storage by default. State is lost
  when the process stops. Choose SQLiteStorage("bot.db") or
  FileStorage("fsm.json") when persistence is required.
- **Concurrency:** run_polling(workers=N) uses threads, not asyncio tasks.
  Handlers may overlap. Do not assume sequential processing when N > 1.
- **API methods:** Gramify has convenience wrappers for common operations and
  exposes dynamic calls through bot.api.call("method_name", ...). Telegram
  remains the authority for method and parameter availability.
- **Models:** Telegram objects are parsed into Gramify model objects. Inspect
  returned object fields rather than relying on TeleBot-specific classes.
- **Errors:** catch Gramify's documented exceptions; do not keep TeleBot
  exception imports.
- **Async code:** this guide targets synchronous TeleBot. If your project uses
  AsyncTeleBot, plan an explicit async-to-sync redesign rather than a
  mechanical rename.

## Installation

~~~bash
python -m pip install --upgrade gramify
~~~

See [examples](examples/README.md), the [main README](README.md), and the
[full beginner guide](ABOUT.md).
