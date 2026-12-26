# Gramify examples

The new examples use the TELEGRAM_BOT_TOKEN environment variable. Older
examples may still contain a YOUR_TOKEN_HERE placeholder; replace it locally
and never commit a real token.

| File | What it demonstrates |
|---|---|
| [echo_bot.py](echo_bot.py) | Basic messages and callback buttons |
| [echo_fsm_bot.py](echo_fsm_bot.py) | A short FSM flow followed by an echo handler |
| [fsm_bot.py](fsm_bot.py) | Multi-step form using FSM state and data |
| [inline_bot.py](inline_bot.py) | Inline queries and article results |
| [moderator_bot.py](moderator_bot.py) | Reply-based delete/ban commands with a moderator allowlist |
| [conversation_bot.py](conversation_bot.py) | Generator-based conversations |
| [middleware_bot.py](middleware_bot.py) | Logging and throttling middleware |
| [webhook_bot.py](webhook_bot.py) | Webhook server setup |
| [telegram_features.py](telegram_features.py) | Additional Telegram Bot API methods |

## Run an example

~~~bash
python -m pip install --upgrade gramify
export TELEGRAM_BOT_TOKEN="your-token"
python examples/inline_bot.py
~~~

On Windows PowerShell, set the variable with
$env:TELEGRAM_BOT_TOKEN="your-token".

The moderator example also requires MODERATOR_IDS, a comma-separated list
of numeric Telegram user IDs. The bot must be an administrator in the group
with the specific permissions required by each command. Test moderation in a
private test group first.
