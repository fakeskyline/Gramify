"""Measure approximate in-process memory for synthetic FSM chat records.

Run from the repository root:
    python benchmarks/benchmark_fsm_memory.py --chats 100000
This measures MemoryStorage, not Telegram networking or retained message history.
"""
import argparse
import tracemalloc

from gramify import MemoryStorage


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chats", type=int, default=100_000)
    args = parser.parse_args()
    if args.chats < 1:
        parser.error("--chats must be positive")

    storage = MemoryStorage()
    tracemalloc.start()
    for chat_id in range(args.chats):
        key = (chat_id, chat_id)
        storage.set_state(key, "Profile:waiting")
        storage.update_data(key, step="profile", counter=chat_id)

    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"FSM records: {args.chats:,}")
    print(f"Current traced memory: {current / 1024 / 1024:.2f} MiB")
    print(f"Peak traced memory: {peak / 1024 / 1024:.2f} MiB")
    print(f"Approximate current bytes/record: {current / args.chats:.1f}")


if __name__ == "__main__":
    main()
