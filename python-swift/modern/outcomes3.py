#!/usr/bin/env python3
"""Call the Swift function using a stable C ABI and one borrowed int32 buffer."""
import ctypes as C
from pathlib import Path

library = C.CDLL(str(Path(__file__).with_name("libpartitions.so")))
library.partitions.argtypes = (
    C.POINTER(C.c_int32), C.c_int32, C.c_int32
)
library.partitions.restype = C.c_int32

deck = [4] * 9 + [16]
grand_total = 0

for dealer in range(10):
    deck[dealer] -= 1
    subtotal = 0
    for first_card in range(10):
        deck[first_card] -= 1
        buffer = (C.c_int32 * 10)(*deck)
        before = list(buffer)
        result = library.partitions(buffer, len(buffer), first_card + 1)
        if result < 0:
            raise RuntimeError("Invalid input to Swift")
        assert list(buffer) == before, "Swift failed to restore the input"
        subtotal += result
        deck[first_card] += 1
    print(f"Dealer showing {dealer} partitions = {subtotal}")
    grand_total += subtotal
    deck[dealer] += 1

print(f"Total partitions = {grand_total}")
assert grand_total == 6_398_430
