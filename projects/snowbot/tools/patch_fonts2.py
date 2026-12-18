# -*- coding: utf-8 -*-
import ctypes, struct, shutil, os, json, hashlib

PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
BAK = PAK + ".orig_bak"
ZH = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"
DLL = r"__LOCAL_PATH__"
FILES = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\files.json"

ENC = 9623279
LOCRES_OFF, LOCRES_SIZE, LOCRES_UNC = 0x924849, 9199, 17196
SRC_FONT = "Engine/Content/EngineFonts/Faces/DroidSansFallback.ufont"

shutil.copyfile(PAK, BAK)
d = bytearray(open(PAK, 'rb').read())
files = json.load(open(FILES, encoding="utf-8"))
cjk = struct.unpack_from("<IIII", d, ENC + files[SRC_FONT])
print("CJK ufont entry:", [hex(x) for x in cjk])

for f in ["SnowBot/Content/Game/Menu/Fonts/Inter-Regular.ufont",
          "SnowBot/Content/Game/Menu/Fonts/Inter-Light.ufont",
          "SnowBot/Content/Game/Menu/Fonts/Angst-Normal.ufont"]:
    eo = files[f]
    struct.pack_into("<IIII", d, ENC + eo, *cjk)
    print("patched", f)

raw = open(ZH, 'rb').read()
raw = raw + b'\x00' * (LOCRES_UNC - len(raw))
lib = ctypes.WinDLL(DLL)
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
blob = cbuf.raw[:n] + b'\x00' * (LOCRES_SIZE - n)
d[LOCRES_OFF:LOCRES_OFF + LOCRES_SIZE] = blob

# fix index hash in footer
f = len(d) - 204
idx_off, idx_size = struct.unpack_from('<qq', d, f + 8)
h = hashlib.sha1(bytes(d[idx_off:idx_off + idx_size])).digest()
struct.pack_into('<20s', d, f + 24, h)
open(PAK, 'wb').write(bytes(d))
print("patched, locres", n, "hash", h.hex())
