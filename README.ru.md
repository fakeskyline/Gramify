<h1 align="center">Gramify</h1>

<p align="left">
  <a href="https://github.com/fakeskyline/gramify/releases/latest"><img src="https://img.shields.io/github/v/release/fakeskyline/gramify?display_name=tag&style=flat-square&color=8B5CF6" alt="Latest release"></a>
  <a href="https://github.com/fakeskyline/gramify/stargazers"><img src="https://img.shields.io/github/stars/fakeskyline/gramify?style=flat-square&color=E3A008" alt="GitHub stars"></a>
  <a href="https://pypi.org/project/gramify/"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffakeskyline%2FGramify%2Fmain%2F.github%2Fbadges%2Fpypi-version.json&style=flat-square&cacheSeconds=300" alt="PyPI version"></a>
  <br>
  <img src="https://img.shields.io/badge/Python-3.9%20%E2%80%93%203.13-3776AB?style=flat-square" alt="Python 3.9–3.13">
  <a href="https://github.com/fakeskyline/gramify/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/fakeskyline/gramify/ci.yml?branch=main&style=flat-square&label=build" alt="Build status"></a>
  <br>
  <a href="https://core.telegram.org/bots/api"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffakeskyline%2FGramify%2Fmain%2F.github%2Fbadges%2Fbot-api-version.json&style=flat-square" alt="Supported Telegram Bot API version"></a>
  <img src="https://img.shields.io/badge/status-stable-2DA44E?style=flat-square" alt="Stable release">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2DA44E?style=flat-square" alt="MIT License"></a>
  <a href="https://fakeskyline.github.io/GramifyWeb"><img src="https://img.shields.io/badge/Gramify-Site-6C5CE7?style=flat-square" alt="Gramify Site"></a>
</p>

**Gramify** — лёгкий синхронный Python-фреймворк для создания Telegram-ботов с использованием официального Telegram Bot API.

По умолчанию используется `urllib3` с пулом keep-alive соединений. При необходимости можно включить необязательный резервный транспорт `Requests`.

- **Синхронный API** — простые обработчики и удобная отладка.
- **Лёгкая среда выполнения** — `urllib3` является единственной обязательной runtime-зависимостью.
- **Гибкая разработка ботов** — типизированные модели Telegram, маршрутизация обработчиков, FSM, middleware и многое другое.
- **Без асинхронного HTTP-стека** — не требуются `aiohttp` и `httpx`.

Поддерживаются **Python 3.9–3.13**. Установка последней стабильной версии: `pip install gramify`.

**Документация:**

- 🇬🇧 [Документация на английском](README.md)
- 🇷🇺 [Документация на русском](README.ru.md)
- 🇺🇦 [Документація українською](README.uk.md)


## Почему gramify?

По умолчанию Gramify использует `urllib3` с пулом keep-alive соединений.
Единственная обязательная runtime-зависимость — urllib3; Requests служит необязательным резервным вариантом.

- **Компактный** — одна обязательная runtime-зависимость
- **Синхронный** — простые обработчики и отладка
- **Гибкий** — типизированные модели и динамический доступ к методам Telegram Bot API

## Установка

Установите последнюю стабильную версию из PyPI:

```bash
pip install gramify
```

Чтобы установить Gramify с необязательным резервным транспортом Requests:

```bash
pip install "gramify[requests]"
```

Требуется Python 3.9 или новее. Чтобы установить конкретную версию:

```bash
python -m pip install "gramify==1.5.67"
```

PyPI — официальный канал распространения пакета. Исходный код и историю
разработки можно найти в [репозитории GitHub](https://github.com/fakeskyline/gramify).

## Быстрый старт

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

Запустите командой `python bot.py`. Никогда не публикуйте токен бота на GitHub.

<details>
<summary>Другие примеры: FSM, inline-режим, middleware и webhook</summary>

## Пример FSM

`Bot` автоматически создаёт `MemoryStorage`. Отдельно инициализировать FSM не нужно. Каждый обработчик, принимающий второй аргумент `data`, получает `FSMContext` в `data["state"]`, даже если у обработчика нет фильтра `state=`.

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

## Хранение FSM и сохранение прогресса

`Bot` по умолчанию использует `MemoryStorage`. Оно подходит для разработки,
тестирования и коротких диалогов в одном процессе, но состояние и данные
теряются после остановки процесса. `BaseStorage` — это интерфейс для
собственного хранилища; сам по себе он ничего не сохраняет.

Чтобы диалоги переживали перезапуск бота, выберите постоянное хранилище:

```python
from gramify import Bot, SQLiteStorage

bot = Bot("YOUR_TOKEN", storage=SQLiteStorage("bot_state.db"))
```

`SQLiteStorage` использует `sqlite3` из стандартной библиотеки Python,
включает журналирование WAL и синхронизирует доступ потоков к соединению.
Дополнительные runtime-зависимости не нужны. `FileStorage("fsm.json")` —
лёгкая альтернатива на JSON: запись выполняется во временный файл с
уникальным именем и атомарно заменяет основной файл; потоки, использующие
один экземпляр хранилища, синхронизированы. Используйте один экземпляр
`FileStorage` на файл: разные процессы и экземпляры не используют общую
блокировку. Оба постоянных хранилища явно передают ошибки файлов, JSON и
базы данных, а не скрывают потерю прогресса. Храните файлы на постоянном
накопителе и делайте резервные копии. Для нескольких машин реализуйте
`BaseStorage` с общим backend, например Redis. При завершении работы бота
с `SQLiteStorage` вызывайте `bot.fsm_storage.close()`.

## Inline-режим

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

## Модель конкурентности

По умолчанию `run_polling(workers=1)` обрабатывает обновления синхронно в потоке polling. Если `workers` больше 1, Gramify использует `concurrent.futures.ThreadPoolExecutor` (**потоки, а не процессы**) и отправляет обновления в пул. Обработчики могут выполняться одновременно и завершаться не по порядку. Потоки полезны для задач с ожиданием ввода-вывода; GIL Python ограничивает параллельное выполнение CPU-bound кода.

Встроенные FSM-хранилища делают каждую операцию чтения-изменения-записи `update_data()` атомарной (потокобезопасной; SQLite также использует транзакцию базы данных). Последовательность отдельных вызовов, например `set_state()`, а затем `update_data()`, или весь обработчик не является одной транзакцией. При нескольких workers обработчики одного пользователя могут пересекаться; для упорядоченных переходов состояния используйте синхронизацию на уровне пользователя/чата.

## Возможности

- Long-polling и webhook (stdlib `http.server`)
- Inline-режим и обработчик диалогов
- FSM: `MemoryStorage`, `FileStorage`, `SQLiteStorage`
- Middleware: логирование, ограничение частоты, измерение времени
- Фильтры: `Command`, `Text`, `Regexp`, `ContentTypes`, `ChatType`, `ChatId`, `UserId`, `CallbackData`, `Func`
- Операторы фильтров: `&`, `|`, `~`
- Отправка файлов, опросы, геолокация, контакты, dice
- Разбиение длинных сообщений
- Защита: обход путей, лимиты размера, защита от ReDoS, скрытие токенов, дедупликация, параметризованные SQLite-запросы
- Обязательная зависимость: `urllib3`; необязательный fallback: `requests`

## Совместимость с Bot API 6.0–10.5

Gramify поддерживает набор методов Telegram Bot API от **6.0 до 10.5**. Помимо готовых обёрток, методы можно вызывать динамически:

```python
bot.set_my_settings(callback_query_mode="all")  # Bot API 10.5
result = bot.call("someNewMethod", required_parameter="value")
```

Новые поля в `Update` сохраняются и доступны. Известные объекты имеют отдельные runtime-классы моделей, а сгенерированный `bot.pyi` содержит сигнатуры методов. Telegram проверяет параметры и доступность методов на своей стороне.

## Честное сравнение фреймворков

| Область | Gramify | pyTelegramBotAPI (TeleBot) | aiogram |
|---|---|---|---|
| Модель программирования | Синхронная | В основном синхронная; также есть async API | Асинхронная (asyncio) |
| Обязательные runtime-зависимости | urllib3 | Смотрите метаданные установленного релиза | Смотрите метаданные установленного релиза |
| Встроенный FSM | Да: память, JSON-файл, SQLite | Есть состояния и хранилища; детали зависят от релиза | Да: FSM с настраиваемым хранилищем |
| Совместимость с Telegram API | Типизированные модели, динамические вызовы методов и сохранение неизвестных полей Update | Методы и типы установленной версии | Типизированные методы и модели установленной версии |
| Для чего подходит | Небольшие синхронные боты и простое развёртывание | Тем, кто уже использует API TeleBot | Асинхронные приложения и крупные async-системы |

Это общее ориентирование, а не бенчмарк и не утверждение, что один фреймворк
всегда быстрее другого. Число зависимостей и поддержка Bot API меняются между
релизами — сравнивайте конкретные версии. Динамический вызов Gramify помогает
совместимости с новыми методами, но не гарантирует, что Telegram уже принимает
любой новый метод или параметр.

## Документация

- [Примеры ботов](examples/README.md)
- [Необязательные тесты производительности и памяти](benchmarks/README.md)
- [Руководство по переходу с TeleBot](MIGRATION.md)
- [Политика безопасности](SECURITY.md)
- [Как внести вклад и настроить pre-commit](CONTRIBUTING.md)
- [Краткое руководство для начинающих (ABOUT.ru.md)](ABOUT.ru.md)
- [История изменений](CHANGELOG.ru.md)
- [Нативное расширение](native/README.md)
- [Пример echo-бота](examples/echo_bot.py)

## Лицензия

Gramify распространяется по разрешительной лицензии **MIT** и может использоваться в открытых и проприетарных проектах, включая коммерческие приложения. При распространении сохраняйте уведомление об авторских правах и лицензию. См. [LICENSE](LICENSE).

## Резервный HTTP-транспорт

По умолчанию используется backend `auto`: сначала Gramify применяет urllib3, а после транспортной ошибки переключается на Requests, если он установлен. Чтобы принудительно выбрать backend, задайте `http_backend="urllib3"` или `http_backend="requests"`.

Сам Requests использует urllib3, поэтому fallback может помочь при проблемах с прямым HTTP-клиентом Gramify или совместимостью, но не обойдёт неисправный пакет urllib3, ограничения сети/прокси или сбой Telegram. Транспортная ошибка может возникнуть уже после обработки POST на стороне Telegram, поэтому fallback иногда повторяет запрос. Используйте `http_backend="urllib3"`, если повторные POST недопустимы.

## Нативное ускорение

Необязательное расширение C++ CPython ускоряет преобразование имён методов. Оно собирается при наличии C++ компилятора, иначе используется Python-реализация. Это ускоряет CPU-bound операции; основная задержка вызовов Telegram API всё равно связана с сетью.

## Релизы и источник пакета

PyPI — официальный канал распространения опубликованных версий Gramify. Установка выполняется командой `python -m pip install --upgrade gramify`. В GitHub Releases по-прежнему доступны архивы исходников, SHA-256 контрольные суммы и комплекты подписей Sigstore.
