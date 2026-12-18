# -*- coding: utf-8 -*-
import ctypes, struct, shutil, os, json

PAK = r"__STEAM_DIR__\steamapps\common\SnowBot\SnowBot\Content\Paks\SnowBot-Windows.pak"
BAK = PAK + ".orig_bak"
ZH = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\out\zh-Hans\Game.locres"
DLL = r"__LOCAL_PATH__"
FILES = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn\files.json"

ENC = 9623279
LOCRES_OFF, LOCRES_SIZE, LOCRES_UNC = 0x924849, 9199, 17196

d = bytearray(open(BAK if os.path.exists(BAK) else PAK, 'rb').read())
files = json.load(open(FILES, encoding="utf-8"))

def rec(name):
    eo = files[name]
    return struct.unpack_from("<IIII", d, ENC + eo), eo

cjk, cjk_eo = rec("Engine/Content/Slate/Fonts/DroidSansFallback.ttf")
print("CJK entry:", [hex(x) for x in cjk])

for f in ["SnowBot/Content/Game/Menu/Fonts/Inter-Regular.ufont",
          "SnowBot/Content/Game/Menu/Fonts/Inter-Light.ufont",
          "SnowBot/Content/Game/Menu/Fonts/Angst-Normal.ufont"]:
    old, eo = rec(f)
    struct.pack_into("<IIII", d, ENC + eo, *cjk)
    print("patched", f, [hex(x) for x in old], "->", [hex(x) for x in cjk])

# --- patch locres block ---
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
print("locres compressed", n)
if n <= 0 or n > LOCRES_SIZE:
    raise SystemExit("locres too big")
blob = cbuf.raw[:n] + b'\x00' * (LOCRES_SIZE - n)
d[LOCRES_OFF:LOCRES_OFF + LOCRES_SIZE] = blob

if not os.path.exists(BAK):
    shutil.copyfile(PAK, BAK)
open(PAK, 'wb').write(bytes(d))
print("pak written", len(d))
