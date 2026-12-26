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
    echoing = State()


# Register the echo handler first: it sees the name update before the
# name handler changes the FSM state, so the name is not echoed immediately.
@bot.message_handler(content_types=["text"])
def echo(message, data):
    if (message.text or "").startswith("/"):
        return
    if data["state"].get_state() != Profile.echoing:
        return
    bot.send_message(message.chat.id, f"You said: {message.text}")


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
    data["state"].set_state(Profile.echoing)
    bot.send_message(
        message.chat.id,
        f"Nice to meet you, {name}! Send me any text and I'll echo it.",
    )


if __name__ == "__main__":
    bot.run_polling()
