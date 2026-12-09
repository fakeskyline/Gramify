from gramify import Bot, InlineKeyboardButton, InlineKeyboardMarkup

TOKEN = "YOUR_TOKEN_HERE"

bot = Bot(TOKEN, parse_mode="HTML")


@bot.message_handler(commands=["start"])
def on_start(msg):
    keyboard = InlineKeyboardMarkup().row(
        InlineKeyboardButton("Say hi", callback_data="hi"),
        InlineKeyboardButton("Google", url="https://google.com"),
    )
    bot.send_message(
        msg.chat.id,
        f"Hi, <b>{msg.from_user.first_name}</b>!\n"
        "Press a button or send anything.",
        reply_markup=keyboard,
    )


@bot.callback_query_handler(func=lambda query: query.data == "hi")
def on_hi(query):
    bot.answer_callback_query(query.id, text="Hello!")
    bot.send_message(query.message.chat.id, "You pressed the button!")


@bot.message_handler(content_types=["text"])
def echo(msg):
    bot.send_message(msg.chat.id, f"You said: <b>{msg.text}</b>")


if __name__ == "__main__":
    bot.run_polling()
