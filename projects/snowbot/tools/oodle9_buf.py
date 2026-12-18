import ctypes, os, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
mode = sys.argv[1]

lib = ctypes.WinDLL(DLL)
msvcrt = ctypes.CDLL('msvcrt')
lib.OodleCore_Plugins_SetAllocators.restype = None
lib.OodleCore_Plugins_SetAllocators.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
lib.OodleCore_Plugins_SetAllocators(ctypes.cast(msvcrt.malloc, ctypes.c_void_p),
                                    ctypes.cast(msvcrt.free, ctypes.c_void_p))

fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int]

comp = lib.OodleLZ_Compress
comp.restype = ctypes.c_ssize_t
comp.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_void_p, ctypes.c_ssize_t]

if mode == 'own':
    raw = (b"SnowBot localization test string, quick brown fox. " * 40)[:1000]
    cbuf = ctypes.create_string_buffer(len(raw) * 4 + 4096)
    src = ctypes.create_string_buffer(raw, len(raw))
    n = comp(8, ctypes.cast(src, ctypes.c_void_p), len(raw), ctypes.cast(cbuf, ctypes.c_void_p),
             4, None, 0, None, None, 0)
    csize, usize = n, len(raw)
    payload = cbuf
else:
    data = open(PAK, 'rb').read()
    off, csize, usize = 0x924849, 9199, 17196
    payload = ctypes.create_string_buffer(data[off:off + csize], csize)

big = usize + 1 << 20
out = ctypes.create_string_buffer(big)
for tag, extra in (('exact', 0), ('extra64k', 65536)):
    r = fn(ctypes.cast(payload, ctypes.c_void_p), csize,
           ctypes.cast(ctypes.byref(out, 0), ctypes.c_void_p), usize + extra, 1, 0, 0, None, 0, 0)
    print(json.dumps({'mode': mode, 'extra': extra, 'r': r, 'head': out.raw[:8].hex()}))
