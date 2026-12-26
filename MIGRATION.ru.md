# Переход с TeleBot (pyTelegramBotAPI) на Gramify

Это руководство описывает распространённый синхронный стиль TeleBot. Gramify не является полной заменой с гарантированной совместимостью: при переносе реального бота проверьте фильтры обработчиков, типы возвращаемых значений, хранилище и обработку ошибок.

## Краткое сравнение

| TeleBot | Gramify |
|---|---|
| `import telebot` | `from gramify import Bot` |
| `bot = telebot.TeleBot(TOKEN)` | `bot = Bot(TOKEN)` |
| `@bot.message_handler(commands=["start"])` | Та же форма декоратора: `@bot.message_handler(commands=["start"])` |
| `bot.send_message(chat_id, text)` | `bot.send_message(chat_id, text)` |
| `bot.infinity_polling()` / `bot.polling()` | `bot.run_polling()` |
| `@bot.callback_query_handler(func=...)` | `@bot.callback_query_handler(func=...)` |
| Хранилище состояний TeleBot / собственная настройка FSM | `State`, `StatesGroup`, `MemoryStorage`, `FileStorage` или `SQLiteStorage` |
| Специфичные исключения TeleBot | `TelegramError`, `ValidationError`, `SecurityError` |

## Минимальный перенос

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

## Важные различия, которые нужно проверить

- **Жизненный цикл polling:** используйте `run_polling()` для управляемого жизненного цикла, включая освобождение ресурсов. `polling()` — цикл более низкого уровня.
- **Аргументы обработчиков:** обработчики Gramify могут принимать второй аргумент `data`. Он содержит `bot`, `state` и `update`; `data["state"]` — это `FSMContext`.
- **Настройки FSM по умолчанию:** Gramify по умолчанию создаёт хранилище в памяти. После остановки процесса состояние теряется. Для сохранения используйте `SQLiteStorage("bot.db")` или `FileStorage("fsm.json")`.
- **Параллельность:** `run_polling(workers=N)` использует потоки, а не задачи asyncio. Обработчики могут выполняться одновременно. При `N > 1` не рассчитывайте на последовательную обработку.
- **Методы API:** в Gramify есть удобные обёртки для распространённых операций, а динамические вызовы доступны через `bot.api.call("method_name", ...)`. Telegram остаётся источником истины относительно доступности методов и параметров.
- **Модели:** объекты Telegram преобразуются в модели Gramify. Проверяйте поля возвращаемых объектов, а не полагайтесь на классы TeleBot.
- **Ошибки:** перехватывайте документированные исключения Gramify; удалите импорты исключений TeleBot.
- **Асинхронный код:** это руководство предназначено для синхронного TeleBot. Если проект использует `AsyncTeleBot`, заранее спланируйте явную переработку async-кода в sync-код, а не механическую замену имён.

## Установка

~~~bash
python -m pip install --upgrade gramify
~~~

См. [примеры](examples/README.md), [основной README](README.md) и [полное руководство для начинающих](ABOUT.md).
