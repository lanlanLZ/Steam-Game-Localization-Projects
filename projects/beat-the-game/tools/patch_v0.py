# -*- coding: utf-8 -*-
"""v0 打样：level4 的 UGUI Text + PlayMaker FSM 字符串换中文，sharedassets0.assets 的
HighVoltage Rough 字体换成含 CJK 的合并字体。源从 _orig 备份读，产物写 04_发布/v0/beat_Data。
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

TEXTS = {
    "Resume game": "继续游戏",
    "Load game": "读取存档",
    "Settings": "设置",
    "Help": "帮助",
    "Credits": "制作名单",
    "Exit game": "退出游戏",
    "EXIT": "退出",
    "Language": "语言",
    "Back": "返回",
    "Inventory": "物品栏",
    "Yes": "是",
    "No": "否",
    "OKAY": "确定",
    "Controls": "操作",
    "Sound Scanner": "声音扫描",
    "Restart game": "重新开始",
    "Exit game?": "退出游戏？",
    "Save game?": "保存游戏？",
    "Load last saved game?": "读取上一次存档？",
    "Restart game from the beginning?": "从头开始游戏？",
    "These are all your items, they will be used automatically when needed.": "这些是你的全部物品，需要时会自动使用。",
    "Look around for items and sounds.": "四处寻找物品与声音。",
}
FSM_TEXTS = {(25147, "Hover Bike is not working"): "悬浮摩托坏了，得另想办法"}

def script_table():
    env = UnityPy.load(os.path.join(GAME, "globalgamemanagers.assets"))
    t = {}
    for o in env.objects:
        if o.type.name == "MonoScript":
            d = o.read()
            t[o.path_id] = getattr(d, "m_ClassName", "") or getattr(d, "m_Name", "")
    return t

def read_str(raw, off):
    ln = struct.unpack_from("<i", raw, off)[0]
    if ln < 0 or off + 4 + ln > len(raw):
        return None
    return raw[off + 4: off + 4 + ln].decode("utf-8", "replace")

def enc_str(s):
    b = s.encode("utf-8")
    return struct.pack("<i", len(b)) + b + b"\0" * ((-len(b)) % 4)

def patch_level4():
    scripts = script_table()
    env = UnityPy.load(os.path.join(ORIG, "level4.orig"))
    sf = list(env.files.values())[0]
    hit, miss, go = 0, [], []
    for pid, obj in list(sf.objects.items()):
        tname = obj.type.name
        if tname == "MonoBehaviour":
            raw = obj.get_raw_data()
            fid, spid = struct.unpack("<iq", raw[16:28])
            cls = scripts.get(spid)
            if cls == "Text":
                old = read_str(raw, 252)
                if old is None:
                    continue
                key = old.rstrip("\n")
                new = TEXTS.get(key)
                if new is None:
                    continue
                trail = "\n" if old.endswith("\n") else ""
                obj.set_raw_data(raw[:252] + enc_str(new + trail))
                hit += 1
                go.append((pid, key, new))
                continue
            for (fpid, olds), news in FSM_TEXTS.items():
                if pid != fpid:
                    continue
                needle = enc_str(olds)
                idx = raw.find(needle)
                if idx < 0:
                    miss.append((pid, olds))
                    continue
                obj.set_raw_data(raw[:idx] + enc_str(news) + raw[idx + len(needle):])
                hit += 1
                go.append((pid, olds, news))
    data = sf.save()
    open(os.path.join(OUT, "level4"), "wb").write(data)
    print(f"level4 saved {len(data)}B, replaced {hit}, miss={miss}")
    for r in go:
        print("  ", r)

def patch_font():
    env = UnityPy.load(os.path.join(ORIG, "sharedassets0.assets.orig"))
    sf = list(env.files.values())[0]
    ttf = open(FONT_ZH, "rb").read()
    for pid, obj in list(sf.objects.items()):
        if obj.type.name != "Font":
            continue
        t = obj.read_typetree()
        if t.get("m_Name") != "HighVoltage Rough":
            continue
        old = bytes(t["m_FontData"])
        t["m_FontData"] = list(ttf)
        obj.save_typetree(t)
        print(f"Font pid={pid} {t['m_Name']}: {len(old)}B -> {len(ttf)}B")
    data = sf.save()
    open(os.path.join(OUT, "sharedassets0.assets"), "wb").write(data)
    print("sharedassets0.assets saved", len(data), "B")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    patch_level4()
    patch_font()
