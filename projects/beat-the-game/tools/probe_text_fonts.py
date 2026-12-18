# -*- coding: utf-8 -*-
"""定位 UGUI Text 组件的字体引用与文本区间。
经验布局（Unity 5.5 + UnityGUI，无 TypeTree）：
  ... m_OnCullStateChanged(UnityEvent, 变长) | m_Font PPtr(12) | m_FontSize i32 |
  m_FontStyle i32 | m_BestFit i32 | m_MinSize i32 | m_MaxSize i32 | m_Alignment i32 |
  m_AlignByGeometry i32 | m_RichText i32 | m_HOverflow i32 | m_VOverflow i32 |
  m_LineSpacing f32 | m_Text string   (m_Text 是最后一个字段)
因此 m_Text 长度前缀 L 满足 L+4+len == len(raw)（含 4 字节对齐时再校验），
m_Font 的 fid/pid 位于 L-60。
用法: python probe_text_fonts.py
"""
import os
import sys
import struct
import json
import collections

sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

DATA = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
OUT = r"__PROJECT_ROOT__\00_勘察\ui_text_layout.json"


def script_table():
    env = UnityPy.load(os.path.join(DATA, "globalgamemanagers.assets"))
    t = {}
    for o in env.objects:
        if o.type.name == "MonoScript":
            d = o.read()
            t[o.path_id] = getattr(d, "m_ClassName", "") or getattr(d, "m_Name", "")
    return t


def parse_text(raw):
    """返回 dict(font_fid, font_pid, size, style, rect, text_off, text) 或 None"""
    n = len(raw)
    # 从尾部找 m_Text：长度前缀 + 内容恰好到结尾
    for pad in (0, 1, 2, 3):
        end = n - pad
        for L in range(max(0, end - 2000), end - 3):
            ln = struct.unpack_from("<i", raw, L)[0]
            if ln <= 0 or L + 4 + ln != end:
                continue
            line_spacing = struct.unpack_from("<f", raw, L - 4)[0]
            font_size = struct.unpack_from("<i", raw, L - 44)[0]
            if not (0.5 <= line_spacing <= 2.0 and 4 <= font_size <= 200):
                continue
            try:
                txt = raw[L + 4:end].decode("utf-8")
            except UnicodeDecodeError:
                continue
            fid, pid = struct.unpack_from("<iq", raw, L - 56)
            return {"font_fid": fid, "font_pid": pid, "size": font_size,
                    "style": struct.unpack_from("<i", raw, L - 40)[0],
                    "text_off": L, "text": txt}
    return None


def main():
    scripts = script_table()
    fontcache = {}
    out = []
    for scene in ["level0", "level1", "level2", "level3", "level4"]:
        p = os.path.join(DATA, scene)
        if not os.path.exists(p):
            continue
        env = UnityPy.load(p)
        fname = list(env.files)[0]
        exts = [e.path for e in env.files[fname].externals]
        stats = collections.Counter()
        for o in env.objects:
            if o.type.name != "MonoBehaviour":
                continue
            raw = o.get_raw_data()
            fid, pid = struct.unpack("<iq", raw[16:28])
            cls = scripts.get(pid, "")
            if cls != "Text":
                continue
            info = parse_text(raw)
            if not info:
                stats["parse_fail"] += 1
                continue
            fidx = info["font_fid"] - 1 if info["font_fid"] > 0 else -1
            ext = exts[fidx] if 0 <= fidx < len(exts) else f"fid{info['font_fid']}"
            key = (ext, info["font_pid"])
            if key not in fontcache:
                name = None
                if info["font_fid"] != 0:
                    fp = os.path.join(DATA, ext)
                    if os.path.exists(fp):
                        try:
                            e2 = UnityPy.load(fp)
                            for o2 in e2.objects:
                                if o2.path_id == info["font_pid"] and o2.type.name == "Font":
                                    name = o2.read_typetree().get("m_Name")
                                    break
                        except Exception as ex:
                            name = f"err:{ex}"
                fontcache[key] = name
            stats[f"{os.path.basename(ext)}:{fontcache[key]}"] += 1
            out.append({"scene": scene, "pid": o.path_id, "font_file": os.path.basename(ext),
                        "font_pid": info["font_pid"], "font": fontcache[key],
                        "size": info["size"], "style": info["style"],
                        "text_off": info["text_off"], "raw_len": len(raw), "text": info["text"]})
        print(scene, len(out), "Texts;", dict(stats))
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("->", OUT)


if __name__ == "__main__":
    main()
