import ctypes, os, sys

DLL = r"__STEAM_DIR__\steamapps\common\PVZ Battle for Neighborville\oo2core_6_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"

lib = ctypes.WinDLL(DLL)
fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t
fn.argtypes = [ctypes.c_char_p, ctypes.c_ssize_t, ctypes.c_char_p, ctypes.c_ssize_t,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_ssize_t, ctypes.c_int]

data = open(PAK, 'rb').read()

def dec(off, csize, usize, phase=0):
    src = data[off:off + csize]
    dst = ctypes.create_string_buffer(usize)
    r = fn(src, csize, dst, usize, 1, 0, 0, None, 0, phase)
    return r, dst.raw

for off, csize, usize in [(0x924849, 9199, 17196),
                          (0x927049, 0x6523F & 0xFFFF, 8192)]:
    try:
        r, out = dec(off, csize, usize)
        print('off', hex(off), 'ret', r, 'head', out[:8].hex(), flush=True)
        if r > 0:
            p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extracted', f'out_{off:X}.bin')
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(out[:r])
            print('  saved', p, flush=True)
    except Exception as e:
        print('err', e, flush=True)
