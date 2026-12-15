from concurrent.futures import ThreadPoolExecutor
import json

import pytest

import pytest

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


@pytest.mark.parametrize("storage_class,suffix", [
    (FileStorage, ".json"),
    (SQLiteStorage, ".db"),
])
def test_update_data_is_thread_safe(tmp_path, storage_class, suffix):
    path = tmp_path / ("concurrent" + suffix)
    storage = storage_class(str(path))
    try:
        def write(index):
            storage.update_data("shared", **{"item_" + str(index): index})

        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(write, range(40)))

        data = storage.get_data("shared")
        assert len(data) == 40
        assert all(data["item_" + str(i)] == i for i in range(40))
    finally:
        storage.close()


def test_file_storage_clear_removes_state_and_data(tmp_path):
    storage = FileStorage(str(tmp_path / "fsm.json"))
    storage.set_state("key", "Form:age")
    storage.set_data("key", {"step": 2})
    storage.clear("key")

    assert storage.get_state("key") is None
    assert storage.get_data("key") == {}
    reopened = FileStorage(storage.path)
    assert reopened.get_state("key") is None
    assert reopened.get_data("key") == {}


def test_file_storage_uses_unique_temporary_files(tmp_path):
    storage = FileStorage(str(tmp_path / "fsm.json"))
    storage.set_data("key", {"ok": True})
    assert not list(tmp_path.glob("fsm.json.*.tmp"))


def test_file_storage_rolls_back_memory_if_atomic_write_fails(tmp_path, monkeypatch):
    storage = FileStorage(str(tmp_path / "fsm.json"))
    storage.set_data("key", {"saved": True})

    def fail_replace(source, destination):
        raise OSError("simulated disk error")

    monkeypatch.setattr("gramify.fsm.storage.os.replace", fail_replace)
    with pytest.raises(OSError, match="simulated disk error"):
        storage.set_data("key", {"saved": False})

    assert storage.get_data("key") == {"saved": True}


def test_sqlite_storage_enables_wal_and_busy_timeout(tmp_path):
    storage = SQLiteStorage(str(tmp_path / "fsm.db"))
    try:
        assert storage._conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert storage._conn.execute("PRAGMA busy_timeout").fetchone()[0] == 5000
    finally:
        storage.close()


def test_storage_errors_are_not_silently_swallowed(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{broken", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        FileStorage(str(path))


def test_file_storage_clear_rolls_back_if_write_fails(tmp_path, monkeypatch):
    storage = FileStorage(str(tmp_path / "fsm.json"))
    storage.set_state("key", "Form:age")
    storage.set_data("key", {"step": 2})

    def fail_replace(source, destination):
        raise OSError("simulated disk error")

    monkeypatch.setattr("gramify.fsm.storage.os.replace", fail_replace)
    with pytest.raises(OSError, match="simulated disk error"):
        storage.clear("key")

    assert storage.get_state("key") == "Form:age"
    assert storage.get_data("key") == {"step": 2}


def test_sqlite_clear_removes_state_and_data(tmp_path):
    storage = SQLiteStorage(str(tmp_path / "fsm.db"))
    try:
        storage.set_state("key", "Form:age")
        storage.set_data("key", {"step": 2})
        storage.clear("key")
        assert storage.get_state("key") is None
        assert storage.get_data("key") == {}
    finally:
        storage.close()
