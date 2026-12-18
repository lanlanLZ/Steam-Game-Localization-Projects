# -*- coding: utf-8 -*-
"""v7：v6 + 补 3 条漏译（Save game (available in full version) / BLOOM / Particles）。v6：把三个场景里「写死在文件里的」静态文本翻译成中文
 - UGUI Text  : m_Text 固定在 raw offset 252（长度前缀 + UTF-8 + 4 字节对齐）
 - TextMeshPro: m_text 固定在 raw offset 196（同一套字符串规则），后面可能还有字段 → 只拼接该字符串
 - level4 以 04_发布/v4 的产物为基线（保留 v4 的 FSM 显示串翻译）
 - 字体：把静态表和运行时表里的所有汉字增量合并进现有字体
输出 04_发布/v9/beat_Data/{level2,level3,level4,resources.assets,sharedassets0.assets}
"""
import os, re, sys, struct, io, tempfile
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
V4 = ROOT + r"\04_发布\v4\beat_Data"
OUT = ROOT + r"\04_发布\v9\beat_Data"
TSV = ROOT + r"\03_译表\正式\zh_ui_map.tsv"
CJK_SRC = r"__TOOLS_DIR__\字体\01_思源黑体\SourceHanSansSC-Regular.ttf"

# 「{S}」= 沿用原文里那一长串空格（图标占位），保证排版不跑偏
STATIC = {
    # ---------- level2 片头 / 制作名单 ----------
    "Worm presents": "Worm 出品",
    "press any button to start": "按任意键开始",
    "Music:\nMarc Houle\nCemre Ozkurt": "音乐：\nMarc Houle\nCemre Ozkurt",
    "Executive Producer:\nYesim Demirci Ozkurt": "执行制作：\nYesim Demirci Ozkurt",
    "Animation:\nFerit Yücel \nCemre Ozkurt": "动画：\nFerit Yücel \nCemre Ozkurt",
    "Voice over:\nCemre Ozkurt\nErik Braa": "配音：\nCemre Ozkurt\nErik Braa",
    "Character rigging:\nSinan Eroğlu, Paul Katzen": "角色绑定：\nSinan Eroğlu, Paul Katzen",
    "d e d i c a t e d    t o    Y e s i m   m y   l o v e": "谨 以 此 作 献 给 我 的 爱 人  Y e s i m",
    "Environment art:\nCemre Ozkurt, Serhat Yücekaya\nGöktuğ Demir, Niyazi Selimoglu\nEmin Cenker, Serkan Buldan Ferhat Tanman\n":
        "环境美术：\nCemre Ozkurt, Serhat Yücekaya\nGöktuğ Demir, Niyazi Selimoglu\nEmin Cenker, Serkan Buldan Ferhat Tanman\n",
    "Story:\nCemre Ozkurt \nYesim Demirci Ozkurt": "故事：\nCemre Ozkurt \nYesim Demirci Ozkurt",
    "Cinematic Audio:\nNikhil Koparkar\nCemre Ozkurt\nAli Kuru\nRichard Gould":
        "过场音效：\nNikhil Koparkar\nCemre Ozkurt\nAli Kuru\nRichard Gould",
    "Character Art:\nCemre Ozkurt\nNiyazi Selimoğlu\nSerhat Yücekaya":
        "角色美术：\nCemre Ozkurt\nNiyazi Selimoğlu\nSerhat Yücekaya",
    "a    g  a  m  e    b  y     C  e  m  r  e    O  z  k  u  r  t":
        "游  戏  制  作     C  e  m  r  e    O  z  k  u  r  t",
    "Founder | Art Director:\nCemre Ozkurt": "创始人 | 艺术总监：\nCemre Ozkurt",
    "Programming:\nDavut Engin \nCemre Ozkurt \nOnur Er\n": "程序：\nDavut Engin \nCemre Ozkurt \nOnur Er\n",
    # ---------- level3 载入 ----------
    "L  O  A  D  I  N  G ": "加  载  中 ",
    # ---------- level4 TMP ----------
    "Volume\n": "音量\n",
    "GET READY FOR LIVE PLAY": "准备开始现场演出",
    "Success level": "关卡成功",
    'click "A" or "Space" to': '按 "A" 或 "Space"',
    "Sounds": "声音",
    "Effects": "效果",
    "Mixer : DP-808": "混音台：DP-808",
    # ---------- v7 补漏 ----------
    "Save game (available in full version)": "保存游戏（完整版可用）",
    "BLOOM\n": "泛光\n",
    "Particles\n": "粒子\n",
    "SSAO PRO": "环境光遮蔽 PRO",
    "SSAO Unity": "环境光遮蔽 Unity",
    "Follow blinking frames\nThey will help you create your perfect live set":
        "跟着闪烁的框走\n它们会帮你拼出完美的现场演出",
    # ---------- level4 UGUI Text ----------
    "Sound Scanner:\n": "声音扫描：\n",
    'Search objects and click {S}or "Space" to laser mark them':
        '搜索物体并点击 {S}或 "Space" 进行激光标记',
    "Mouse Controlls{S}|{S}Joystick Controlls\n": "鼠标操作{S}|{S}手柄操作\n",
    'Click on " space "  or {S}to enter\n': '点击 " space " 或 {S}进入\n',
    "Do not show this message again": "不再显示此提示",
    "Laser mark objects": "激光标记物体",
    "SOUND STUDIO": "录 音 棚",
    "Restart game from the beginning?": "从头开始游戏？",
    "Any issues or crazy ideas?\nSupport@WormAnimation.com\n": "有 bug 或疯狂想法？\nSupport@WormAnimation.com\n",
    "Look around for items and sounds.\n\nUse Sound Scanner on top left menu for finding distant hidden sounds.\n\nCheck your Sound Mixer after collecting new sounds. \nPlay and practice sound mixing with using volume sliders and clip lunchers. \nUse your ear and mix them as you like.\n\nAfter you collect all the sounds in mixer, go to Sound Studio and Play Live Show. \nIf you can pass the Live Show, your new fan will take you to the next stage.\n":
        "四处寻找物品和声音。\n\n用左上角菜单里的声音扫描器寻找远处隐藏的声音。\n\n收集到新声音后查看你的混音台。\n用音量滑块和片段启动器练习混音。\n用耳朵听，随自己的喜好去混。\n\n在混音台收齐所有声音后，去录音棚开始现场演出。\n如果你能通过现场演出，新的粉丝会带你进入下一关。\n",
    "Mixer": "混音台",
    "Mixer:": "混音台：",
    "Exit game?": "退出游戏？",
    "Any Problem?": "遇到问题？",
    "Collect items and sounds": "收集物品和声音",
    "Find useful items": "寻找有用的物品",
    'Click on " space "  or {S}to collect\n': '点击 " space " 或 {S}收集\n',
    "Explore the environment, they are all around you.": "四处探索，它们就在你周围。",
    "Camera Auto correct": "相机自动校正",
    "to mix sounds": "用来混音",
    "Any Problem with the game?": "游戏出现问题了吗？",
    "English": "英语",
    "after a long sleep...": "沉睡许久之后……",
    'Laser Mark = "A button" or "Space"\nON / OFF = "LB" or "R"  ':
        '激光标记 = "A 键" 或 "Space"\n开 / 关 = "LB" 或 "R"  ',
    "to find distant sounds": "用来寻找远处的声音",
    "to be continued": "未完待续",
    "Tutorial message ": "教程提示 ",
    "These are all your items, they will be used automatically when needed.\n":
        "这些是你的全部物品，需要时会自动使用。\n",
    "Load last saved game?": "读取上次存档？",
    'Spotting objects = "A"\nON / OFF = "LB" ': '标记物体 = "A"\n开 / 关 = "LB" ',
    "Exit Game": "退出游戏",
    "Collect all sounds in your sound mixer and turn back here and play.":
        "在混音台收齐所有声音，再回到这里播放。",
    "Save game?": "保存游戏？",
    'Thank you for playing "Beat The Game"\n15 minutes time limit is over.\nFull version will be available soon.\n\n\n':
        '感谢游玩《Beat The Game》\n15 分钟时间到了。\n完整版即将推出。\n\n\n',
    "Invert Mouse": "反转鼠标",
    "Antialising": "抗锯齿",
}

def build_matcher(mapping):
    """返回 fn(s) -> 译文或 None。键里的 {S} 表示「任意长度的一串空格」，
    译文里的 {S} 会依次填入原文里对应那串空格，保证图标占位宽度不变。"""
    exact, pats = {}, []
    for k, v in mapping.items():
        if "{S}" in k:
            rx = re.escape(k).replace(re.escape("{S}"), "( +)")
            pats.append((re.compile(rx), v))
        else:
            exact[k] = v

    def fn(s):
        if s in exact:
            return exact[s]
        for rx, v in pats:
            m = rx.fullmatch(s)
            if m:
                runs = list(m.groups())
                parts = v.split("{S}")
                buf = parts[0]
                for i, p in enumerate(parts[1:]):
                    buf += runs[i] + p
                return buf
        return None
    return fn

MATCH = build_matcher(STATIC)

def enc_str(s):
    b = s.encode("utf-8")
    return struct.pack("<i", len(b)) + b + b"\0" * ((-len(b)) % 4)

def read_str(raw, off):
    ln = struct.unpack_from("<i", raw, off)[0]
    return raw[off + 4:off + 4 + ln].decode("utf-8", "replace")

def patch_static(raw, off, log, pid, tag):
    if len(raw) < off + 4:
        return raw, 0
    old = read_str(raw, off)
    new_text = MATCH(old)
    if new_text is None:
        return raw, 0
    ln = struct.unpack_from("<i", raw, off)[0]
    tail = raw[off + 4 + ln + ((-ln) % 4):]
    log.append((tag, pid, old[:40]))
    return raw[:off] + enc_str(new_text) + tail, 1

def script_names():
    st = {}
    for o in UnityPy.load(GAME + r"\globalgamemanagers.assets").objects:
        if o.type.name == "MonoScript":
            try:
                st[o.path_id] = getattr(o.read(), "m_ClassName", "")
            except Exception:
                pass
    return st

def merge_cjk(base_bytes, chars, tag):
    base = TTFont(io.BytesIO(base_bytes), lazy=False)
    target = base["head"].unitsPerEm
    cm0 = base.getBestCmap()
    need = [c for c in chars if ord(c) not in cm0]
    if not need:
        print(f"   {tag}: 已覆盖")
        return base_bytes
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
    mo.drop_tables = list(dict.fromkeys(list(mo.drop_tables) +
                        ["DSIG", "JSTF", "PCLT", "kern", "cvt ", "fpgm", "prep", "gasp", "VDMX"]))
    merged = Merger(mo).merge([f1.name, f2.name])
    merged.save(f1.name)
    data = open(f1.name, "rb").read()
    print(f"   {tag}: +{len(need)} -> {len(data)}B")
    return data

def all_chars():
    chars = set()
    for v in STATIC.values():
        chars |= {c for c in v.replace("{S}", "") if ord(c) > 0x2000}
    with io.open(TSV, encoding="utf-8") as f:
        next(f, None)
        for line in f:
            if "\t" in line:
                chars |= {c for c in line.split("\t", 1)[1] if ord(c) > 0x2000}
    return "".join(sorted(chars))

def main():
    os.makedirs(OUT, exist_ok=True)
    st = script_names()
    # ---------- 场景 ----------
    ORIG = ROOT + r"\00_勘察\_orig"
    for lvl, src in (("level2", ORIG + r"\level2.orig"),
                     ("level3", ORIG + r"\level3.orig"),
                     ("level4", ORIG + r"\level4.orig")):
        env = UnityPy.load(src)
        sf = list(env.files.values())[0]
        log, n = [], 0
        for pid, o in list(sf.objects.items()):
            if o.type.name != "MonoBehaviour":
                continue
            raw = o.get_raw_data()
            if len(raw) < 28:
                continue
            _, spid = struct.unpack("<iq", raw[16:28])
            cls = st.get(spid) or ""
            if cls == "Text":
                new, c = patch_static(raw, 252, log, pid, "Text")
                if c:
                    o.set_raw_data(new); n += c
            elif "TextMeshPro" in cls:
                # TMP 的 SDF 图集是静态的、没有中文字形，改中文会显示空白 → 保持英文
                pass
        open(OUT + "\\" + lvl, "wb").write(sf.save())
        print(f"{lvl}: {n} 处", [(t, p) for t, p, _ in log][:8])
    # ---------- 字体 ----------
    chars = all_chars()
    print("chars:", len(chars))
    env = UnityPy.load(GAME + r"\resources.assets")
    for o in list(env.objects):
        if o.type.name != "Font":
            continue
        t = o.read_typetree()
        t["m_FontData"] = list(merge_cjk(bytes(t["m_FontData"]), chars, "res:" + str(t.get("m_Name"))))
        o.save_typetree(t)
    open(OUT + r"\resources.assets", "wb").write(list(env.files.values())[0].save())
    env2 = UnityPy.load(GAME + r"\sharedassets0.assets")
    for o in list(env2.objects):
        if o.type.name != "Font":
            continue
        t = o.read_typetree()
        t["m_FontData"] = list(merge_cjk(bytes(t["m_FontData"]), chars, "sh0:" + str(t.get("m_Name"))))
        o.save_typetree(t)
    open(OUT + r"\sharedassets0.assets", "wb").write(list(env2.files.values())[0].save())
    print("fonts ok")

if __name__ == "__main__":
    main()
