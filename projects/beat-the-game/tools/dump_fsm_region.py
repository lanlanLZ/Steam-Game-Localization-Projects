# -*- coding: utf-8 -*-
"""把 25147 里一段 region 的 PlayMaker 字符串按顺序列出来，看 action 结构"""
import sys, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

P = r"__PROJECT_ROOT__\00_勘察\_orig\level4.orig"
PID = 25147
A, B = 39700, 43000
env = UnityPy.load(P)
sf = list(env.files.values())[0]
raw = sf.objects[PID].get_raw_data()
print("size", len(raw))
i = A
out = []
while i < B:
    ln = struct.unpack_from("<i", raw, i)[0]
    if 0 < ln <= 400 and i + 4 + ln <= len(raw):
        seg = raw[i + 4:i + 4 + ln]
        try:
            s = seg.decode("utf-8")
            ok = all(32 <= ord(c) < 0x7f or ord(c) > 0x7f or c in "\n\r\t" for c in s)
        except UnicodeDecodeError:
            ok = False
        if ok and len(s) > 0:
            out.append((i, ln, s))
            i += 4 + ln + ((-ln) % 4)
            continue
    i += 1
for off, ln, s in out:
    print(f"{off:6d} len={ln:3d} {s!r}")
