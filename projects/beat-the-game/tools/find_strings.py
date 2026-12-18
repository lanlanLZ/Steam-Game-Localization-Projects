# -*- coding: utf-8 -*-
"""在 level4 全部 MonoBehaviour 里找指定英文串（长度前缀形式 + 裸串形式都报）。"""
import sys, os, struct, collections
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

ROOT = r"__PROJECT_ROOT__"
ORIG = os.path.join(ROOT, "00_勘察", "_orig")
GAME = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"

def script_table():
    env = UnityPy.load(os.path.join(GAME, "globalgamemanagers.assets"))
    t = {}
    for o in env.objects:
        if o.type.name == "MonoScript":
            d = o.read()
            t[o.path_id] = getattr(d, "m_ClassName", "") or getattr(d, "m_Name", "")
    return t

def main(needles):
    scripts = script_table()
    env = UnityPy.load(os.path.join(ORIG, "level4.orig"))
    sf = list(env.files.values())[0]
    hits = collections.defaultdict(list)
    for pid, o in sf.objects.items():
        if o.type.name != "MonoBehaviour":
            continue
        raw = o.get_raw_data()
        fid, spid = struct.unpack("<iq", raw[16:28])
        cls = scripts.get(spid, "?")
        for s in needles:
            b = s.encode()
            start = 0
            while True:
                i = raw.find(b, start)
                if i < 0:
                    break
                pre = struct.unpack_from("<i", raw, i - 4)[0] if i >= 4 else -1
                hits[s].append((pid, cls, i, pre == len(b)))
                start = i + 1
    for s in needles:
        print(f"=== {s!r}: {len(hits[s])}")
        for pid, cls, off, lp in hits[s][:12]:
            print(f"   pid={pid:6d} class={cls:22s} off={off:6d} length_prefixed={lp}")

if __name__ == "__main__":
    main(sys.argv[1:])
