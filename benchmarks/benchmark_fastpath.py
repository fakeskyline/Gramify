"""Compare the optional native camel_case helper with the Python fallback.

Run from the repository root:
    python benchmarks/benchmark_fastpath.py
Results are environment-specific; this is a diagnostic, not a CI threshold.
"""
import timeit

from gramify._fastpath import _native_camel_case

SAMPLES = [
    "send_message",
    "get_chat_member",
    "answer_callback_query",
    "set_my_commands",
    "get_business_connection",
] * 2000


def python_fallback(name):
    head, *tail = name.split("_")
    return head + "".join(part.capitalize() for part in tail)


def measure(function):
    return timeit.timeit(
        lambda: [function(name) for name in SAMPLES],
        number=100,
    )


if __name__ == "__main__":
    python_seconds = measure(python_fallback)
    print(f"Python fallback: {python_seconds:.4f}s")
    if _native_camel_case is None:
        print("Native extension: not built; no native comparison available.")
    else:
        native_seconds = measure(_native_camel_case)
        print(f"Native extension: {native_seconds:.4f}s")
        print(f"Native/Python ratio: {native_seconds / python_seconds:.3f}x")
