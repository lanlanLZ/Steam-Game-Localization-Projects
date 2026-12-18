import ctypes, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"

lib = ctypes.WinDLL(DLL)
msvcrt = ctypes.CDLL('msvcrt')
msvcrt.malloc.restype = ctypes.c_void_p
msvcrt.malloc.argtypes = [ctypes.c_size_t]
msvcrt.free.argtypes = [ctypes.c_void_p]
msvcrt._aligned_malloc.restype = ctypes.c_void_p
msvcrt._aligned_malloc.argtypes = [ctypes.c_size_t, ctypes.c_size_t]
msvcrt._aligned_free.argtypes = [ctypes.c_void_p]

malloc_t = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_size_t)
aligned_t = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t)
free_t = ctypes.CFUNCTYPE(None, ctypes.c_void_p)

@malloc_t
def cb_malloc(size):
    return msvcrt.malloc(size)

@aligned_t
def cb_aligned(size, align):
    return msvcrt._aligned_malloc(size, align)

@free_t
def cb_free(p):
    msvcrt.free(p)

setup = lib.OodleCore_Plugins_SetAllocators
setup.restype = None
setup.argtypes = [malloc_t, aligned_t, free_t]
setup(cb_malloc, cb_aligned, cb_free)

fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int]

data = open(PAK, 'rb').read()
off, csize, usize = 0x924849, 9199, 17196
payload = ctypes.create_string_buffer(data[off:off + csize], csize)
out = ctypes.create_string_buffer(usize + 65536)
r = fn(ctypes.cast(payload, ctypes.c_void_p), csize, ctypes.cast(out, ctypes.c_void_p), usize, 1, 0, 0, None, 0, 0)
res = out.raw[:max(r, 0)]
print(json.dumps({'r': r, 'head': res[:8].hex(), 'locres': res[:4] == bytes([0x0E, 0x33, 0x74, 0x2E])}))
if r > 0 and res[:4] == bytes([0x0E, 0x33, 0x74, 0x2E]):
    p = r'__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\extracted\en_Game.locres'
    open(p, 'wb').write(res)
    print('saved', p, r)
