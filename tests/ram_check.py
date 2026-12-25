"""User-mode RAM check: write patterns to locked memory, read them back, report any changed bits.

usage: python ram_check.py <GB to test> <seconds>
A mismatch proves a hardware fault. A clean run proves little: it only covers free memory.
"""
import ctypes as C
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

GB, BUDGET = float(sys.argv[1]), float(sys.argv[2])
BLOCK, STEP = 64 << 20, 1 << 20          # bytes per block, bytes per cache-sized step
GOLD = np.uint64(0x9E3779B97F4A7C15)
MASK = (1 << 64) - 1

k = C.WinDLL("kernel32", use_last_error=True)
k.VirtualAlloc.restype = C.c_void_p
k.VirtualAlloc.argtypes = [C.c_void_p, C.c_size_t, C.c_uint32, C.c_uint32]
k.VirtualLock.argtypes = [C.c_void_p, C.c_size_t]
k.GetCurrentProcess.restype = C.c_void_p
k.SetProcessWorkingSetSize.argtypes = [C.c_void_p, C.c_size_t, C.c_size_t]
k.SetPriorityClass.argtypes = [C.c_void_p, C.c_uint32]

me = k.GetCurrentProcess()
k.SetPriorityClass(me, 0x4000)           # below normal, so the PC stays usable
want = int(GB * 2**30)
k.SetProcessWorkingSetSize(me, want + (256 << 20), want + (512 << 20))

blocks, locked = [], 0
for _ in range(want // BLOCK):
    p = k.VirtualAlloc(None, BLOCK, 0x3000, 4)
    if not p:
        break
    locked += bool(k.VirtualLock(p, BLOCK))
    blocks.append(np.ctypeslib.as_array((C.c_uint64 * (BLOCK // 8)).from_address(p)))
print(f"testing {len(blocks) * BLOCK / 2**30:.1f} GB, {locked}/{len(blocks)} blocks locked in RAM", flush=True)

N = STEP // 8
ramp = np.arange(N, dtype=np.uint64) * GOLD
local, errors, lock = threading.local(), [], threading.Lock()


def expected(kind, blk, off, out):
    """Fill `out` with the pattern for this position. kind: int constant, or ('hash', seed, invert)."""
    if isinstance(kind, tuple):
        _, seed, inv = kind
        base = ((blk * (BLOCK // 8) + off) * int(GOLD) + seed) & MASK
        np.add(ramp, np.uint64(base), out=out)
        if inv:
            np.invert(out, out=out)
    else:
        out.fill(np.uint64(kind))
    return out


def buf():
    if not hasattr(local, "b"):
        local.b, local.m = np.empty(N, np.uint64), np.empty(N, bool)
    return local.b, local.m


def write(i, kind):
    b, _ = buf()
    for off in range(0, BLOCK // 8, N):
        blocks[i][off:off + N] = expected(kind, i, off, b)


def verify(i, kind):
    b, m = buf()
    for off in range(0, BLOCK // 8, N):
        view = blocks[i][off:off + N]
        np.not_equal(view, expected(kind, i, off, b), out=m)
        if m.any():
            for j in np.flatnonzero(m)[:8]:
                got = int(view[j])
                with lock:
                    errors.append((i, off + int(j), int(b[j]), got, int(b[j]) ^ got, str(kind)))


# self-check: the verifier must notice a single flipped bit
write(0, 0)
blocks[0][12345] ^= np.uint64(1 << 17)
verify(0, 0)
assert len(errors) == 1 and errors[0][4] == 1 << 17, "verifier is broken"
errors.clear()

start, passes = time.time(), 0
with ThreadPoolExecutor(8) as pool:
    while time.time() - start < BUDGET:
        seed = int.from_bytes(np.random.bytes(8), "little")
        for kind in (0, MASK, 0xAAAAAAAAAAAAAAAA, 0x5555555555555555, ("hash", seed, False), ("hash", seed, True)):
            for fn in (write, verify):
                list(pool.map(lambda i: fn(i, kind), range(len(blocks))))
            passes += 1
            if time.time() - start >= BUDGET:
                break

print(f"{passes} pattern passes in {time.time() - start:.0f}s, "
      f"{passes * len(blocks) * BLOCK * 2 / 2**30:.0f} GB moved, {len(errors)} mismatches")
for e in errors[:20]:
    print("block %d word %d expected %016x got %016x xor %016x pattern %s" % e)
