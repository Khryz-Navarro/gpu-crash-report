"""Short NVIDIA GPU integrity check through the driver's own CUDA library (needs Python and numpy only).

usage:   python gpu_check.py <seconds for VRAM> <seconds for cores> [pause between write and read]
example: python gpu_check.py 540 0.1 0.15      (run 8 in the report)

Checks PCIe transfers, video memory and shader cores against known-correct answers. Two extra blocks
in system RAM act as a control: they read at PCIe speed, video memory reads about ten times faster.
A mismatch or a CUDA error proves a fault. A clean run does not clear the card for games.
Stops by itself at 86 C.
"""
import ctypes as C
import subprocess
import sys
import threading
import time

import numpy as np

T_VRAM, T_CORE = float(sys.argv[1]), float(sys.argv[2])
HOLD = float(sys.argv[3]) if len(sys.argv) > 3 else 0.02   # seconds between write and read
TEMP_LIMIT = 86
cu = C.WinDLL("nvcuda.dll")
vp, u32, u64, sz = C.c_void_p, C.c_uint32, C.c_uint64, C.c_size_t
cu.cuCtxCreate_v2.argtypes = [C.POINTER(vp), C.c_uint, C.c_int]
cu.cuMemAlloc_v2.argtypes = [C.POINTER(u64), sz]
cu.cuMemcpyHtoD_v2.argtypes = [u64, vp, sz]
cu.cuMemcpyDtoH_v2.argtypes = [vp, u64, sz]
cu.cuMemsetD32_v2.argtypes = [u64, C.c_uint, sz]
cu.cuModuleLoadDataEx.argtypes = [C.POINTER(vp), C.c_char_p, C.c_uint, vp, vp]
cu.cuModuleGetFunction.argtypes = [C.POINTER(vp), vp, C.c_char_p]
cu.cuLaunchKernel.argtypes = [vp] + [C.c_uint] * 7 + [vp, C.POINTER(vp), vp]

HASH = """
    ld.param.u32 %r11, [p_xor];
    mov.u32 %r1, %ctaid.x;
    mov.u32 %r2, %ntid.x;
    mov.u32 %r3, %tid.x;
    mad.lo.u32 %r4, %r1, %r2, %r3;
    mul.wide.u32 %rd1, %r4, 4;
    add.u64 %rd2, %rd0, %rd1;
    mul.lo.u32 %r5, %r4, -1640531535;
    add.u32 %r5, %r5, %r0;
    shr.u32 %r6, %r5, 15;
    xor.b32 %r5, %r5, %r6;
    mul.lo.u32 %r5, %r5, -2048144777;
    shr.u32 %r6, %r5, 13;
    xor.b32 %r5, %r5, %r6;
    xor.b32 %r5, %r5, %r11;
"""
PTX = """
.version 7.0
.target sm_75
.address_size 64
.visible .entry fill(.param .u64 p_ptr, .param .u32 p_seed, .param .u32 p_xor) {
    .reg .u32 %r<12>; .reg .u64 %rd<8>;
    ld.param.u64 %rd0, [p_ptr];
    ld.param.u32 %r0, [p_seed];
""" + HASH + """
    st.global.u32 [%rd2], %r5;
    ret;
}
.visible .entry check(.param .u64 p_ptr, .param .u32 p_seed, .param .u64 p_err, .param .u32 p_xor) {
    .reg .pred %p<3>; .reg .u32 %r<12>; .reg .u64 %rd<8>;
    ld.param.u64 %rd0, [p_ptr];
    ld.param.u32 %r0, [p_seed];
    ld.param.u64 %rd3, [p_err];
""" + HASH + """
    ld.global.u32 %r7, [%rd2];
    setp.eq.u32 %p0, %r7, %r5;
    @%p0 bra DONE;
    atom.global.add.u32 %r8, [%rd3], 1;
    setp.ge.u32 %p1, %r8, 32;
    @%p1 bra DONE;
    mul.lo.u32 %r9, %r8, 16;
    add.u32 %r9, %r9, 16;
    cvt.u64.u32 %rd4, %r9;
    add.u64 %rd5, %rd3, %rd4;
    st.global.u32 [%rd5], %r4;
    st.global.u32 [%rd5+4], %r5;
    st.global.u32 [%rd5+8], %r7;
DONE:
    ret;
}
.visible .entry burn(.param .u64 p_out, .param .u32 p_seed, .param .u32 p_iters) {
    .reg .pred %p<2>; .reg .u32 %r<12>; .reg .f32 %f<6>; .reg .u64 %rd<4>;
    ld.param.u64 %rd0, [p_out];
    ld.param.u32 %r0, [p_seed];
    ld.param.u32 %r10, [p_iters];
    mov.u32 %r1, %ctaid.x;
    mov.u32 %r2, %ntid.x;
    mov.u32 %r3, %tid.x;
    mad.lo.u32 %r4, %r1, %r2, %r3;
    and.b32 %r5, %r4, 65535;
    mul.lo.u32 %r6, %r5, -1640531535;
    add.u32 %r6, %r6, %r0;
    or.b32 %r6, %r6, 1;
    mov.u32 %r7, %r5;
    add.u32 %r9, %r5, 1;
    cvt.rn.f32.u32 %f0, %r9;
    mul.rn.f32 %f0, %f0, 0f377FFF00;
    mov.u32 %r8, 0;
LOOP:
    shl.b32 %r9, %r6, 13;
    xor.b32 %r6, %r6, %r9;
    shr.u32 %r9, %r6, 17;
    xor.b32 %r6, %r6, %r9;
    shl.b32 %r9, %r6, 5;
    xor.b32 %r6, %r6, %r9;
    mad.lo.u32 %r7, %r7, 1664525, %r6;
    neg.f32 %f2, %f0;
    fma.rn.f32 %f1, %f2, %f0, %f0;
    mul.rn.f32 %f0, %f1, 0f4079999A;
    add.u32 %r8, %r8, 1;
    setp.lt.u32 %p0, %r8, %r10;
    @%p0 bra LOOP;
    mul.wide.u32 %rd1, %r4, 8;
    add.u64 %rd2, %rd0, %rd1;
    st.global.u32 [%rd2], %r7;
    st.global.f32 [%rd2+4], %f0;
    ret;
}
"""


def errname(r):
    s = C.c_char_p()
    cu.cuGetErrorName(r, C.byref(s))
    return (s.value or b"?").decode()


def ck(r, what):
    if r:
        raise RuntimeError(f"{what} failed: {errname(r)} ({r})")


stats, hot = [], threading.Event()
smi = subprocess.Popen(
    ["nvidia-smi", "--query-gpu=temperature.gpu,power.draw,clocks.gr,clocks.mem", "--format=csv,noheader,nounits", "-lms", "700"],
    stdout=subprocess.PIPE, text=True)


def watch():
    for line in smi.stdout:
        try:
            v = [float(x) for x in line.split(",")]
        except ValueError:
            continue
        stats.append(v)
        if v[0] >= TEMP_LIMIT:
            hot.set()


threading.Thread(target=watch, daemon=True).start()


def launch(fn, threads, *args):
    ptrs = (vp * len(args))(*[C.cast(C.pointer(a), vp) for a in args])
    ck(cu.cuLaunchKernel(fn, threads // 256, 1, 1, 256, 1, 1, 0, None, ptrs, None), "launch")
    ck(cu.cuCtxSynchronize(), "run")


def main():
    dev, ctx, mod = C.c_int(), vp(), vp()
    ck(cu.cuInit(0), "cuInit")
    ck(cu.cuDeviceGet(C.byref(dev), 0), "cuDeviceGet")
    ck(cu.cuCtxCreate_v2(C.byref(ctx), 4, dev), "cuCtxCreate")
    log = C.create_string_buffer(8192)
    opts, vals = (C.c_int * 2)(5, 6), (vp * 2)(C.cast(log, vp).value, 8192)
    r = cu.cuModuleLoadDataEx(C.byref(mod), PTX.encode(), 2, opts, vals)
    if r:
        raise RuntimeError(f"PTX load: {errname(r)} {log.value.decode(errors='replace')}")
    fn = {}
    for n in ("fill", "check", "burn"):
        fn[n] = vp()
        ck(cu.cuModuleGetFunction(C.byref(fn[n]), mod, n.encode()), n)

    def alloc(n):
        p = u64()
        return p if cu.cuMemAlloc_v2(C.byref(p), n) == 0 else None

    errp = alloc(4096)
    err = np.zeros(1024, np.uint32)

    def check(ptr, count, seed, x=0):
        ck(cu.cuMemsetD32_v2(errp, 0, 1024), "memset")
        launch(fn["check"], count, ptr, u32(seed), errp, u32(x))
        ck(cu.cuMemcpyDtoH_v2(err.ctypes.data, errp, 4096), "read counter")
        return int(err[0])

    # 1. transfers over PCIe
    size = 128 << 20
    tp, bad = alloc(size), 0
    src, dst = np.frombuffer(np.random.bytes(size), np.uint32), np.empty(size // 4, np.uint32)
    for _ in range(12):
        ck(cu.cuMemcpyHtoD_v2(tp, src.ctypes.data, size), "upload")
        ck(cu.cuMemcpyDtoH_v2(dst.ctypes.data, tp, size), "download")
        bad += int((src != dst).sum())
    print(f"1. PCIe transfer: {12 * size * 2 / 2**30:.0f} GB moved, {bad} wrong words", flush=True)

    # self-check: the VRAM checker must notice one changed word
    n = size // 4
    launch(fn["fill"], n, tp, u32(7), u32(0))
    assert check(tp, n, 7) == 0, "checker reports errors on a fresh fill (fault, or broken test)"
    ck(cu.cuMemsetD32_v2(u64(tp.value + 4000), 1, 1), "poke")
    assert check(tp, n, 7) == 1, "checker missed a planted error"

    # 2. video memory
    free, total = sz(), sz()
    cu.cuMemGetInfo_v2(C.byref(free), C.byref(total))
    chunk, ptrs = 256 << 20, []
    while (len(ptrs) + 1) * chunk < free.value * 0.85:
        p = alloc(chunk)
        if p is None:
            break
        ptrs.append(p)
    nv = len(ptrs)
    cu.cuMemHostAlloc.argtypes = [C.POINTER(vp), sz, C.c_uint]
    cu.cuMemHostGetDevicePointer_v2.argtypes = [C.POINTER(u64), vp, C.c_uint]
    for _ in range(2):
        h, d = vp(), u64()
        ck(cu.cuMemHostAlloc(C.byref(h), chunk, 2), "host alloc")
        ck(cu.cuMemHostGetDevicePointer_v2(C.byref(d), h, 0), "host map")
        ptrs.append(d)
    wrong_ram = 0
    cnt, t0, passes, wrong, logged = chunk // 4, time.time(), 0, 0, 0
    word, tm = np.zeros(1, np.uint32), np.zeros(len(ptrs))
    while time.time() - t0 < T_VRAM and not hot.is_set():
        if passes % 2 == 0:
            seed = int(np.random.randint(1, 2**31))
        x = 0xFFFFFFFF if passes % 2 else 0          # every second pass writes the inverse
        for i, p in enumerate(ptrs):
            launch(fn["fill"], cnt, p, u32((seed + i * 7919) & 0xFFFFFFFF), u32(x))
        time.sleep(HOLD)
        for pos, i in enumerate(np.random.permutation(len(ptrs)).tolist()):
            p = ptrs[i]
            s = (seed + i * 7919) & 0xFFFFFFFF
            tc = time.perf_counter()
            e = check(p, cnt, s, x)
            dt = time.perf_counter() - tc
            tm[i] += dt
            if not e:
                continue
            wrong += e if i < nv else 0
            wrong_ram += e if i >= nv else 0
            rows = err[4:4 + 4 * min(e, 32)].reshape(-1, 4)[:, :3].tolist()
            tc = time.perf_counter()
            again = check(p, cnt, s, x)
            dt2 = time.perf_counter() - tc
            for a, want, got in rows:
                if logged >= 12:
                    break
                logged += 1
                ck(cu.cuMemcpyDtoH_v2(word.ctypes.data, u64(p.value + a * 4), 4), "read word")
                base, weak = u64(p.value + (a // 262144) * 1048576), 0
                for t in range(300):                  # rewrite that 1 MB spot to see if it is weak
                    launch(fn["fill"], 262144, base, u32(t * 31 + 1), u32(0))
                    weak += check(base, 262144, t * 31 + 1)
                d = want ^ got
                print(f"   {time.time() - t0:5.1f}s {stats[-1][0] if stats else 0:.0f}C {'VRAM' if i < nv else 'SYSTEM RAM'} block {i}, read at {0.25 / dt:.0f} GB/s, re-read at {0.25 / dt2:.0f} GB/s (checked no. {pos + 1}) word {a}: wanted {want:08x} got {got:08x} "
                      f"flipped {d:08x} ({'1->0' if want & d == d else '0->1' if got & d == d else 'mixed'}), copy engine reads "
                      f"{int(word[0]):08x}, errors on re-read {again}, errors in 300 rewrites of that spot {weak}", flush=True)
        passes += 1
    print(f"2. Video memory: {nv * chunk / 2**30:.2f} of {total.value / 2**30:.2f} GB, {passes} passes in "
          f"{time.time() - t0:.0f}s, {wrong} wrong words; control in system RAM: {wrong_ram} wrong words", flush=True)
    print("   read speed per block, GB/s:", " ".join(f"{i}:{passes * 0.25 / t:.0f}" for i, t in enumerate(tm)), flush=True)

    # 3. shader cores: integer result is known from the CPU, float result must match across all copies
    threads, iters, seed = 1 << 20, 32768, 12345
    idx = np.arange(65536, dtype=np.uint32)
    x, y = (idx * np.uint32(2654435761) + np.uint32(seed)) | np.uint32(1), idx.copy()
    for _ in range(iters):
        x ^= x << np.uint32(13)
        x ^= x >> np.uint32(17)
        x ^= x << np.uint32(5)
        y = y * np.uint32(1664525) + x
    out, op = np.empty(threads * 2, np.uint32), alloc(threads * 8)
    t0, runs, bad_i, bad_f, golden = time.time(), 0, 0, 0, None
    while time.time() - t0 < T_CORE and not hot.is_set():
        launch(fn["burn"], threads, op, u32(seed), u32(iters))
        ck(cu.cuMemcpyDtoH_v2(out.ctypes.data, op, out.nbytes), "read result")
        res = out.reshape(-1, 65536, 2)
        if golden is None:
            golden = np.sort(res[:, :, 1], axis=0)[8]
        bad_i += int((res[:, :, 0] != y).sum())
        bad_f += int((res[:, :, 1] != golden).sum())
        runs += 1
    print(f"3. Shader cores: {runs} runs in {time.time() - t0:.0f}s, {bad_i} wrong integer results, {bad_f} wrong float results")


try:
    main()
except (RuntimeError, AssertionError) as e:
    print("STOPPED:", e)
finally:
    smi.kill()
    if stats:
        a = np.array(stats)
        print(f"peak temp {a[:, 0].max():.0f}C, peak power {a[:, 1].max():.0f}W, peak core {a[:, 2].max():.0f} MHz, "
              f"peak memory {a[:, 3].max():.0f} MHz{', STOPPED BY TEMPERATURE LIMIT' if hot.is_set() else ''}")
