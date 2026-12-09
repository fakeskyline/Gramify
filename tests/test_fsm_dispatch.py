from types import SimpleNamespace

import pytest

from gramify import Bot, FSMContext, FileStorage, MemoryStorage, SQLiteStorage, State, StatesGroup


class Form(StatesGroup):
    name = State()


def _message(chat_id=42, user_id=7):
    return SimpleNamespace(
        chat=SimpleNamespace(id=chat_id),
        from_user=SimpleNamespace(id=user_id),
        text="/start",
    )


def _update(event, kind="message"):
    return SimpleNamespace(event_types=(kind,), **{kind: event})


def test_bot_enables_memory_storage_by_default():
    bot = Bot("123:TEST")

    assert isinstance(bot.fsm_storage, MemoryStorage)


def test_handler_gets_fsm_context_without_state_filter():
    bot = Bot("123:TEST")
    captured = []

    @bot.message_handler()
    def handler(message, data):
        state = data["state"]
        captured.append(state)
        state.set_state(Form.name)
        state.update_data(name="Ada")

    bot._dispatch(_update(_message()))

    assert len(captured) == 1
    assert isinstance(captured[0], FSMContext)
    assert captured[0].get_state() == "Form:name"
    assert captured[0].get_data() == {"name": "Ada"}


def test_state_filter_works_with_automatically_injected_context():
    bot = Bot("123:TEST")
    ctx = FSMContext(bot.fsm_storage, "42:7")
    ctx.set_state(Form.name)
    received = []

    @bot.message_handler(state=Form.name)
    def handler(message, data):
        received.append(data["state"].get_state())

    bot._dispatch(_update(_message()))

    assert received == ["Form:name"]


def test_callback_query_uses_same_fsm_key_as_its_message():
    message = _message(chat_id=42, user_id=7)
    callback = SimpleNamespace(
        message=message,
        from_user=message.from_user,
    )

    assert Bot._fsm_key(message) == "42:7"
    assert Bot._fsm_key(callback) == "42:7"


def test_generic_update_handler_gets_fsm_context():
    bot = Bot("123:TEST")
    received = []

    @bot.update_handler()
    def handler(update, data):
        received.append(data["state"])

    bot._dispatch(_update(_message(), "message"))

    assert len(received) == 1
    assert isinstance(received[0], FSMContext)
    assert received[0].key == "42:7"


def test_explicit_falsey_storage_is_not_replaced():
    class FalseyStorage(MemoryStorage):
        def __bool__(self):
            return False

    storage = FalseyStorage()
    bot = Bot("123:TEST", storage=storage)

    assert bot.fsm_storage is storage


@pytest.mark.parametrize(
    "storage_factory",
    [
        lambda tmp_path: MemoryStorage(),
        lambda tmp_path: FileStorage(str(tmp_path / "fsm.json")),
        lambda tmp_path: SQLiteStorage(str(tmp_path / "fsm.db")),
    ],
)
def test_update_data_merges_atomically_and_preserves_state(
    storage_factory, tmp_path
):
    storage = storage_factory(tmp_path)
    ctx = FSMContext(storage, "42:7")
    ctx.set_state(Form.name)

    ctx.update_data(first="A")
    ctx.update_data(second="B")

    assert ctx.get_data() == {"first": "A", "second": "B"}
    assert ctx.get_state() == "Form:name"
    storage.close()
