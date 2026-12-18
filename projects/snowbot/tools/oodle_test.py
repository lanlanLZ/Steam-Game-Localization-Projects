import ctypes, sys, os

DLL = r"__STEAM_DIR__\steamapps\common\PVZ Battle for Neighborville\oo2core_6_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"

lib = ctypes.WinDLL(DLL)
fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int]

data = open(PAK, 'rb').read()

def try_block(off, csize, usize):
    src = ctypes.create_string_buffer(data[off:off + csize], csize)
    dst = ctypes.create_string_buffer(usize)
    r = fn(src, csize, dst, usize, 1, 0, 0, None, 0, 3)
    return r, dst.raw

for (off, csize, usize) in [(0x924849, 9199, 17196)]:
    r, out = try_block(off, csize, usize)
    print('offset', hex(off), 'ret', r, 'head', out[:16].hex())
    if r > 0:
        open(os.path.join(os.path.dirname(__file__), '..', 'extracted', 'en_Game.locres'), 'wb').write(out[:r])
        print('saved', r, 'bytes; magic ok:', out[:4].hex() == '0e33742e')
