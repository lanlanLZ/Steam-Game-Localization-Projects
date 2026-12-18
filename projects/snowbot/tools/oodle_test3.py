import ctypes, os, sys

DLL = r"__STEAM_DIR__\steamapps\common\PVZ Battle for Neighborville\oo2core_6_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"

lib = ctypes.WinDLL(DLL)
fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
# 12 params (superset, x64 ignores extras)
fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int, ctypes.c_int, ctypes.c_int]

data = open(PAK, 'rb').read()
off, csize, usize = 0x924849, 9199, 17196
src = ctypes.create_string_buffer(data[off:off + csize], csize)
dst = ctypes.create_string_buffer(usize)
r = fn(ctypes.cast(src, ctypes.c_void_p), csize, ctypes.cast(dst, ctypes.c_void_p), usize, 1, 0, 0, None, 0, 0, 0, 0)
print('ret', r, flush=True)
if r > 0:
    out = dst.raw[:r]
    print('head', out[:16].hex(), flush=True)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extracted', 'en_Game.locres')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(out)
    print('saved', p, flush=True)
