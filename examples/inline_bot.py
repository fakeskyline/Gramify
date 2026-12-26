"""Minimal inline-mode bot.

Enable inline mode for your bot with @BotFather, then set:
    TELEGRAM_BOT_TOKEN=...
Run: python examples/inline_bot.py
"""
import os

from gramify import Bot, InlineQueryResultArticle

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
bot = Bot(TOKEN)


@bot.inline_query_handler()
def answer_inline(query):
    text = (query.query or "").strip()
    if not text:
        results = [
            InlineQueryResultArticle(
                id="help",
                title="Try searching for a word",
                description="Type a query after the bot username.",
                input_message_content={
                    "message_text": "Open inline mode and enter a search term."
                },
            )
        ]
    else:
        results = [
            InlineQueryResultArticle(
                id=f"echo-{index}",
                title=f"Send: {text}",
                description="Insert your query into the chat.",
                input_message_content={"message_text": text},
            )
            for index in range(1, 4)
        ]

    bot.answer_inline_query(query.id, results, cache_time=5)


if __name__ == "__main__":
    bot.run_polling()
