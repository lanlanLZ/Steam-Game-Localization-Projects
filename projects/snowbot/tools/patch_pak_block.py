# -*- coding: utf-8 -*-
import ctypes, struct, shutil, os

PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
BAK = PAK + ".orig_bak"
ZH = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"
DLL = r"__LOCAL_PATH__"

BLOCK_OFF, BLOCK_SIZE, UNC_SIZE = 0x924849, 9199, 17196

raw = open(ZH, 'rb').read()
assert len(raw) <= UNC_SIZE, (len(raw), UNC_SIZE)
raw = raw + b'\x00' * (UNC_SIZE - len(raw))

lib = ctypes.WinDLL(DLL)
msvcrt = ctypes.CDLL('msvcrt')
msvcrt.malloc.restype = ctypes.c_void_p
msvcrt.free.argtypes = [ctypes.c_void_p]
comp = lib.OodleLZ_Compress
comp.restype = ctypes.c_ssize_t
comp.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_int, ctypes.c_void_p, ctypes.c_ssize_t, ctypes.c_void_p,
                 ctypes.c_void_p, ctypes.c_ssize_t]

cap = len(raw) * 2 + 65536
cbuf = ctypes.create_string_buffer(cap)
src = ctypes.create_string_buffer(raw, len(raw))
n = comp(8, ctypes.cast(src, ctypes.c_void_p), len(raw), ctypes.cast(cbuf, ctypes.c_void_p),
         8, None, 0, None, None, 0)
print('compressed size', n, 'limit', BLOCK_SIZE)
if n <= 0 or n > BLOCK_SIZE:
    raise SystemExit('compression does not fit')

blob = cbuf.raw[:n] + b'\x00' * (BLOCK_SIZE - n)
print('head', blob[:8].hex())

if not os.path.exists(BAK):
    shutil.copyfile(PAK, BAK)
    print('backup created', BAK)

with open(PAK, 'r+b') as f:
    f.seek(BLOCK_OFF)
    f.write(blob)
print('patched block at', hex(BLOCK_OFF))
