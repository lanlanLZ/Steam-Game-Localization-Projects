import ctypes, os, sys

DLL = r"__STEAM_DIR__\steamapps\common\PVZ Battle for Neighborville\oo2core_6_win64.dll"
lib = ctypes.WinDLL(DLL)

need = lib.OodleLZ_GetCompressedBufferSizeNeeded
need.restype = ctypes.c_ssize_t
need.argtypes = [ctypes.c_ssize_t]

comp = lib.OodleLZ_Compress
comp.restype = ctypes.c_ssize_t
comp.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_void_p, ctypes.c_ssize_t]

decomp = lib.OodleLZ_Decompress
decomp.restype = ctypes.c_ssize_t
decomp.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
                   ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                   ctypes.c_ssize_t, ctypes.c_int]

raw = (b"SnowBot localization test string, the quick brown fox jumps over the lazy dog. " * 200)[:17196]
print('raw len', len(raw), flush=True)
cap = need(len(raw))
print('compressed buffer needed', cap, flush=True)
cbuf = ctypes.create_string_buffer(cap)
src = ctypes.create_string_buffer(raw, len(raw))
n = comp(8, ctypes.cast(src, ctypes.c_void_p), len(raw), ctypes.cast(cbuf, ctypes.c_void_p),
         4, None, 0, None, None, 0)
print('compressed ->', n, 'first bytes', cbuf.raw[:8].hex(), flush=True)
if n > 0:
    out = ctypes.create_string_buffer(len(raw))
    r = decomp(ctypes.cast(cbuf, ctypes.c_void_p), n, ctypes.cast(out, ctypes.c_void_p), len(raw), 1, 0, 0, None, 0, 0)
    print('decompressed ->', r, 'match', out.raw[:r] == raw[:r], flush=True)
