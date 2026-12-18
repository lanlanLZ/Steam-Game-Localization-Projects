# -*- coding: utf-8 -*-
"""v0.1：菜单/UI 文本由 PlayMaker「设置 Text」类 FSM 在运行时写入，静态 Text 只是占位。
本脚本在 18 个 setter FSM 里按字典替换英文串（土耳其语不动），并处理物品名 Balloon。
"""
import sys, os, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy

ROOT = r"__PROJECT_ROOT__"
GAME = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
ORIG = os.path.join(ROOT, "00_勘察", "_orig")
FONT_ZH = os.path.join(ROOT, "00_勘察", "fonts", "ttf", "HighVoltage_Rough_zh_v0.ttf")
OUT = os.path.join(ROOT, "04_发布", "v0", "beat_Data")

SETTER_PIDS = [24891, 25049, 25147, 25148, 25149, 25262, 25448, 25554, 25885,
               26034, 26035, 26036, 26174, 26282, 26538, 26781, 27129, 27322]

TEXT_MAP = {
    "Resume game": "继续游戏", "Load game": "读取存档", "Settings": "设置",
    "Help": "帮助", "Credits": "制作名单", "Exit game": "退出游戏", "EXIT": "退出",
    "Language": "语言", "Back": "返回", "Inventory": "物品栏", "Yes": "是",
    "No": "否", "OKAY": "确定", "Controls": "操作", "Sound Scanner": "声音扫描",
    "Restart game": "重新开始", "Exit game?": "退出游戏？", "Save game?": "保存游戏？",
    "Load last saved game?": "读取上一次存档？", "Restart game from the beginning?": "从头开始游戏？",
    "These are all your items, they will be used automatically when needed.": "这些是你的全部物品，需要时会自动使用。",
    "Look around for items and sounds.": "四处寻找物品与声音。",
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
    "Balloon": "气球",
}

def enc_str(s):
    b = s.encode("utf-8")
    return struct.pack("<i", len(b)) + b + b"\0" * ((-len(b)) % 4)

def read_str(raw, off):
    ln = struct.unpack_from("<i", raw, off)[0]
    if ln < 0 or off + 4 + ln > len(raw):
        return None
    return raw[off + 4: off + 4 + ln].decode("utf-8", "replace")

def replace_lp(raw, mapping, log, pid):
    out, i, n = bytearray(), 0, 0
    while i < len(raw) - 4:
        ln = struct.unpack_from("<i", raw, i)[0]
        if 1 <= ln <= 2000 and i + 4 + ln <= len(raw):
            try:
                s = raw[i + 4: i + 4 + ln].decode("utf-8")
                ok = all((32 <= ord(c) < 127) or c in "\n\r\t" or ord(c) > 0x7f for c in s)
            except UnicodeDecodeError:
                ok = False
            if ok and s in mapping:
                out += enc_str(mapping[s])
                i += 4 + ln + ((-ln) % 4)
                n += 1
                log.append((pid, s, mapping[s]))
                continue
        out.append(raw[i])
        i += 1
    out += raw[i:]
    return bytes(out), n

def script_table():
    env = UnityPy.load(os.path.join(GAME, "globalgamemanagers.assets"))
    t = {}
    for o in env.objects:
        if o.type.name == "MonoScript":
            d = o.read()
            t[o.path_id] = getattr(d, "m_ClassName", "") or getattr(d, "m_Name", "")
    return t

def main():
    os.makedirs(OUT, exist_ok=True)
    scripts = script_table()
    env = UnityPy.load(os.path.join(ORIG, "level4.orig"))
    sf = list(env.files.values())[0]
    log, text_hits = [], 0
    for pid, obj in list(sf.objects.items()):
        if obj.type.name != "MonoBehaviour":
            continue
        raw = obj.get_raw_data()
        fid, spid = struct.unpack("<iq", raw[16:28])
        cls = scripts.get(spid)
        if cls == "Text":
            old = read_str(raw, 252)
            if old is None:
                continue
            key = old.rstrip("\n")
            new = TEXT_MAP.get(key)
            if new is None:
                continue
            trail = "\n" if old.endswith("\n") else ""
            obj.set_raw_data(raw[:252] + enc_str(new + trail))
            text_hits += 1
        elif cls == "PlayMakerFSM" and pid in SETTER_PIDS:
            new, n = replace_lp(raw, FSM_MAP, log, pid)
            if n:
                obj.set_raw_data(new)
            if pid == 24608:
                pass
    # 24608 (Icon_Balloon 的 FSM) 里 "Balloon" 没有长度前缀，做等长替换：气球 + 空格 = 7 字节
    obj = sf.objects[24608]
    raw = obj.get_raw_data()
    if b"Balloon" in raw:
        obj.set_raw_data(raw.replace(b"Balloon", "气球 ".encode("utf-8")))
        log.append((24608, "Balloon(raw)", "气球 "))
    data = sf.save()
    open(os.path.join(OUT, "level4"), "wb").write(data)
    print(f"level4 {len(data)}B, static text {text_hits}, fsm replacements {len(log)}")
    for r in log:
        print("   ", r)

    # 字体
    env2 = UnityPy.load(os.path.join(ORIG, "sharedassets0.assets.orig"))
    sf2 = list(env2.files.values())[0]
    ttf = open(FONT_ZH, "rb").read()
    for pid, o in list(sf2.objects.items()):
        if o.type.name != "Font":
            continue
        t = o.read_typetree()
        if t.get("m_Name") != "HighVoltage Rough":
            continue
        t["m_FontData"] = list(ttf)
        o.save_typetree(t)
        print("font patched", pid, len(ttf))
    data = sf2.save()
    open(os.path.join(OUT, "sharedassets0.assets"), "wb").write(data)
    print("sharedassets0.assets", len(data), "B")

if __name__ == "__main__":
    main()
