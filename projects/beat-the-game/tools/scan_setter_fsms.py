# -*- coding: utf-8 -*-
"""扫描所有 PlayMakerFSM：凡是包含 UnityEngine.UI.Text + text 的（文本设置类 FSM），
导出其中所有长度前缀字符串，供人工确认哪些是玩家可见文本。"""
import sys, os, struct, json, collections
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

def strings_of(raw):
    i, out = 0, []
    while i < len(raw) - 4:
        ln = struct.unpack_from("<i", raw, i)[0]
        if 1 <= ln <= 2000 and i + 4 + ln <= len(raw):
            b = raw[i+4:i+4+ln]
            try:
                s = b.decode("utf-8")
                if all((32 <= ord(c) < 127) or c in "\n\r\t" or ord(c) > 0x7f for c in s):
                    out.append((i, s))
                    i += 4 + ln + ((-ln) % 4)
                    continue
            except UnicodeDecodeError:
                pass
        i += 1
    return out

def main():
    scripts = script_table()
    env = UnityPy.load(os.path.join(ORIG, "level4.orig"))
    sf = list(env.files.values())[0]
    setters, allstr = [], collections.Counter()
    for pid, o in sf.objects.items():
        if o.type.name != "MonoBehaviour":
            continue
        raw = o.get_raw_data()
        fid, spid = struct.unpack("<iq", raw[16:28])
        if scripts.get(spid) != "PlayMakerFSM":
            continue
        if b"UnityEngine.UI.Text" in raw:
            ss = strings_of(raw)
            setters.append(pid)
            for off, s in ss:
                allstr[s] += 1
    print("text-setter FSMs:", len(setters), setters)
    print("distinct strings:", len(allstr))
    json.dump({"setter_pids": setters, "strings": allstr.most_common()},
              open(os.path.join(ROOT, "00_勘察", "fsm_setter_strings.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    for s, c in allstr.most_common(200):
        if s and (len(s) > 1):
            print(f"{c:3d} {s!r}")

if __name__ == "__main__":
    main()
