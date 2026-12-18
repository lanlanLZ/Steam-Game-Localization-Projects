# -*- coding: utf-8 -*-
"""枚举所有 PlayMakerFSM 里 'FSM' 标记之后的那条字符串（=uGuiTextSetText 的显示文本）"""
import sys, struct, json
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

P = r"__PROJECT_ROOT__\00_勘察\_orig\level4.orig"
env = UnityPy.load(P)
sf = list(env.files.values())[0]

# 载脚本名
senv = UnityPy.load(r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data\globalgamemanagers.assets")
scripts = {}
for o in senv.objects:
    if o.type.name == "MonoScript":
        scripts[o.path_id] = getattr(o.read(), "m_ClassName", "")

def read_pmstr(raw, i):
    """从 i 尝试读一条 PlayMaker 变长字符串，返回 (s, end) 或 None"""
    if i + 4 > len(raw):
        return None
    ln = struct.unpack_from("<i", raw, i)[0]
    if ln <= 0 or ln > 2000 or i + 4 + ln > len(raw):
        return None
    seg = raw[i + 4:i + 4 + ln]
    try:
        s = seg.decode("utf-8")
    except UnicodeDecodeError:
        return None
    for c in s:
        o = ord(c)
        if not (32 <= o < 0x7f or o > 0x7f or c in "\n\r\t"):
            return None
    return s, i + 4 + ln + ((-ln) % 4)

rows = []
for pid, obj in sf.objects.items():
    if obj.type.name != "MonoBehaviour":
        continue
    raw = obj.get_raw_data()
    fid, spid = struct.unpack("<iq", raw[16:28])
    if scripts.get(spid) != "PlayMakerFSM":
        continue
    # 扫所有 'FSM' 字符串起点
    needle = b"\x03\x00\x00\x00FSM"
    i = 0
    while True:
        i = raw.find(needle, i)
        if i < 0:
            break
        nxt = read_pmstr(raw, i + 76)  # 'FSM' 之后 76 字节 = uGuiTextSetText 的显示文本
        if nxt:
            s, end = nxt
            rows.append({"pid": pid, "off": i, "text": s})
        i += 4
print("total display strings:", len(rows))
seen = {}
for r in rows:
    seen.setdefault(r["text"], []).append((r["pid"], r["off"]))
print("unique:", len(seen))
out = []
for t, locs in sorted(seen.items(), key=lambda kv: -len(kv[1])):
    out.append({"text": t, "count": len(locs), "locs": locs[:5]})
json.dump(out, open(r"__PROJECT_ROOT__\00_勘察\fsm_display_strings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in out[:60]:
    print(f"{r['count']:3d}  {r['text']!r}")
