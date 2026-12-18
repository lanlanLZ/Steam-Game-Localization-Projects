import ctypes, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"

lib = ctypes.WinDLL(DLL)
msvcrt = ctypes.CDLL('msvcrt')
msvcrt.malloc.restype = ctypes.c_void_p; msvcrt.malloc.argtypes = [ctypes.c_size_t]
msvcrt.free.argtypes = [ctypes.c_void_p]
msvcrt._aligned_malloc.restype = ctypes.c_void_p; msvcrt._aligned_malloc.argtypes = [ctypes.c_size_t, ctypes.c_size_t]
msvcrt._aligned_free.argtypes = [ctypes.c_void_p]
malloc_t = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_size_t)
aligned_t = ctypes.CFUNCTYPE(ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t)
free_t = ctypes.CFUNCTYPE(None, ctypes.c_void_p)
@malloc_t
def cb_malloc(size): return msvcrt.malloc(size)
@aligned_t
def cb_aligned(size, align): return msvcrt._aligned_malloc(size, align)
@free_t
def cb_free(p): msvcrt.free(p)

setup = lib.OodleCore_Plugins_SetAllocators
setup.restype = None; setup.argtypes = [malloc_t, aligned_t, free_t]
setup(cb_malloc, cb_aligned, cb_free)

chk = lib.Oodle_CheckVersion
chk.restype = ctypes.c_char_p
chk.argtypes = [ctypes.c_int, ctypes.c_int]
for a, b in ((9, 9), (9, 0), (0, 0), (1, 1)):
    try:
        r = chk(a, b)
        print('CheckVersion', a, b, '->', r, flush=True)
    except Exception as e:
        print('err', e, flush=True)

lib.Oodle_LogHeader.restype = ctypes.c_char_p
print('logheader:', lib.Oodle_LogHeader(), flush=True)

memsz = lib.OodleLZDecoder_MemorySizeNeeded
memsz.restype = ctypes.c_ssize_t; memsz.argtypes = [ctypes.c_int, ctypes.c_ssize_t]
fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int]

data = open(PAK, 'rb').read()
payload = ctypes.create_string_buffer(data[0x924849:0x924849 + 9199], 9199)
usize = 17196
ms = memsz(8, usize)
mem = ctypes.create_string_buffer(ms)
out = ctypes.create_string_buffer(usize + 65536)
r = fn(ctypes.cast(payload, ctypes.c_void_p), 9199, ctypes.cast(out, ctypes.c_void_p), usize,
       1, 0, 0, ctypes.cast(mem, ctypes.c_void_p), ms, 0)
print('decompress r =', r, 'head', out.raw[:8].hex(), flush=True)
