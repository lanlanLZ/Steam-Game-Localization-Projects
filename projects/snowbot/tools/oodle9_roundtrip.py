import ctypes, sys, json, os

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
variant = sys.argv[1] if len(sys.argv) > 1 else '10'
lib = ctypes.WinDLL(DLL)

need = lib.OodleLZ_GetCompressedBufferSizeNeeded
need.restype = ctypes.c_ssize_t; need.argtypes = [ctypes.c_ssize_t]
comp = lib.OodleLZ_Compress
comp.restype = ctypes.c_ssize_t
comp.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_void_p, ctypes.c_ssize_t]

raw = (b"SnowBot localization test string, quick brown fox. " * 40)[:1000]
cap = need(len(raw))
cbuf = ctypes.create_string_buffer(cap)
src = ctypes.create_string_buffer(raw, len(raw))
n = comp(8, ctypes.cast(src, ctypes.c_void_p), len(raw), ctypes.cast(cbuf, ctypes.c_void_p),
         4, None, 0, None, None, 0)
print('compressed', n, cbuf.raw[:6].hex(), flush=True)
if n <= 0:
    sys.exit(0)

out = ctypes.create_string_buffer(len(raw))
fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
if variant == '10':
    fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
                   ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                   ctypes.c_ssize_t, ctypes.c_int]
    r = fn(ctypes.cast(cbuf, ctypes.c_void_p), n, ctypes.cast(out, ctypes.c_void_p), len(raw), 1, 0, 0, None, 0, 0)
else:
    fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
                   ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                   ctypes.c_ssize_t, ctypes.c_int, ctypes.c_int, ctypes.c_int]
    r = fn(ctypes.cast(cbuf, ctypes.c_void_p), n, ctypes.cast(out, ctypes.c_void_p), len(raw), 1, 0, 0, None, 0, 0, 0, 0)
print(json.dumps({'v': variant, 'r': r, 'ok': out.raw[:max(r,0)] == raw[:max(r,0)]}))
