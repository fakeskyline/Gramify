# Optional diagnostics

These scripts are intentionally not part of the normal test suite. Run them on
the Python version and hardware used for deployment, and record the environment
with the results.

- benchmark_fastpath.py compares the optional C++ camel_case function with the
  Python fallback. A native result is only printed when the extension is built.
- benchmark_fsm_memory.py estimates the traced memory used by MemoryStorage
  for synthetic chat/user records. It does not measure network buffers,
  operating-system memory, or a bot's own message history.

Do not treat one machine's result as a universal performance claim. Compare
multiple runs and realistic workloads before deciding whether native code or a
different FSM backend is worthwhile.

## CI sample run (2026-12-26)

One diagnostic run on a GitHub-hosted Ubuntu 22.04 runner with Python 3.12
reported:

| Measurement | Result |
|---|---:|
| Python camel_case fallback (same sample workload) | 1.0897 s |
| Optional C++ native path | 0.7176 s |
| Native / Python elapsed-time ratio | 0.658x |
| MemoryStorage, 100,000 synthetic FSM records | 37.81 MiB |
| Approximate traced memory per record | 396.5 bytes |

In this single run the native path took about 34% less time for the benchmark
workload. This is a microbenchmark of method-name conversion, not a Telegram
request benchmark. Memory figures cover the synthetic FSM data only. Runner
hardware, Python build, allocator, and workload affect the results; rerun the
scripts on the deployment environment before drawing conclusions.
