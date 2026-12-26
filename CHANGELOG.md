## [1.5.67] — 2026-12-27

### Fixed

- Routed `send_ephemeral_message()` through the official `sendMessage` method using `ephemeral_message_parameters`, matching Bot API 10.3+.
- Added callback-query-only ephemeral replies without requiring `chat_id`, while preserving group/supergroup validation for targeted `receiver_user_id` messages.
- Parsed `guest_message` updates as `Message` objects instead of the unrelated generic `GuestMessage` model.
- Expanded `Message.content_type` to recognize newer service-message fields, including community events, managed-bot events, suggested-post events, and TON wallet transfers.
- Added `Bot.close_api()` for Telegram's `close` endpoint so it no longer conflicts with `Bot.close()`, which releases Gramify's local resources.
- Implemented `request_timeout` as a transport-level read timeout for both urllib3 and Requests; it is no longer sent to Telegram as an unsupported JSON parameter.
- Completed runtime and static declarations for all Bot API 10.5 Update variants and added field hints for ephemeral-message and community models.

### Improved

- Added regression tests for ephemeral-message routing, callback-only replies, guest-message parsing, service-message detection, the API `close` endpoint, and per-request timeouts.
- Updated runtime and package metadata to version 1.5.67.

## [1.5.66] — 2026-12-26

### Fixed

- Escaped literal backslashes in MarkdownV2 text, preventing user-supplied paths and similar text from breaking Telegram formatting.
- Made the Command filter safely reject a message containing only its prefix, and corrected handling of multi-character command prefixes.
- Added validation for command names, callback-data prefixes, regular-expression inputs, and empty inline-query text filters.
- Validated throttling rates and cleanup intervals, preventing invalid settings such as cleanup_every=0 from crashing handler dispatch.
- Validated HTTP pool size, connection/read timeouts, retry counts, and streamed file chunk sizes before starting transport operations.
- Made malformed non-sliceable API response values produce a TelegramError instead of triggering a secondary slicing exception.
- Added validation for webhook paths, ports, payload limits, and secret-token types.
- Validated polling timeout, interval, worker count, and allowed-update values before starting the polling loop.
- Rejected invalid poll types, quiz-only options on regular polls, multiple-answer quiz polls, and non-integer correct-option indexes.
- Validated webhook installation URLs and rejected missing hosts, embedded credentials, and URL fragments.

### Improved

- Added regression tests for the newly covered edge cases.
- Updated the dedicated PyPI README with the current flat badges, expanded project overview, installation examples, and documentation links. The publish workflow now has an up-to-date description source.
- Migrated package license metadata to the SPDX string format and declared the license file.
- Updated runtime and package metadata to version 1.5.66.

# Changelog

## [1.5.65] — 2026-12-26

### Fixed

- Wired the `@bot.conversation()` decorator into message dispatch so registered generator conversations actually start and resume during polling and webhook updates.
- Added automatic `/cancel` handling for active conversations.
- Preserve an explicitly empty `allowed_updates=[]` instead of replacing it with the registered handler types.
- Bound file-like upload reads to the configured maximum plus one byte, preventing oversized streams from being read fully into memory before rejection.
- Reject malformed Telegram API JSON payload shapes with a clear `TelegramError`.
- Validate message and iterable chunk sizes to prevent non-terminating loops on zero or negative values.

### Improved

- Added regression tests for conversation dispatch and cancellation, update subscription semantics, bounded uploads, malformed API responses, and invalid chunk sizes.
- Bumped package version to `1.5.65`.

## [1.5.64] — 2026-12-24

### Fixed

- Wait for active polling worker handlers to finish before polling shutdown completes, keeping API and FSM resources available until handlers drain.
- Return clear HTTP 400 responses for malformed UTF-8 webhook payloads and incomplete request bodies.
- Prevent duplicate webhook server starts and make stop/restart lifecycle deterministic.
- Check file-download HTTP status and Telegram JSON error responses for both urllib3 and requests backends; always release response resources.
- Validate poll question, option count, option text, explanation, and quiz correct-option index instead of silently truncating user input.

### Improved

- Added regression tests for active-handler shutdown, webhook edge cases and lifecycle, both file-download backends, and poll validation.
- Synchronized the runtime `send_poll()` signature with `bot.pyi`.

### Changed

- Bumped package version to `1.5.64`.

## [1.5.63] — 2026-12-24

### Added

- Added a dedicated runtime `BotFullInfo` model for Bot API 10.5 `getMe` responses, including the new bot settings fields and forward-compatible unknown fields.
- Added regression coverage for `setMySettings`, `BotFullInfo`, expandable rich-message quotation blocks, and `WriteAccessAllowed.inviter`.

### Fixed

- Updated `get_me()` and `refresh_me()` to return and cache `BotFullInfo` instead of `User`, matching Telegram Bot API 10.5.
- Updated static model annotations for `BotFullInfo` and expandable quotation `blocks`.

### Changed

- Bumped package version to `1.5.63`.

## [1.5.62] — 2026-12-15

### Added

- Documented the `BaseStorage` extension interface and persistent FSM storage options.
- Clarified that `MemoryStorage` remains the default and does not survive process restarts.
- Added restart-persistence coverage for the built-in SQLite and JSON-file storages.

### Improved

- Added storage class documentation and synchronized SQLite connection closing with storage operations.


- Hardened `FileStorage` writes with unique same-directory temporary files, flush/fsync, atomic replacement, thread synchronization, and in-memory rollback on write errors.
- Made `FileStorage.clear()` a single atomic save and preserved its previous in-memory values if saving fails.
- Enabled SQLite WAL journaling and a 5-second busy timeout; all connection operations and closing are serialized by the storage lock.
- Storage and decoding errors are propagated instead of being silently converted to empty state or data.
- Added tests for concurrent updates, WAL configuration, atomic-write failure handling, and clearing both persistent backends.

## [1.5.61] — 2026-12-15

### Added

- Added `Bot.get_me(force=True)` to bypass the cached bot identity and fetch fresh information from Telegram.
- Added `Bot.refresh_me()` as a dedicated method to refresh and replace the cached bot identity.

### Improved

- Preserved the default `get_me()` cache: after the first successful fetch, subsequent calls return the cached `User` without another network request.
- Added regression tests for cache reuse, forced refresh, and `refresh_me()`.

# Changelog

## [1.5.6] — 2026-12-15

### Fixed

- Corrected the positional argument order of `Bot.edit_message_text()` to `(chat_id, message_id, text)`, matching the chat-first convention used by `send_message()`.
- Kept API parameters explicitly named when forwarding the edit request, preventing positional values from being assigned to the wrong Telegram fields.
- Added regression tests for positional and keyword-based message edits.

## 1.5.5

- Renamed the Zeed library and Python package to Gramify.
- Renamed the import package from `zeed` to `gramify`.
- Updated package metadata, handlers, examples, tests, and documentation.


## [1.5.5] — 2026-12-09

### Fixed

- Inject an `FSMContext` into `data["state"]` for handlers with a data argument, even when no `state=` filter is configured.
- Correct FSM key derivation for callback queries by using the associated message chat, so callback and message handlers share the same state.
- Provide FSM context to generic update handlers as well.
- Preserve explicitly supplied falsey storage instances instead of silently replacing them with `MemoryStorage`.

### Improved

- Made `update_data()` atomic in the built-in Memory, File, and SQLite storages; SQLite uses a transaction and retains the current state.
- Added regression tests for automatic FSM context injection, callback key consistency, custom storage, and storage data updates.
- Clarified default FSM initialization and custom persistent storage setup in README and ABOUT.

## [1.5.3] — 2026-12-05

### Changed

- Switched the project license from GPL-3.0 to the permissive MIT License.
- Documented polling thread concurrency, GIL limitations, and shared FSM-state considerations.
- Simplified installation with a stable latest-release source archive URL.
- Added release SHA-256 checksums and keyless Sigstore signature bundles.
- Refreshed README badges and folded extended examples into a details section.
- Moved the echo bot example into `examples/echo_bot.py` and corrected its code.

## [1.5.2] — 2026-12-05

### Added

- Distinct runtime model classes for documented Bot API object types, with lossless field preservation and dictionary serialization.
- Dedicated handler decorators for all Update categories documented in Bot API 10.5, including business, reaction, widget, subscription, and message-generation events.
- Typed event payload conversion for newer Update categories.
- Disabled inline buttons through DisabledButton and newer inline button fields.

### Fixed

- Corrected inline keyboard styles to Telegram's supported values: primary, success, and danger.
- Added the documented `style` field to both inline and reply keyboard buttons; only `primary`, `success`, and `danger` are accepted.
- Expanded dispatch to iterate actual Update payload fields rather than a hard-coded subset.
- Added stopped_message_generation to the explicit allowed-update list.
- Updated installation links and documentation to version 1.5.2.

### Compatibility note

- Telegram object payloads remain open records. Known object types have distinct runtime classes and retain unknown fields. The generated `bot.pyi` exposes 194 endpoint signatures with parameter names and annotations; uncommon union aliases and some complex payload types intentionally fall back to `Any`. Dynamic method calls remain available for the complete endpoint surface.

## [1.5.1] — 2026-12-05

### Changed

- Install instructions now point exclusively to versioned GitHub Release archives.
- Clarified that the PyPI listing is obsolete because the maintainer lost access to the account.
- Changed the PyPI status badge to **Unavailable**.
- Updated package metadata and runtime version to 1.5.1.


## [1.5.0] — 2026-12-05

### Added

- Dynamic Bot API method access for API 6.0–10.5 using snake_case or camelCase.
- Generic update handlers and access to newly introduced Update fields.
- Recursive serialization for Gramify objects exposing `to_dict()`.

### Changed

- Removed outdated Performance benchmarks from README.
- Updated Bot API documentation to 10.5 and corrected package version metadata.

### Compatibility note

- The generic bridge forwards methods and preserves raw fields; it does not claim every API object has a dedicated typed Python class.


## [1.4.0] — 2026-12-05

### Added

- Optional Requests transport fallback and `http_backend` selection.
- Optional C++ fast path with a pure-Python fallback.
- GitHub Actions test, source archive, and tagged release workflows.

### Changed

- Version bumped to 1.4.0.
- Documented that Requests uses urllib3 internally and cannot bypass network restrictions.

### Notes

- PyPI publishing remains disabled; tagged archives are attached to GitHub Releases.


All notable changes to this project are documented in this file.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.3.1] — 2026-09-30

### Fixed

- `send_message_draft` now rejects non-private chats and `draft_id=0`
  before sending the request. Previously Telegram would return a
  cryptic 400.
- `send_ephemeral_message` now rejects private chats before sending
  the request. Only groups and supergroups are valid.

### Added

- Docstrings with full limitations for both methods, based on the
  official Bot API reference (9.5 / 10.3).
- 7 unit tests for the new validation.

### Notes

- Behaviour unchanged for valid inputs.

## [1.3.0] — 2026-09-30

### Added — Bot API 9.0–10.3 support

- **Managed bots**: `get_managed_bot_token`, `replace_managed_bot_token`
- **Checklists**: `send_checklist`, `edit_message_checklist`,
  `Checklist`, `ChecklistTask` classes
- **Topics in private chats**: `has_topics_enabled` in `User`
- **Colored buttons and custom emoji**: `style` and
  `icon_custom_emoji_id` in `InlineKeyboardButton` and `KeyboardButton`
- **Message streaming**: `send_message_draft` for ChatGPT-style
  character-by-character output
- **Rich Messages**: `send_rich_message`, `RichMessageBlock` class
- **Ephemeral messages**: `send_ephemeral_message` — visible only to
  a specific user, disappears after reading
- **Guest mode**: `guest_message_handler` for handling guest messages
- New `guest_message` field in `Update`
- New `ephemeral` flag in `Message`

### Changed

- Version bumped to 1.3.0

### Notes

- All new features are opt-in. Existing code works unchanged.

## [1.2.2] — 2026-09-28

### Changed

- Renamed from `puragram` to `gramify` to avoid confusion with the unrelated
  `puregram` package. The API is unchanged.
- New PyPI: https://pypi.org/project/gramify/
- New GitHub: https://github.com/fakeskyline/gramify

## [1.2.1] — 2026-09-27

### Fixed

- **Timeout notification** — when a conversation expires, the user now
  receives `Dialog timed out. Send the command again to restart.`
  instead of silence.
- **`timeout=None`** now correctly disables the timeout. Previously it
  fell back to the default 300 seconds, so long-running dialogs
  (surveys, multi-hour forms) were cancelled unexpectedly.

### Added

- 7 more tests for `/cancel` and timeout edge cases:
  - cancel outside an active conversation
  - cancel with custom message
  - cancel from any step
  - cancel and restart the same user
  - timeout sends notification
  - timeout clears the slot
  - `timeout=None` disables expiry

### Notes

- Total test count: 105.

## [1.2.0] — 2026-09-27

### Added

- **Conversation handler** — multi-step dialogs via Python generators:

  ```python
  @bot.conversation(commands=["start"], timeout=300)
  def reg(conv):
      name = yield "What's your name?"
      age = yield f"Hi {name}! How old are you?"
      conv.reply(f"Nice to meet you, {name} ({age})!")
```

· /cancel command automatically stops an active conversation
· ConversationContext — access to bot, chat_id, user_id, data,
  reply(), cancel()
· ConversationCancelled exception — raise inside a conversation to
  stop it cleanly and notify the user
· Configurable timeout per conversation (default 300 seconds)

Notes

· Conversations are stored in memory only. Restarting the bot cancels
  all active conversations.

## [1.1.2] — 2026-09-27

### Changed

- `pyproject.toml` now uses the SPDX license format:
  `license = "MIT"` and `license-files = ["LICENSE"]`
- Removed the deprecated `License :: OSI Approved :: MIT License` classifier
- Documentation refresh: `README.md` and `ABOUT.md` updated to 1.1.2
  with inline mode, new methods, performance benchmarks, and security notes

### Notes

- No code changes. Behavior is identical to 1.1.1.
- This release only silences the setuptools deprecation warnings that
  appeared during builds.

## [1.1.1] — 2026-09-27

### Changed

- **Stability improvements** in `TelegramAPI`:
  - `PoolManager(block=True)` — reuse connections instead of opening new ones
  - `TCP_NODELAY` enabled — disables Nagle's algorithm for lower latency
  - `SO_KEEPALIVE` enabled — keeps connections alive
  - Separate `connect_timeout` (5s) and read timeout (30s)
  - `retries=0` by default — no hidden retry delays on HTTP status codes
  - `pool_size` default raised from 10 to 16

### Notes

- Benchmarking shows gramify is now more predictable on flaky networks.
  For applications that need retry on connection failures, pass
  `Bot(..., retries=2)` explicitly.

## [1.1.0] — 2026-09-27

### Added

- Inline mode: `@inline_query_handler()` and `bot.answer_inline_query()`
- `InlineQueryResultArticle`, `InlineQueryResultPhoto`, `InlineQueryResultGif`
- New Bot methods: `send_poll`, `send_location`, `send_contact`, `send_dice`, `send_sticker`
- `send_long_message` — auto-splits long messages using `split_message`
- `CallbackDataPrefix` filter for prefix-matching callback data
- `InlineQueryText` filter for inline query text

### Changed

- Filled `pyproject.toml` with real author and GitHub URLs
- Added badges to README
- Version bumped to 1.1.0

## [1.0.0] — 2026-09-26

### Added

- Initial public release as `gramify`
- `Bot` with polling and dispatch
- Handlers: message, edited_message, channel_post, edited_channel_post, callback_query
- Filters: Command, Text, Regexp, ContentTypes, ChatType, ChatId, UserId, CallbackData, Func
- FSM: State, StatesGroup, FSMContext, MemoryStorage, FileStorage, SQLiteStorage
- Middleware: LoggingMiddleware, ThrottlingMiddleware, TimingMiddleware
- Webhook server on stdlib `http.server`
- Security: path traversal, size limits, ReDoS protection, token redaction, dedup
- Keyboard classes and builders
- Multithreaded polling via `workers=N`
- File sending: photo, document, video, audio, voice
