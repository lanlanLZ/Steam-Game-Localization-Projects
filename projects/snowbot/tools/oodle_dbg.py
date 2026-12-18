import ctypes, sys

DLL = r"__STEAM_DIR__\steamapps\common\PVZ Battle for Neighborville\oo2core_6_win64.dll"
lib = ctypes.WinDLL(DLL)

lib.Oodle_LogHeader.restype = ctypes.c_char_p
try:
    hdr = lib.Oodle_LogHeader()
    print('version header:', hdr, flush=True)
except Exception as e:
    print('hdr err', e, flush=True)

ASSERT_T = ctypes.WINFUNCTYPE(None, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int64, ctypes.c_char_p, ctypes.c_char_p)
LOG_T = ctypes.WINFUNCTYPE(None, ctypes.c_char_p)

def on_assert(exp, file, line, func, msg):
    print('ASSERT:', exp, file, line, func, msg, flush=True)

def on_log(s):
    print('LOG:', s, flush=True)

a_cb = ASSERT_T(on_assert)
l_cb = LOG_T(on_log)
lib.OodlePlugins_SetAssertion.argtypes = [ASSERT_T]
lib.OodlePlugins_SetAssertion.restype = ctypes.c_int
lib.OodlePlugins_SetAssertion(a_cb)

need = lib.OodleLZ_GetCompressedBufferSizeNeeded
need.restype = ctypes.c_ssize_t; need.argtypes = [ctypes.c_ssize_t]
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

raw = (b"SnowBot localization test string, the quick brown fox jumps over the lazy dog. " * 200)[:15800]
cap = need(len(raw))
cbuf = ctypes.create_string_buffer(cap)
src = ctypes.create_string_buffer(raw, len(raw))
n = comp(8, ctypes.cast(src, ctypes.c_void_p), len(raw), ctypes.cast(cbuf, ctypes.c_void_p),
         4, None, 0, None, None, 0)
print('compressed', n, cbuf.raw[:8].hex(), flush=True)
out = ctypes.create_string_buffer(len(raw))
r = decomp(ctypes.cast(cbuf, ctypes.c_void_p), n, ctypes.cast(out, ctypes.c_void_p), len(raw), 1, 0, 0, None, 0, 0)
print('decompressed', r, 'match', out.raw[:max(r,0)] == raw[:max(r,0)], flush=True)
