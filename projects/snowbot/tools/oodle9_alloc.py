import ctypes, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
lib = ctypes.WinDLL(DLL)
msvcrt = ctypes.CDLL('msvcrt')

lib.OodleCore_Plugins_SetAllocators.restype = None
lib.OodleCore_Plugins_SetAllocators.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
lib.OodleCore_Plugins_SetAllocators(ctypes.cast(msvcrt.malloc, ctypes.c_void_p),
                                    ctypes.cast(msvcrt.free, ctypes.c_void_p))
print('allocators set', flush=True)

comp = lib.OodleLZ_Compress
comp.restype = ctypes.c_ssize_t
comp.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_void_p, ctypes.c_ssize_t]
raw = (b"SnowBot localization test string, quick brown fox. " * 40)[:1000]
cbuf = ctypes.create_string_buffer(len(raw) * 4 + 4096)
src = ctypes.create_string_buffer(raw, len(raw))
n = comp(8, ctypes.cast(src, ctypes.c_void_p), len(raw), ctypes.cast(cbuf, ctypes.c_void_p),
         4, None, 0, None, None, 0)
print('compressed', n, flush=True)

memsz = lib.OodleLZDecoder_MemorySizeNeeded
memsz.restype = ctypes.c_ssize_t
memsz.argtypes = [ctypes.c_int, ctypes.c_ssize_t]
ms = memsz(8, len(raw))
print('decoder mem needed', ms, flush=True)
mem = ctypes.create_string_buffer(max(ms, 1))

fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int]
out = ctypes.create_string_buffer(len(raw))
r = fn(ctypes.cast(cbuf, ctypes.c_void_p), n, ctypes.cast(out, ctypes.c_void_p), len(raw),
       1, 0, 0, ctypes.cast(mem, ctypes.c_void_p), ms, 0)
print(json.dumps({'r': r, 'ok': out.raw[:max(r, 0)] == raw[:max(r, 0)]}))
