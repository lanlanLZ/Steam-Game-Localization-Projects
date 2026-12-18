# -*- coding: utf-8 -*-
"""v4：只改「显示文本」——静态 Text 的 m_Text + PlayMaker uGuiTextSetText 的显示串
（'FSM' 标记 +76 处），完全不碰状态名/变量名/事件名。
输出 04_发布/v4/beat_Data/{level4, sharedassets0.assets, resources.assets}
"""
import os, sys, struct, tempfile, io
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
OUT = ROOT + r"\04_发布\v4\beat_Data"
CJK_SRC = r"__TOOLS_DIR__\字体\01_思源黑体\SourceHanSansSC-Regular.ttf"

# 静态 Text 组件（菜单等，文件里就写死的）
TEXT_MAP = {
    "Resume game": "继续游戏", "Load game": "读取存档", "Settings": "设置", "Help": "帮助",
    "Credits": "制作名单", "Exit game": "退出游戏", "EXIT": "退出", "Language": "语言",
    "Back": "返回", "Inventory": "物品栏", "Yes": "是", "No": "否", "OKAY": "确定",
    "Controls": "操作", "Sound Scanner": "声音扫描", "Restart game": "重新开始",
    "Save game": "保存游戏", "Contact us": "联系我们",
}

# 运行时由 PlayMaker 写入的显示文本（'FSM' +76 位置）
DISPLAY_MAP = {
    # 菜单 / 提示
    "Resume game": "继续游戏", "Load game": "读取存档", "Save game": "保存游戏",
    "Save Game?": "保存游戏？", "Load Game?": "读取存档？",
    "Restart game": "重新开始", "Restart Game from the beginning?": "从头开始游戏？",
    "Settings": "设置", "Help": "帮助", "Credits": "制作名单", "Language": "语言",
    "Back": "返回", "Yes": "是", "No": "否", "OKAY": "确定", "OK": "确定",
    "Controls": "操作", "Sound Scanner": "声音扫描器", "Mixer": "混音台",
    "Inventory": "物品栏", "Contact us": "联系我们",
    "Exit game": "退出游戏", "Exit Game": "退出游戏", "Exit Game?": "退出游戏？",
    "Any Problem?": "遇到问题？", "Any problem with the game?": "游戏出现问题了吗？",
    "Do not show this message again": "不再显示此提示",
    # 物品名（点击物品栏图标后底部弹出）
    "Balloon": "气球", "Soda": "汽水", "Cassette": "磁带", "Crystal": "水晶",
    "Drumstick": "鼓槌", "Floppy Disk": "软盘", "Remote": "遥控器", "Ladder": "梯子",
    "Red chair": "红椅子", "Sewer cap": "井盖", "Sound cable": "音频线",
    "Sound studio": "录音棚", "Vending machine": "自动售货机", "Fridge": "冰箱",
    "Motorcycle": "摩托车", "Groucho glasses": "格劳乔眼镜", "Walking Teeth": "会走的牙齿",
    "Plan H": "H计划", "Temporary mind trip": "短暂的精神之旅",
    "Kumadam": "库玛丹", "Kumadam\n": "库玛丹\n", "Kumadam is skating": "库玛丹在滑冰",
    "Moss The Bassline maker": "低音制作者莫斯",
    "Mr. Moss, Bassline master.": "莫斯先生，低音大师。",
    # 物品/剧情提示
    "Game saved": "游戏已保存", "It's empty": "是空的",
    "Come back at night": "晚上再来", "Come back at night time.": "晚上再来。",
    "Find a music sample to play": "找一个音乐采样来演奏",
    "Go to sewer cap": "去井盖那里",
    "This ladder is broken": "这把梯子坏了",
    "This needs a cassette tape.": "这里需要磁带。",
    "You need to find the crystal.": "你需要找到水晶。",
    "You need to find two sticks to play.": "你需要找到两根鼓槌才能演奏。",
    "There is no sound over there, come back": "那边没有声音，回来吧",
    "Out of Lazer spoters, collect and use them again": "激光标记用完了，收集后再用",
    "Practice mixing. Collect all sounds for Live Show.": "练习混音。收集所有声音准备现场演出。",
    "Search for hidden sounds with listening": "通过聆听寻找隐藏的声音",
    "Kumadam liked your music.": "库玛丹喜欢你的音乐。",
    "Mormor liked your music.": "莫莫尔喜欢你的音乐。",
    "Amazing album": "精彩的专辑", "Nice Mix": "混音不错",
    "Click on \"R\" or \"LB\" for remote control": "按 \"R\" 或 \"LB\" 遥控",
    "You've got the sound!": "你得到了声音！",
    "You've got the sound! Play in mixer.": "你得到了声音！去混音台播放。",
    "You've got a can in inventory.": "汽水罐已放进物品栏。",
    "You've got a casette tape in inventory.": "磁带已放进物品栏。",
    "You've got a crystal in inventory.": "水晶已放进物品栏。",
    "You've got the cassette tape.": "你拿到了磁带。",
    "You've got the crystal.": "你拿到了水晶。",
    "You've got the sticks. Now you can play.": "你拿到了鼓槌，现在可以演奏了。",
    "You've got a drum stick in inventory.": "鼓槌已放进物品栏。",
    "Hover Bike is not working": "悬浮摩托坏了，得另想办法",
    "Wow, That was Rad": "哇，太带感了",
}

def enc_str(s):
    b = s.encode("utf-8")
    return struct.pack("<i", len(b)) + b + b"\0" * ((-len(b)) % 4)

def read_str(raw, off):
    ln = struct.unpack_from("<i", raw, off)[0]
    return raw[off + 4:off + 4 + ln].decode("utf-8", "replace")

def patch_display(raw, log, pid):
    needle = b"\x03\x00\x00\x00FSM"
    hits = []
    i = 0
    while True:
        i = raw.find(needle, i)
        if i < 0:
            break
        pos = i + 76
        if pos + 4 <= len(raw):
            ln = struct.unpack_from("<i", raw, pos)[0]
            if 0 < ln <= 2000 and pos + 4 + ln <= len(raw):
                try:
                    s = raw[pos + 4:pos + 4 + ln].decode("utf-8")
                except UnicodeDecodeError:
                    s = None
                if s in DISPLAY_MAP:
                    hits.append((pos, s))
        i += 4
    for pos, s in sorted(hits, key=lambda x: -x[0]):
        ln = struct.unpack_from("<i", raw, pos)[0]
        raw = raw[:pos] + enc_str(DISPLAY_MAP[s]) + raw[pos + 4 + ln + ((-ln) % 4):]
        log.append((pid, s))
    return raw, len(hits)

def merge_cjk(base_bytes, chars, tag):
    base = TTFont(io.BytesIO(base_bytes), lazy=False)
    target = base["head"].unitsPerEm
    cm0 = base.getBestCmap()
    need = [c for c in chars if ord(c) not in cm0]
    if not need:
        print(f"   {tag}: 已覆盖，跳过")
        return base_bytes, []
    cjk = TTFont(CJK_SRC, lazy=False)
    opts = subset.Options(); opts.layout_features = []
    opts.name_IDs = ["*"]; opts.notdef_outline = True; opts.recalc_bounds = True
    opts.drop_tables += ["BASE", "STAT", "vhea", "vmtx", "VORG"]
    sub = subset.Subsetter(options=opts); sub.populate(text="".join(need)); sub.subset(cjk)
    if cjk["head"].unitsPerEm != target:
        scale_upem(cjk, target)
    f1 = tempfile.NamedTemporaryFile(suffix=".ttf", delete=False); f1.write(base_bytes); f1.close()
    f2 = tempfile.NamedTemporaryFile(suffix=".ttf", delete=False); cjk.save(f2.name); f2.close()
    mo = MergeOptions()
    mo.drop_tables = list(dict.fromkeys(list(mo.drop_tables) + ["DSIG","JSTF","PCLT","kern","cvt ","fpgm","prep","gasp","VDMX"]))
    merged = Merger(mo).merge([f1.name, f2.name])
    merged.save(f1.name)
    data = open(f1.name, "rb").read()
    chk = TTFont(io.BytesIO(data), lazy=True)
    cm = chk.getBestCmap()
    missing = [c for c in need if ord(c) not in cm]
    print(f"   merge {tag}: upem {target} +{len(need)} size {len(data)} missing {len(missing)}")
    return data, missing

def main():
    os.makedirs(OUT, exist_ok=True)
    chars = "".join(sorted({c for v in list(TEXT_MAP.values()) + list(DISPLAY_MAP.values())
                            for c in v if ord(c) > 0x2000}))
    print("chars:", len(chars))
    # ---------- level4 ----------
    st = {}
    for o in UnityPy.load(GAME + r"\globalgamemanagers.assets").objects:
        if o.type.name == "MonoScript":
            st[o.path_id] = getattr(o.read(), "m_ClassName", "")
    env = UnityPy.load(ORIG + r"\level4.orig")
    sf = list(env.files.values())[0]
    log, texts, disp = [], 0, 0
    for pid, obj in list(sf.objects.items()):
        if obj.type.name != "MonoBehaviour":
            continue
        raw = obj.get_raw_data()
        fid, spid = struct.unpack("<iq", raw[16:28])
        cls = st.get(spid)
        if cls == "Text":
            old = read_str(raw, 252)
            key = old.rstrip("\n")
            if key in TEXT_MAP:
                trail = "\n" if old.endswith("\n") else ""
                obj.set_raw_data(raw[:252] + enc_str(TEXT_MAP[key] + trail))
                texts += 1
        elif cls == "PlayMakerFSM":
            new, n = patch_display(raw, log, pid)
            if n:
                obj.set_raw_data(new)
                disp += n
    print("level4: text", texts, "display", disp)
    open(OUT + r"\level4", "wb").write(sf.save())
    # ---------- sharedassets0（HighVoltage Rough）----------
    env2 = UnityPy.load(ORIG + r"\sharedassets0.assets.orig")
    sf2 = list(env2.files.values())[0]
    for pid, o in list(sf2.objects.items()):
        if o.type.name != "Font":
            continue
        t = o.read_typetree()
        if t.get("m_Name") != "HighVoltage Rough":
            continue
        data, _ = merge_cjk(bytes(t["m_FontData"]), chars, "sharedassets0:" + t["m_Name"])
        t["m_FontData"] = list(data)
        o.save_typetree(t)
    open(OUT + r"\sharedassets0.assets", "wb").write(sf2.save())
    print("sharedassets0 ok", os.path.getsize(OUT + r"\sharedassets0.assets"))
    # ---------- resources（当前已含 CJK 子集，按需增量合并）----------
    env3 = UnityPy.load(GAME + r"\resources.assets")
    for o in list(env3.objects):
        if o.type.name != "Font":
            continue
        t = o.read_typetree()
        try:
            data, _ = merge_cjk(bytes(t["m_FontData"]), chars, "res:" + str(t.get("m_Name")))
        except Exception as e:
            print("   skip", t.get("m_Name"), e)
            continue
        t["m_FontData"] = list(data)
        o.save_typetree(t)
    sf3 = list(env3.files.values())[0]
    open(OUT + r"\resources.assets", "wb").write(sf3.save())
    print("resources ok", os.path.getsize(OUT + r"\resources.assets"))

if __name__ == "__main__":
    main()
