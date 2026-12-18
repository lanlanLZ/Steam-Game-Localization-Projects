import ctypes, struct

DLL = r"__LOCAL_PATH__"
ZH = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"
UNC = 17196

raw = open(ZH, 'rb').read()
raw = raw + b'\x00' * (UNC - len(raw))

lib = ctypes.WinDLL(DLL)
comp = lib.OodleLZ_Compress
comp.restype = ctypes.c_ssize_t
comp.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_void_p, ctypes.c_ssize_t]

cap = len(raw) * 2 + 65536
src = ctypes.create_string_buffer(raw, len(raw))
best = None
for compressor in (8, 9, 11, 13):
    for level in (4, 5, 6, 7, 8, 9):
        cbuf = ctypes.create_string_buffer(cap)
        n = comp(compressor, ctypes.cast(src, ctypes.c_void_p), len(raw),
                 ctypes.cast(cbuf, ctypes.c_void_p), level, None, 0, None, None, 0)
        if n > 0:
            print(compressor, level, n, cbuf.raw[:4].hex())
            if best is None or n < best[2]:
                best = (compressor, level, n)
print('best', best)
