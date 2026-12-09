# Optional native code

Gramify remains pure Python and works without a native compiler. The optional C++
CPython extension speeds up snake_case-to-camelCase method conversion; if it
cannot be built, gramify uses its Python implementation.

Add native code only for measured CPU-bound hot paths. Telegram network
latency dominates request time, so rewriting I/O wrappers in C, C++, or Rust
does not itself speed up API calls. Rust can later use PyO3/maturin. Java
requires a JVM bridge and is not loaded by this package.
