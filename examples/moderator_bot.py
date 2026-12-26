"""Small group-moderation example.

The bot must be an administrator with the required delete/ban permissions.
Set TELEGRAM_BOT_TOKEN and MODERATOR_IDS (comma-separated numeric user IDs).
Commands operate on the message being replied to:
    /delete — delete the replied-to message
    /ban — ban its sender from the group
"""
import os

from gramify import Bot, TelegramError

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ADMIN_IDS = {
    int(value.strip())
    for value in os.environ.get("MODERATOR_IDS", "").split(",")
    if value.strip()
}
bot = Bot(TOKEN)


def is_moderator(message):
    user = message.from_user
    return user is not None and user.id in ADMIN_IDS


def replied_message(message):
    target = message.reply_to_message
    if target is None:
        bot.send_message(message.chat.id, "Reply to the message you want to moderate.")
        return None
    return target


@bot.message_handler(commands=["start", "help"])
def help_command(message):
    bot.send_message(
        message.chat.id,
        "Moderator commands (reply to a message):\n"
        "/delete — delete message\n"
        "/ban — ban the message sender",
    )


@bot.message_handler(commands=["delete"])
def delete_command(message):
    if not is_moderator(message):
        bot.send_message(message.chat.id, "You are not on the moderator allowlist.")
        return
    target = replied_message(message)
    if target is None:
        return
    try:
        bot.api.call(
            "delete_message",
            chat_id=message.chat.id,
            message_id=target.message_id,
        )
    except TelegramError:
        bot.send_message(message.chat.id, "Could not delete that message.")
        return
    bot.send_message(message.chat.id, "Message deleted.")


@bot.message_handler(commands=["ban"])
def ban_command(message):
    if not is_moderator(message):
        bot.send_message(message.chat.id, "You are not on the moderator allowlist.")
        return
    target = replied_message(message)
    if target is None:
        return
    if target.from_user is None:
        bot.send_message(message.chat.id, "This message has no user to ban.")
        return
    try:
        bot.api.call(
            "ban_chat_member",
            chat_id=message.chat.id,
            user_id=target.from_user.id,
        )
    except TelegramError:
        bot.send_message(message.chat.id, "Could not ban that user.")
        return
    bot.send_message(message.chat.id, "User banned.")


if __name__ == "__main__":
    if not ADMIN_IDS:
        raise SystemExit("Set MODERATOR_IDS to at least one trusted numeric user ID.")
    bot.run_polling()
