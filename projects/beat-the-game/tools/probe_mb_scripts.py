# -*- coding: utf-8 -*-
"""按 m_Script PPtr 反查 MonoBehaviour 的脚本类名并统计。
Unity 5.5 场景里 MonoBehaviour 布局: PPtr(4+8) m_GameObject | u8 m_Enabled +3 pad | PPtr(4+8) m_Script | string m_Name
"""
import os, sys, struct, json, collections
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

DATA = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
EXTERNALS = None

def script_table():
    env = UnityPy.load(os.path.join(DATA, "globalgamemanagers.assets"))
    t = {}
    for o in env.objects:
        if o.type.name == "MonoScript":
            d = o.read()
            t[o.path_id] = getattr(d, "m_ClassName", "") or getattr(d, "m_Name", "")
    return t

def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "level4"
    scripts = script_table()
    env = UnityPy.load(os.path.join(DATA, target))
    counter = collections.Counter()
    unmatched = 0
    for o in env.objects:
        if o.type.name != "MonoBehaviour":
            continue
        raw = o.get_raw_data()
        fid, pid = struct.unpack("<iq", raw[16:28])
        cls = scripts.get(pid)
        if cls:
            counter[cls] += 1
        else:
            unmatched += 1
    print(json.dumps({"scene": target, "unmatched": unmatched,
                      "total": sum(counter.values()),
                      "scripts": counter.most_common(60)}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
