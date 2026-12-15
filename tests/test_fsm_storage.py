import json

from gramify import BaseStorage, Bot, FileStorage, MemoryStorage, SQLiteStorage


def test_memory_storage_is_default():
    bot = Bot("123:token")
    assert isinstance(bot.fsm_storage, MemoryStorage)


def test_sqlite_storage_survives_reopen(tmp_path):
    path = tmp_path / "fsm.db"
    storage = SQLiteStorage(str(path))
    storage.set_state("chat:user", "Form:age")
    storage.set_data("chat:user", {"name": "Alex", "age": 14})
    storage.close()

    reopened = SQLiteStorage(str(path))
    try:
        assert reopened.get_state("chat:user") == "Form:age"
        assert reopened.get_data("chat:user") == {"name": "Alex", "age": 14}
    finally:
        reopened.close()


def test_file_storage_survives_reopen(tmp_path):
    path = tmp_path / "fsm.json"
    storage = FileStorage(str(path))
    storage.set_state("chat:user", "Form:age")
    storage.set_data("chat:user", {"name": "Alex", "age": 14})

    reopened = FileStorage(str(path))
    assert reopened.get_state("chat:user") == "Form:age"
    assert reopened.get_data("chat:user") == {"name": "Alex", "age": 14}


def test_storage_updates_preserve_other_field(tmp_path):
    path = tmp_path / "fsm.db"
    storage = SQLiteStorage(str(path))
    try:
        storage.set_data("key", {"step": 2})
        storage.set_state("key", "Form:age")
        assert storage.get_data("key") == {"step": 2}
        storage.set_data("key", {"step": 3})
        assert storage.get_state("key") == "Form:age"
    finally:
        storage.close()


def test_base_storage_is_extension_interface():
    class CustomStorage(BaseStorage):
        def get_state(self, key):
            return "custom"

    assert CustomStorage().get_state("x") == "custom"
