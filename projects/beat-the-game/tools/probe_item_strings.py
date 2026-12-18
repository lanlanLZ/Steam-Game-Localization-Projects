# -*- coding: utf-8 -*-
"""列出 level4.orig 里 'Soda' / 'Balloon' 作为 PlayMaker 变长字符串出现的位置"""
import struct
P = r"__PROJECT_ROOT__\00_勘察\_orig\level4.orig"
raw = open(P, "rb").read()

# 先收集所有 MonoBehaviour 对象区间：用 UnityPy 更稳
import sys
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
env = UnityPy.load(P)
sf = list(env.files.values())[0]
objs = []
for pid, o in sf.objects.items():
    if o.type.name == "MonoBehaviour":
        objs.append((pid, o.byte_start, o.byte_size))
objs.sort(key=lambda x: x[1])

def find_obj(pos):
    for pid, st, sz in objs:
        if st <= pos < st + sz:
            return pid, pos - st, sz
    return None, None, None

def scan(target):
    t = target.encode()
    print("== " + target)
    i = 0
    while True:
        i = raw.find(t, i)
        if i < 0:
            break
        pid, off, sz = find_obj(i)
        if off is not None:
            ln = struct.unpack_from("<i", raw, i - 4)[0]
            kind = "PMSTR" if ln == len(t) else "-"
            if kind == "PMSTR":
                print(f"  pid={pid} obj_off={off} size={sz} raw={i} {kind} len={ln}")
        else:
            print(f"  pid=? raw={i} (outside MB)")
        i += 1

for t in ("Soda", "SodaCan", "Balloon", "Cassette", "Crystal", "Drum Stick"):
    scan(t)
