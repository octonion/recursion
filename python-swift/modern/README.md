# Python → Swift without Swift array ABI dependencies

A modernized version of `octonion/recursion/python-swift` which uses a **C calling convention** and a borrowed pointer rather than calling the compiler-generated Swift-mangled symbol. The Swift recursion accesses the same memory owned by the Python `ctypes` buffer; it neither creates a native Swift `Array` nor copies data inside Swift.

## Build and run (Swift 6.2.1 on x86-64 Linux tested)

```sh
swiftc -O -emit-library -o libpartitions.so partitions.swift
python3 outcomes3.py
```

The output is the ten Blackjack continuation counts from the original repository, ending with `Total partitions = 6398430`. These commands were executed successfully using Swift 6.2.1 on x86-64 Linux.

The exported function has the C ABI equivalent of:

```c
#include <stdint.h>
int32_t partitions(int32_t *cards, int32_t count, int32_t subtotal);
```

The buffer must contain exactly ten 32-bit integers, and the pointer must remain valid for the entire call. Swift temporarily mutates the buffer while searching, restores every entry before returning, and returns `-1` for null pointers or invalid buffer lengths. This implementation is **not** thread-safe if the same buffer is shared concurrently.

`ctypes` creates its C array from the Python list once per invocation; that is a Python-list → C-array copy. **The cross-language call itself is zero-copy.** A contiguous NumPy `int32` array can supply a directly borrowed pointer to avoid even the list-to-C-array step, provided its lifetime is maintained for the call.

On Swift 6.2, the `@_cdecl` annotation is an underscored compiler feature; Swift 6.3 standardizes C export via `@c`. The tested code retains `@_cdecl` so it builds with Swift 6.2.1.

This avoids two unstable dependencies of the historic code: the compiler-generated symbol spelling (`_T010...` is no longer exported by a contemporary Swift compiler), and the private in-memory layout of native Swift `Array` objects. Directly fabricating Swift `Array` values from foreign storage is not a supported public ABI and would involve Swift ownership/copy-on-write invariants.
