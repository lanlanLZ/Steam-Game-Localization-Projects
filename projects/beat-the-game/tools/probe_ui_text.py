# -*- coding: utf-8 -*-
"""从 UGUI Text / TextMeshPro 组件里抽 m_text（无 TypeTree，按 Unity 字符串
序列化规则扫描: int32 字节长度 + UTF-8 + 4 字节对齐）。
另可导出该组件 GameObject 的名字，方便人工对照。
用法: python probe_ui_text.py level4 [--all]
"""
import os
import re
import sys
import struct
import json
import collections

sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

DATA = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
TEXT_CLASSES = {"Text", "TextMeshProUGUI", "TextMeshPro", "InputField", "TMP_InputField"}
PRINTABLE = re.compile(r"^[\x20-\x7E\u00A0-\uFFFF\r\n\t]*$")


def valid_utf8(b):
    try:
        s = b.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if not s or not PRINTABLE.match(s):
        return None
    low = sum(c.islower() or c.isupper() for c in s)
    if low < 2:                      # 全是符号/1 个字母 => 噪声
        return None
    return s


def strings_in(raw):
    """返回 [(offset, string)]，只取 4 字节长度前缀 + 对齐的合法串"""
    out = []
    n = len(raw)
    i = 0
    while i < n - 4:
        ln = struct.unpack_from("<i", raw, i)[0]
        if 1 <= ln <= 4000 and i + 4 + ln <= n:
            s = valid_utf8(raw[i + 4:i + 4 + ln])
            if s is not None:
                end = i + 4 + ln
                out.append((i, s, end))
                i = end + ((4 - end % 4) % 4)
                continue
        i += 1
    return out


def script_table():
    env = UnityPy.load(os.path.join(DATA, "globalgamemanagers.assets"))
    t = {}
    for o in env.objects:
        if o.type.name == "MonoScript":
            d = o.read()
            t[o.path_id] = getattr(d, "m_ClassName", "") or getattr(d, "m_Name", "")
    return t


def go_names(env):
    names = {}
    for o in env.objects:
        if o.type.name == "GameObject":
            raw = o.get_raw_data()
            # GameObject: vector m_Component, then m_Layer, m_Name(string), ...
            for off, s, end in strings_in(raw):
                names[o.path_id] = s
                break
    return names


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "level4"
    scripts = script_table()
    env = UnityPy.load(os.path.join(DATA, target))
    gon = go_names(env)
    rows = []
    stats = collections.Counter()
    for o in env.objects:
        if o.type.name != "MonoBehaviour":
            continue
        raw = o.get_raw_data()
        go_fid, go_pid = struct.unpack("<iq", raw[0:12])
        sc_fid, sc_pid = struct.unpack("<iq", raw[16:28])
        cls = scripts.get(sc_pid, "?")
        stats[cls] += 1
        if cls not in TEXT_CLASSES:
            continue
        ss = strings_in(raw)
        # 第一个串是 m_Name（组件名，通常为空或与 GO 同名），后面的才是 m_text
        cand = [s for off, s, end in ss if len(s) > 1]
        if not cand:
            continue
        rows.append({"pid": o.path_id, "class": cls,
                     "go": gon.get(go_pid, ""), "strings": cand, "n": len(raw)})
    outdir = r"__PROJECT_ROOT__\00_勘察"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, f"ui_text_{target}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print("class stats:", dict(stats.most_common(12)))
    print("text components:", len(rows), "->", path)
    for r in rows[:25]:
        print(r["class"], r["pid"], "|", r["go"], "|", r["strings"])


if __name__ == "__main__":
    main()
