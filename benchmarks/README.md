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
