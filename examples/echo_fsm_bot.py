"""Echo bot with a short FSM onboarding flow.

Set TELEGRAM_BOT_TOKEN before running:
    python examples/echo_fsm_bot.py
"""
import os

from gramify import Bot, State, StatesGroup

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
bot = Bot(TOKEN)


class Profile(StatesGroup):
    waiting_for_name = State()


@bot.message_handler(commands=["start"])
def start(message, data):
    data["state"].set_state(Profile.waiting_for_name)
    bot.send_message(message.chat.id, "Hi! What should I call you?")


@bot.message_handler(state=Profile.waiting_for_name)
def save_name(message, data):
    name = (message.text or "").strip()
    if not name:
        bot.send_message(message.chat.id, "Please send a text name.")
        return

    data["state"].update_data(name=name)
    data["state"].set_state(None)
    bot.send_message(
        message.chat.id,
        f"Nice to meet you, {name}! Send me any text and I'll echo it.",
    )


@bot.message_handler(content_types=["text"])
def echo(message, data):
    bot.send_message(message.chat.id, f"You said: {message.text}")


if __name__ == "__main__":
    bot.run_polling()
