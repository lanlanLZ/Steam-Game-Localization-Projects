import ctypes, os, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
mode = sys.argv[1]

lib = ctypes.WinDLL(DLL)
msvcrt = ctypes.CDLL('msvcrt')
msvcrt._aligned_malloc.restype = ctypes.c_void_p
msvcrt._aligned_malloc.argtypes = [ctypes.c_size_t, ctypes.c_size_t]
msvcrt._aligned_free.argtypes = [ctypes.c_void_p]
malloc_t = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_size_t)
aligned_t = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t)
free_t = ctypes.CFUNCTYPE(None, ctypes.c_void_p)

@malloc_t
def m(size):
    return msvcrt.malloc(size)

@aligned_t
def am(size, align):
    return msvcrt._aligned_malloc(size, align)

@free_t
def f(p):
    msvcrt.free(p)

lib.OodleCore_Plugins_SetAllocators.restype = None
lib.OodleCore_Plugins_SetAllocators.argtypes = [malloc_t, aligned_t, free_t]
lib.OodleCore_Plugins_SetAllocators(m, am, f)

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
    out_path = None
else:
    data = open(PAK, 'rb').read()
    off, csize, usize = int(sys.argv[2], 0), int(sys.argv[3], 0), int(sys.argv[4], 0)
    payload = ctypes.create_string_buffer(data[off:off + csize], csize)
    out_path = sys.argv[5] if len(sys.argv) > 5 else None

out = ctypes.create_string_buffer(usize + 65536)
r = fn(ctypes.cast(payload, ctypes.c_void_p), csize, ctypes.cast(out, ctypes.c_void_p), usize, 1, 0, 0, None, 0, 0)
print(json.dumps({'mode': mode, 'r': r, 'head': out.raw[:8].hex()}))
if r > 0 and out_path:
    open(out_path, 'wb').write(out.raw[:r])
    print('saved', out_path, r)
