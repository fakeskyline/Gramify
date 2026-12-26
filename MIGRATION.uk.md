# Перехід із TeleBot (pyTelegramBotAPI) на Gramify

Цей посібник описує поширений синхронний стиль TeleBot. Gramify не є повною заміною з гарантованою сумісністю: під час перенесення реального бота перевірте фільтри обробників, типи значень, що повертаються, сховище та обробку помилок.

## Коротке порівняння

| TeleBot | Gramify |
|---|---|
| `import telebot` | `from gramify import Bot` |
| `bot = telebot.TeleBot(TOKEN)` | `bot = Bot(TOKEN)` |
| `@bot.message_handler(commands=["start"])` | Та сама форма декоратора: `@bot.message_handler(commands=["start"])` |
| `bot.send_message(chat_id, text)` | `bot.send_message(chat_id, text)` |
| `bot.infinity_polling()` / `bot.polling()` | `bot.run_polling()` |
| `@bot.callback_query_handler(func=...)` | `@bot.callback_query_handler(func=...)` |
| Сховище станів TeleBot / власне налаштування FSM | `State`, `StatesGroup`, `MemoryStorage`, `FileStorage` або `SQLiteStorage` |
| Специфічні винятки TeleBot | `TelegramError`, `ValidationError`, `SecurityError` |

## Мінімальне перенесення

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

## Важливі відмінності, які потрібно перевірити

- **Життєвий цикл polling:** використовуйте `run_polling()` для керованого життєвого циклу, зокрема звільнення ресурсів. `polling()` — цикл нижчого рівня.
- **Аргументи обробників:** обробники Gramify можуть приймати другий аргумент `data`. Він містить `bot`, `state` та `update`; `data["state"]` — це `FSMContext`.
- **Початкові налаштування FSM:** за замовчуванням Gramify створює сховище в пам’яті. Після зупинки процесу стан втрачається. Для збереження використовуйте `SQLiteStorage("bot.db")` або `FileStorage("fsm.json")`.
- **Паралельність:** `run_polling(workers=N)` використовує потоки, а не завдання asyncio. Обробники можуть виконуватися одночасно. За `N > 1` не розраховуйте на послідовну обробку.
- **Методи API:** Gramify має зручні обгортки для поширених операцій, а динамічні виклики доступні через `bot.api.call("method_name", ...)`. Telegram залишається основним джерелом інформації щодо доступності методів і параметрів.
- **Моделі:** об’єкти Telegram перетворюються на моделі Gramify. Перевіряйте поля повернених об’єктів, а не покладайтеся на класи TeleBot.
- **Помилки:** перехоплюйте документовані винятки Gramify; видаліть імпорти винятків TeleBot.
- **Асинхронний код:** цей посібник призначений для синхронного TeleBot. Якщо проєкт використовує `AsyncTeleBot`, заздалегідь сплануйте явне перетворення async-коду на sync-код, а не механічну заміну назв.

## Встановлення

~~~bash
python -m pip install --upgrade gramify
~~~

Див. [приклади](examples/README.md), [основний README](README.md) та [повний посібник для початківців](ABOUT.md).
