import ctypes, sys, json

DLL = r"__STEAM_DIR__\steamapps\common\PVZ Battle for Neighborville\oo2core_6_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"

off = int(sys.argv[1], 0)
csize = int(sys.argv[2], 0)
usize = int(sys.argv[3], 0)
fuzz = int(sys.argv[4])
phase = int(sys.argv[5])

lib = ctypes.WinDLL(DLL)
fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int]

data = open(PAK, 'rb').read()
src = ctypes.create_string_buffer(bytes(data[off:off + csize]), csize)
dst = ctypes.create_string_buffer(usize)
r = fn(ctypes.cast(src, ctypes.c_void_p), csize, ctypes.cast(dst, ctypes.c_void_p), usize,
       fuzz, 0, 0, None, 0, phase)
print(json.dumps({'ret': r, 'head': dst.raw[:8].hex(), 'out': dst.raw[:r].hex() if r > 0 else ''}))
