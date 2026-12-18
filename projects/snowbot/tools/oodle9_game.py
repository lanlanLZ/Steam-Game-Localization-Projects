import ctypes, os, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
off, csize, usize = int(sys.argv[1], 0), int(sys.argv[2], 0), int(sys.argv[3], 0)
out_path = sys.argv[4]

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

data = open(PAK, 'rb').read()
src = ctypes.create_string_buffer(data[off:off + csize], csize)
out = ctypes.create_string_buffer(usize)
r = fn(ctypes.cast(src, ctypes.c_void_p), csize, ctypes.cast(out, ctypes.c_void_p), usize, 1, 0, 0, None, 0, 0)
res = out.raw[:max(r, 0)]
print(json.dumps({'ret': r, 'head': res[:8].hex(), 'locres': res[:4] == bytes([0x0E, 0x33, 0x74, 0x2E])}))
if r > 0:
    open(out_path, 'wb').write(res)
    print('saved', out_path, len(res))
