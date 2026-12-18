import ctypes, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\PVZ Battle for Neighborville\oo2core_6_win64.dll"
lib = ctypes.WinDLL(DLL)
variant = sys.argv[1]

need = lib.OodleLZ_GetCompressedBufferSizeNeeded
need.restype = ctypes.c_ssize_t; need.argtypes = [ctypes.c_ssize_t]
comp = lib.OodleLZ_Compress
comp.restype = ctypes.c_ssize_t
comp.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_void_p, ctypes.c_ssize_t]
decomp = lib.OodleLZ_Decompress
decomp.restype = ctypes.c_ssize_t

raw = (b"SnowBot localization test string, the quick brown fox jumps over the lazy dog. " * 200)[:15800]
cap = need(len(raw))
cbuf = ctypes.create_string_buffer(cap)
src = ctypes.create_string_buffer(raw, len(raw))
n = comp(8, ctypes.cast(src, ctypes.c_void_p), len(raw), ctypes.cast(cbuf, ctypes.c_void_p),
         4, None, 0, None, None, 0)
out = ctypes.create_string_buffer(len(raw))
p_src = ctypes.cast(cbuf, ctypes.c_void_p)
p_out = ctypes.cast(out, ctypes.c_void_p)
mem = ctypes.create_string_buffer(1 << 20)

if variant == 'a':      # 10 args, fuzz 1
    r = decomp(p_src, n, p_out, len(raw), 1, 0, 0, None, 0, 0)
elif variant == 'b':    # 10 args, fuzz 0
    r = decomp(p_src, n, p_out, len(raw), 0, 0, 0, None, 0, 0)
elif variant == 'c':    # 10 args with decoder memory
    r = decomp(p_src, n, p_out, len(raw), 1, 0, 0, ctypes.cast(mem, ctypes.c_void_p), 1 << 20, 0)
elif variant == 'd':    # 9 args (no threadphase)
    r = decomp(p_src, n, p_out, len(raw), 1, 0, 0, None, 0)
elif variant == 'e':    # 9 args fuzz 0
    r = decomp(p_src, n, p_out, len(raw), 0, 0, 0, None, 0)
else:
    raise SystemExit('unknown')
print(json.dumps({'v': variant, 'n': n, 'r': r, 'ok': r == len(raw) and out.raw[:r] == raw}))
