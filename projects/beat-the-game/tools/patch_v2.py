# -*- coding: utf-8 -*-
"""v0.2：菜单/UI 的 FSM 文案 + 物品名 + 全部动态字体合并 CJK。
输出 04_发布/v0_2/beat_Data/{level4,sharedassets0.assets,resources.assets}
"""
import os, sys, struct, tempfile
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\fonttools_pkg")
import UnityPy
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.merge import Merger
from fontTools.merge.options import Options as MergeOptions

ROOT = r"__PROJECT_ROOT__"
GAME = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
ORIG = ROOT + r"\00_勘察\_orig"
OUT = ROOT + r"\04_发布\v0_2\beat_Data"
CJK_SRC = r"__TOOLS_DIR__\字体\01_思源黑体\SourceHanSansSC-Regular.ttf"

SETTER_PIDS = [24891, 25049, 25147, 25148, 25149, 25262, 25448, 25554, 25885,
               26034, 26035, 26036, 26174, 26282, 26538, 26781, 27129, 27322]
TEXT_MAP = {
    "Resume game": "继续游戏", "Load game": "读取存档", "Settings": "设置", "Help": "帮助",
    "Credits": "制作名单", "Exit game": "退出游戏", "EXIT": "退出", "Language": "语言",
    "Back": "返回", "Inventory": "物品栏", "Yes": "是", "No": "否", "OKAY": "确定",
    "Controls": "操作", "Sound Scanner": "声音扫描", "Restart game": "重新开始",
    "Save game": "保存游戏", "Contact us": "联系我们", "Turkce": "Turkce",
}
FSM_MAP = {
    "Hover Bike is not working": "悬浮摩托坏了，得另想办法",
    "Resume game": "继续游戏", "Settings": "设置", "Help": "帮助", "Credits": "制作名单",
    "Exit Game?": "退出游戏？", "Exit Game": "退出游戏", "Exit game": "退出游戏",
    "Language": "语言", "Back": "返回", "Yes": "是", "No": "否", "OKAY": "确定",
    "Save Game?": "保存游戏？", "Save game": "保存游戏", "Load Game?": "读取存档？",
    "Load game": "读取存档", "Restart game": "重新开始",
    "Restart Game from the beginning?": "从头开始游戏？", "Controls": "操作",
    "Sound Scanner": "声音扫描器", "Sound Scanner:\n": "声音扫描器：\n",
    "Mixer": "混音台", "Mixer:": "混音台：", "Inventory": "物品栏",
    "Contact us": "联系我们", "Any Problem?": "遇到问题？", "Any Problem": "遇到问题",
    "Any problem with the game?": "游戏出现问题了吗？",
    "Any issues or crazy ideas? Support@WormAnimation.com": "有问题或疯狂点子？写信到 Support@WormAnimation.com",
    "Good day for writing negative review ? Please stop, we can fix it, let us know about the issue via support@WormAnimation.com": "想写差评？请先等等，我们可以修，写信到 support@WormAnimation.com 告诉我们。",
    "Do not show this message again": "不再显示此提示",
    "Collect items and sounds": "收集物品与声音",
    "Find useful items": "寻找有用的物品",
    "Find all sound samples in mixer": "在混音台里找齐所有声音样本",
    "Collect all sounds in your sound mixer and turn back here and play.": "在混音台里收齐所有声音，再回到这里演出。",
    "Explore the environment, they are all around you.": "四处探索，它们就在你周围。",
    "Look around for more items,  All items will be automatically used when needed.": "继续寻找更多物品。需要时物品会自动使用。",
    "Use The Mixer": "使用混音台", "Use the sound scanner": "使用声音扫描器",
    "to mix sounds": "用来混音", "to find distant sounds": "用来寻找远处的声音",
    "after a long sleep...": "沉睡许久之后……", "Enter and Collect": "进入并收集",
    "SOUND STUDIO": "声音工作室", "Tutorial Message": "教程提示",
    "Wow, That was Rad": "哇，太带感了",
    'Laser Mark = "A button" or "Space" ON / OFF = "LB" or "R"': '激光标记 = "A 键" 或 "Space"   开 / 关 = "LB" 或 "R"',
    'Laser Mark = "A" ON / OFF = "LB" ': '激光标记 = "A"   开 / 关 = "LB" ',
    "Mouse controlls     |     Joystick controlls": "鼠标操作     |     手柄操作",
    "Wait for othwer script to be complete.": "等待其他脚本完成。",
    # 物品名
    "Balloon": "气球", "SodaCan": "汽水罐", "Cassette": "磁带", "Drum Stick": "鼓槌",
    "Crystal": "水晶", "missingItem": "缺失物品", "MissingItem": "缺失物品",
}
def enc_str(s):
    b = s.encode("utf-8")
    return struct.pack("<i", len(b)) + b + b"\0" * ((-len(b)) % 4)
def read_str(raw, off):
    ln = struct.unpack_from("<i", raw, off)[0]
    return raw[off+4:off+4+ln].decode("utf-8", "replace")
def replace_lp(raw, mapping, log, pid):
    out, i, n = bytearray(), 0, 0
    while i < len(raw) - 4:
        ln = struct.unpack_from("<i", raw, i)[0]
        if 1 <= ln <= 2000 and i + 4 + ln <= len(raw):
            try:
                s = raw[i+4:i+4+ln].decode("utf-8")
                ok = all((32 <= ord(c) < 127) or c in "\n\r\t" or ord(c) > 0x7f for c in s)
            except UnicodeDecodeError:
                ok = False
            if ok and s in mapping:
                out += enc_str(mapping[s]); i += 4 + ln + ((-ln) % 4); n += 1
                log.append((pid, s)); continue
        out.append(raw[i]); i += 1
    out += raw[i:]
    return bytes(out), n

def merge_cjk(base_bytes, chars, tag):
    base = TTFont(__import__("io").BytesIO(base_bytes), lazy=False)
    target = base["head"].unitsPerEm
    cjk = TTFont(CJK_SRC, lazy=False)
    opts = subset.Options(); opts.layout_features = []
    opts.name_IDs = ["*"]; opts.notdef_outline = True; opts.recalc_bounds = True
    opts.drop_tables += ["BASE", "STAT", "vhea", "vmtx", "VORG"]
    sub = subset.Subsetter(options=opts); sub.populate(text=chars); sub.subset(cjk)
    if cjk["head"].unitsPerEm != target:
        scale_upem(cjk, target)
    f1 = tempfile.NamedTemporaryFile(suffix=".ttf", delete=False); f1.write(base_bytes); f1.close()
    f2 = tempfile.NamedTemporaryFile(suffix=".ttf", delete=False); cjk.save(f2.name); f2.close()
    mo = MergeOptions()
    mo.drop_tables = list(dict.fromkeys(list(mo.drop_tables) + ["DSIG","JSTF","PCLT","kern","cvt ","fpgm","prep","gasp","VDMX"]))
    merged = Merger(mo).merge([f1.name, f2.name])
    merged.save(f1.name)
    data = open(f1.name, "rb").read()
    chk = TTFont(__import__("io").BytesIO(data), lazy=True)
    cm = chk.getBestCmap()
    missing = [c for c in chars if ord(c) not in cm]
    print(f"   merge {tag}: upem {target} size {len(data)} missing {len(missing)}")
    return data, missing

def main():
    os.makedirs(OUT, exist_ok=True)
    chars = "".join(sorted({c for v in list(TEXT_MAP.values()) + list(FSM_MAP.values()) for c in v if ord(c) > 0x2000}))
    print("chars:", len(chars))
    # ---------- level4 ----------
    st = {}
    for o in UnityPy.load(GAME + r"\globalgamemanagers.assets").objects:
        if o.type.name == "MonoScript":
            st[o.path_id] = getattr(o.read(), "m_ClassName", "")
    env = UnityPy.load(ORIG + r"\level4.orig")
    sf = list(env.files.values())[0]
    log, hits = [], 0
    for pid, obj in list(sf.objects.items()):
        if obj.type.name != "MonoBehaviour": continue
        raw = obj.get_raw_data()
        fid, spid = struct.unpack("<iq", raw[16:28])
        cls = st.get(spid)
        if cls == "Text":
            old = read_str(raw, 252); key = old.rstrip("\n")
            if key in TEXT_MAP:
                trail = "\n" if old.endswith("\n") else ""
                obj.set_raw_data(raw[:252] + enc_str(TEXT_MAP[key] + trail)); hits += 1
        elif cls == "PlayMakerFSM" and pid in SETTER_PIDS:
            new, n = replace_lp(raw, FSM_MAP, log, pid)
            if n: obj.set_raw_data(new)
    # 字体类对象（level4 内若自带 Font）
    l4_fonts = [p for p, o in sf.objects.items() if o.type.name == "Font"]
    for pid in l4_fonts:
        o = sf.objects[pid]; t = o.read_typetree()
        data, _ = merge_cjk(bytes(t["m_FontData"]), chars, f"level4:{t['m_Name']}")
        t["m_FontData"] = list(data); o.save_typetree(t)
    open(OUT + r"\level4", "wb").write(sf.save())
    print("level4 ok, text hits", hits, "fsm", len(log), "fonts", len(l4_fonts))
    # ---------- sharedassets0 ----------
    env2 = UnityPy.load(ORIG + r"\sharedassets0.assets.orig")
    sf2 = list(env2.files.values())[0]
    for pid, o in list(sf2.objects.items()):
        if o.type.name != "Font": continue
        t = o.read_typetree()
        if t.get("m_Name") != "HighVoltage Rough": continue
        data, _ = merge_cjk(bytes(t["m_FontData"]), chars, "sharedassets0:" + t["m_Name"])
        t["m_FontData"] = list(data); o.save_typetree(t)
    open(OUT + r"\sharedassets0.assets", "wb").write(sf2.save())
    print("sharedassets0 ok")
    # ---------- resources.assets ----------
    env3 = UnityPy.load(GAME + r"\resources.assets")
    for o in list(env3.objects):
        if o.type.name != "Font": continue
        t = o.read_typetree()
        try:
            data, _ = merge_cjk(bytes(t["m_FontData"]), chars, f"res:{t.get('m_Name')}")
        except Exception as e:
            print("   skip", t.get("m_Name"), e); continue
        t["m_FontData"] = list(data); o.save_typetree(t)
    sf3 = list(env3.files.values())[0]
    open(OUT + r"\resources.assets", "wb").write(sf3.save())
    print("resources ok", os.path.getsize(OUT + r"\resources.assets"))

if __name__ == "__main__":
    main()
