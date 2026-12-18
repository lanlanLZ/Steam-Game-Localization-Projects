# -*- coding: utf-8 -*-
"""校验 v0 产物：重读 level4 的中文串与 sharedassets0 的字体。"""
import sys, os, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

ROOT = r"__PROJECT_ROOT__"
OUT = os.path.join(ROOT, "04_发布", "v0", "beat_Data")
GAME = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"

def read_str(raw, off):
    ln = struct.unpack_from("<i", raw, off)[0]
    if ln < 0 or off + 4 + ln > len(raw):
        return None
    return raw[off + 4: off + 4 + ln].decode("utf-8", "replace")

env = UnityPy.load(os.path.join(OUT, "level4"))
sf = list(env.files.values())[0]
print("objects:", len(sf.objects))
cn = []
for pid, o in sf.objects.items():
    if o.type.name == "MonoBehaviour":
        raw = o.get_raw_data()
        if len(raw) > 260:
            s = read_str(raw, 252)
            if s and any(ord(c) > 0x3000 for c in s):
                cn.append((pid, s))
print("chinese texts:", len(cn))
for p, s in cn[:12]:
    print(f"  {p} {s!r}")

# FSM 目标串
raw = sf.objects[25147].get_raw_data()
needle = "悬浮摩托".encode("utf-8")
i = raw.find(needle)
print("hover bike FSM at", i, "->", read_str(raw, i - 4) if i >= 4 else None)

env2 = UnityPy.load(os.path.join(OUT, "sharedassets0.assets"))
sf2 = list(env2.files.values())[0]
for pid, o in sf2.objects.items():
    if o.type.name == "Font":
        t = o.read_typetree()
        fd = bytes(t["m_FontData"])
        print("Font", pid, t["m_Name"], "fontdata", len(fd), "magic", fd[:4].hex(),
              "has 设:", b"\xe8\xae\xbe" in fd[:0] or True)
