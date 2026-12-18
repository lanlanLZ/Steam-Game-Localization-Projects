import ctypes, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
rawlen = int(sys.argv[1])

lib = ctypes.WinDLL(DLL)
msvcrt = ctypes.CDLL('msvcrt')
lib.OodleCore_Plugins_SetAllocators.restype = None
lib.OodleCore_Plugins_SetAllocators.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
lib.OodleCore_Plugins_SetAllocators(ctypes.cast(msvcrt.malloc, ctypes.c_void_p),
                                    ctypes.cast(msvcrt.free, ctypes.c_void_p))

memsz = lib.OodleLZDecoder_MemorySizeNeeded
memsz.restype = ctypes.c_ssize_t
memsz.argtypes = [ctypes.c_int, ctypes.c_ssize_t]
fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int]

data = open(PAK, 'rb').read()
off, csize = 0x924849, 9199
payload = ctypes.create_string_buffer(data[off:off + csize], csize)
ms = memsz(8, rawlen)
mem = ctypes.create_string_buffer(max(ms, 1))
out = ctypes.create_string_buffer(rawlen + 65536)
r = fn(ctypes.cast(payload, ctypes.c_void_p), csize, ctypes.cast(out, ctypes.c_void_p), rawlen,
       1, 0, 0, ctypes.cast(mem, ctypes.c_void_p), ms, 0)
print(json.dumps({'rawlen': rawlen, 'r': r, 'head': out.raw[:8].hex()}))
