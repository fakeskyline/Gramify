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

**Gramify** — легкий синхронний Python-фреймворк для створення Telegram-ботів з використанням офіційного Telegram Bot API.

За замовчуванням використовується `urllib3` з keep-alive пулом з’єднань. За потреби можна ввімкнути необов’язковий резервний транспорт `Requests`.

- **Синхронний API** — прості обробники та зручне налагодження.
- **Легке середовище виконання** — `urllib3` є єдиною обов’язковою runtime-залежністю.
- **Гнучка розробка ботів** — типізовані моделі Telegram, маршрутизація обробників, FSM, middleware та багато іншого.
- **Без асинхронного HTTP-стека** — `aiohttp` та `httpx` не потрібні.

Підтримуються **Python 3.9–3.13**. Встановлення останньої стабільної версії: `pip install gramify`.

**Документація:**

- 🇬🇧 [Документація англійською](README.md)
- 🇷🇺 [Документація російською](README.ru.md)
- 🇺🇦 [Документація українською](README.uk.md)


## Чому gramify?

За замовчуванням Gramify використовує `urllib3` з пулом keep-alive з’єднань.
Єдина обов’язкова runtime-залежність — urllib3; Requests є необов’язковим резервним варіантом.

- **Компактний** — одна обов’язкова runtime-залежність
- **Синхронний** — прості обробники та налагодження
- **Гнучкий** — типізовані моделі й динамічний доступ до методів Telegram Bot API

## Встановлення

Установіть найновішу стабільну версію з PyPI:

```bash
pip install gramify
```

Щоб установити Gramify з необов’язковим резервним транспортом Requests:

```bash
pip install "gramify[requests]"
```

Потрібен Python 3.9 або новіший. Щоб установити конкретну версію:

```bash
python -m pip install "gramify==1.5.66"
```

PyPI — офіційний канал поширення пакета. Вихідний код та історію
розробки можна знайти в [репозиторії GitHub](https://github.com/fakeskyline/gramify).

## Швидкий старт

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

Запустіть командою `python bot.py`. Ніколи не публікуйте токен бота на GitHub.

<details>
<summary>Інші приклади: FSM, inline-режим, middleware та webhook</summary>

## Приклад FSM

`Bot` автоматично створює `MemoryStorage`. Окремо ініціалізувати FSM не потрібно. Кожен обробник, який приймає другий аргумент `data`, отримує `FSMContext` у `data["state"]`, навіть якщо не має фільтра `state=`.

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

## Зберігання FSM і збереження прогресу

`Bot` за замовчуванням використовує `MemoryStorage`. Воно підходить для
розробки, тестування та коротких діалогів в одному процесі, але стан і дані
втрачаються після зупинки процесу. `BaseStorage` — це інтерфейс для власного
сховища; сам по собі він нічого не зберігає.

Щоб діалоги переживали перезапуск бота, виберіть постійне сховище:

```python
from gramify import Bot, SQLiteStorage

bot = Bot("YOUR_TOKEN", storage=SQLiteStorage("bot_state.db"))
```

`SQLiteStorage` використовує `sqlite3` зі стандартної бібліотеки Python,
вмикає журналювання WAL і синхронізує доступ потоків до з’єднання.
Додаткові runtime-залежності не потрібні. `FileStorage("fsm.json")` —
легка альтернатива на JSON: запис виконується в тимчасовий файл з унікальним
ім’ям і атомарно замінює основний файл; потоки, що використовують один
екземпляр сховища, синхронізовані. Використовуйте один екземпляр
`FileStorage` на файл: різні процеси та екземпляри не мають спільного
блокування. Обидва постійні сховища явно передають помилки файлів, JSON і
бази даних, а не приховують втрату прогресу. Зберігайте файли на постійному
носії та створюйте резервні копії. Для кількох машин реалізуйте
`BaseStorage` зі спільним backend, наприклад Redis. Під час завершення
роботи бота з `SQLiteStorage` викликайте `bot.fsm_storage.close()`.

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

## Модель конкурентності

За замовчуванням `run_polling(workers=1)` обробляє оновлення синхронно в потоці polling. Якщо `workers` більше за 1, Gramify використовує `concurrent.futures.ThreadPoolExecutor` (**потоки, а не процеси**) і надсилає оновлення до пулу. Обробники можуть виконуватися одночасно й завершуватися не за порядком. Потоки корисні для задач із очікуванням вводу-виводу; GIL Python обмежує паралельне виконання CPU-bound коду.

Вбудовані FSM-сховища роблять кожну операцію читання-зміни-запису `update_data()` атомарною (потокобезпечною; SQLite також використовує транзакцію бази даних). Послідовність окремих викликів, наприклад `set_state()`, а потім `update_data()`, або весь обробник не є однією транзакцією. За кількох workers обробники одного користувача можуть перетинатися; для впорядкованих переходів стану використовуйте синхронізацію на рівні користувача/чату.

## Можливості

- Long-polling і webhook (stdlib `http.server`)
- Inline-режим і обробник діалогів
- FSM: `MemoryStorage`, `FileStorage`, `SQLiteStorage`
- Middleware: логування, обмеження частоти, вимірювання часу
- Фільтри: `Command`, `Text`, `Regexp`, `ContentTypes`, `ChatType`, `ChatId`, `UserId`, `CallbackData`, `Func`
- Оператори фільтрів: `&`, `|`, `~`
- Надсилання файлів, опитування, геолокація, контакти, dice
- Розбиття довгих повідомлень
- Захист: обхід шляхів, обмеження розміру, захист від ReDoS, приховування токенів, дедуплікація, параметризовані SQLite-запити
- Обов’язкова залежність: `urllib3`; необов’язковий fallback: `requests`

## Сумісність із Bot API 6.0–10.5

Gramify підтримує набір методів Telegram Bot API від **6.0 до 10.5**. Окрім готових обгорток, методи можна викликати динамічно:

```python
bot.set_my_settings(callback_query_mode="all")  # Bot API 10.5
result = bot.call("someNewMethod", required_parameter="value")
```

Нові поля в `Update` зберігаються та доступні. Відомі об’єкти мають окремі runtime-класи моделей, а згенерований `bot.pyi` містить сигнатури методів. Telegram перевіряє параметри й доступність методів на своєму боці.

## Чесне порівняння фреймворків

| Сфера | Gramify | pyTelegramBotAPI (TeleBot) | aiogram |
|---|---|---|---|
| Модель програмування | Синхронна | Переважно синхронна; також має async API | Асинхронна (asyncio) |
| Обов’язкові runtime-залежності | urllib3 | Перевіряйте метадані встановленого релізу | Перевіряйте метадані встановленого релізу |
| Вбудований FSM | Так: пам’ять, JSON-файл, SQLite | Є стани й сховища; деталі залежать від релізу | Так: FSM із налаштовуваним сховищем |
| Сумісність із Telegram API | Типізовані моделі, динамічні виклики методів і збереження невідомих полів Update | Методи й типи встановленої версії | Типізовані методи й моделі встановленої версії |
| Для чого підходить | Невеликі синхронні боти та просте розгортання | Розробникам, які вже використовують API TeleBot | Асинхронні застосунки та великі async-системи |

Це загальне орієнтування, а не бенчмарк і не твердження, що один фреймворк
завжди швидший. Кількість залежностей і підтримка Bot API змінюються між
релізами — порівнюйте конкретні версії. Динамічний виклик Gramify допомагає
сумісності з новими методами, але не гарантує, що Telegram уже приймає будь-який
новий метод або параметр.

## Документація

- [Приклади ботів](examples/README.md)
- [Необов’язкові тести продуктивності й пам’яті](benchmarks/README.md)
- [Посібник із переходу з TeleBot](MIGRATION.md)
- [Політика безпеки](SECURITY.md)
- [Як долучитися та налаштувати pre-commit](CONTRIBUTING.md)
- [Стислий посібник для початківців (ABOUT.uk.md)](ABOUT.uk.md)
- [Історія змін](CHANGELOG.uk.md)
- [Нативне розширення](native/README.md)
- [Приклад echo-бота](examples/echo_bot.py)

## Ліцензія

Gramify поширюється за дозвільною ліцензією **MIT** і може використовуватися у відкритих та пропрієтарних проєктах, зокрема комерційних застосунках. Під час розповсюдження зберігайте повідомлення про авторські права та ліцензію. Див. [LICENSE](LICENSE).

## Резервний HTTP-транспорт

За замовчуванням використовується backend `auto`: спочатку Gramify застосовує urllib3, а після транспортної помилки перемикається на Requests, якщо його встановлено. Щоб примусово вибрати backend, задайте `http_backend="urllib3"` або `http_backend="requests"`.

Сам Requests використовує urllib3, тому fallback може допомогти з проблемами прямого HTTP-клієнта Gramify або сумісності, але не обійде несправний пакет urllib3, обмеження мережі/проксі чи збій Telegram. Транспортна помилка може виникнути вже після обробки POST на стороні Telegram, тому fallback іноді повторює запит. Використовуйте `http_backend="urllib3"`, якщо повторні POST неприпустимі.

## Нативне прискорення

Необов’язкове розширення C++ CPython прискорює перетворення назв методів. Воно збирається за наявності C++ компілятора, інакше використовується реалізація Python. Це прискорює CPU-bound операції; основна затримка викликів Telegram API все одно пов’язана з мережею.

## Релізи та джерело пакета

PyPI — офіційний канал поширення опублікованих версій Gramify. Установлення виконується командою `python -m pip install --upgrade gramify`. У GitHub Releases також доступні архіви вихідного коду, контрольні суми SHA-256 і набори підписів Sigstore.
