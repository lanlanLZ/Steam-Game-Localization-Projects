import ctypes, sys, os, json

DLL = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Binaries\Win64\oo2core_9_win64.dll"
PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
variant = sys.argv[1] if len(sys.argv) > 1 else '10'

lib = ctypes.WinDLL(DLL)
try:
    lib.Oodle_LogHeader.restype = ctypes.c_char_p
    print('header:', lib.Oodle_LogHeader(), flush=True)
except Exception as e:
    print('hdr fail', e, flush=True)

fn = lib.OodleLZ_Decompress
fn.restype = ctypes.c_ssize_t

data = open(PAK, 'rb').read()
off, csize, usize = 0x924849, 9199, 17196
src = ctypes.create_string_buffer(data[off:off + csize], csize)
dst = ctypes.create_string_buffer(usize)
p_src = ctypes.cast(src, ctypes.c_void_p)
p_dst = ctypes.cast(dst, ctypes.c_void_p)

if variant == '10':
    fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
                   ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                   ctypes.c_ssize_t, ctypes.c_int]
    r = fn(p_src, csize, p_dst, usize, 1, 0, 0, None, 0, 0)
else:
    fn.argtypes = [ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_ssize_t,
                   ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                   ctypes.c_ssize_t, ctypes.c_int, ctypes.c_int, ctypes.c_int]
    r = fn(p_src, csize, p_dst, usize, 1, 0, 0, None, 0, 0, 0, 0)

out = dst.raw[:max(r, 0)]
print(json.dumps({'variant': variant, 'ret': r, 'head': out[:8].hex(),
                  'is_locres': out[:4] == bytes([0x0E, 0x33, 0x74, 0x2E])}))
if r > 0 and out[:4] == bytes([0x0E, 0x33, 0x74, 0x2E]):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extracted', 'en_Game.locres')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'wb').write(out)
    print('saved', p)
