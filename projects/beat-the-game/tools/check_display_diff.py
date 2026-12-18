# -*- coding: utf-8 -*-
"""漏译审计：把 level4 里所有「FSM 显示串」（'FSM' 标记 +76）与翻译表对账，
输出仍然纯英文、且看起来像自然语言的候选。

用法：python check_display_diff.py [--game 路径]
"""
import io
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = r"__STEAM_DIR__\steamapps\common\Beat The Game\beat_Data"
TSV = os.path.join(ROOT, "03_译表", "正式", "zh_ui_map.tsv")
MARK = b"\x03\x00\x00\x00FSM"

# 土耳其语专用字母：出现即视为 TR 文本（游戏自带第二语言，原样保留）
TR_LETTERS = set("ıİşŞğĞüÜöÖçÇ")
# 场景对象名 / 动画片段名 / 状态名：不是玩家可见文本
IGNORE = {
    "Bob", "Player", "Roboball", "Combo", "Generator", "Menu", "Idle", "Walk",
    "Start", "Fire", "Recording", "Entered", "Carbondioxide", "Take 001",
    "UGUI / ON CLICK", "click", "entered", "exited", "plan", "start",
    "startcamerazoomout", "startfadein", "wakeupbeginning", "Yosun Yusuf",
    "zombi veysel",
    # 土耳其语对照文本（游戏内置 TR，原样保留）
    "Ayarlar", "Balon", "Bayilma", "Disket", "Ingilizce", "Kaset", "Kristal",
    "Merdiven", "Motorsiklet", "Ses kablosu", "BU SEFER OLMADI!!!",
}


def read_str(raw, p):
    if p + 4 > len(raw):
        return None
    n = struct.unpack_from("<i", raw, p)[0]
    if not (0 <= n <= 300) or p + 4 + n > len(raw):
        return None
    b = raw[p + 4:p + 4 + n]
    if any(c < 9 or (13 < c < 32) for c in b):
        return None
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return None


def natural(s):
    """像玩家可见自然语言（排除标识符/资源名）"""
    if not re.fullmatch(r"[\x20-\x7e]{3,90}", s):
        return False
    if not re.search(r"[aeiouAEIOU]", s):
        return False
    if re.fullmatch(r"[A-Za-z]+", s):
        return s[1:].islower()          # Whip / Balloon 这类单词
    if " " in s and not re.search(r"[a-z][A-Z]", s):
        return True                     # 短语（排除 camelCase）
    return False


def main():
    game = GAME
    if "--game" in sys.argv:
        game = sys.argv[sys.argv.index("--game") + 1]
    raw = open(os.path.join(game, "level4"), "rb").read()
    disp = set()
    i = 0
    while True:
        i = raw.find(MARK, i)
        if i < 0:
            break
        s = read_str(raw, i + 76)
        if s:
            disp.add(s)
        i += 1
    tsv = set()
    for line in io.open(TSV, encoding="utf-8"):
        if "\t" in line:
            tsv.add(line.split("\t", 1)[0])
    def skip(s):
        if s in IGNORE:
            return True
        if any(ch in TR_LETTERS for ch in s):
            return True
        # 土耳其语常见词尾/词（无特殊字母但明显是 TR 的短句）
        return bool(re.search(r"\b(bir|için|gerek|bulman|buldun|dinleyerek|olunca|kapagi|kapağı|yok|değil|text)\b", s, re.I))

    left = sorted(s for s in disp if s not in tsv and natural(s) and not skip(s))
    print(f"display strings: {len(disp)}  not in tsv: {len(disp - tsv)}  EN candidates: {len(left)}")
    for s in left:
        print("  ", repr(s))
    return 0 if not left else 1


if __name__ == "__main__":
    sys.exit(main())
