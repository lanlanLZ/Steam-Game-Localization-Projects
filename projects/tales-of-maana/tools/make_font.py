# -*- coding: utf-8 -*-
"""生成补丁字体：从 Noto Sans SC 静态字重实例化文件中裁剪出本游戏用到的字符子集。

来源（Scheherazade 汉化项目已验证的 OFL 字体，由 Windows 自带 NotoSansSC-VF.ttf 固定字重得到）:
  __WORKSPACE__/scheherazade_cn/data/fonts/cn_w500.ttf  Regular/Medium
  __WORKSPACE__/scheherazade_cn/data/fonts/cn_w700.ttf  Bold

裁剪字符集 = 最终中文译文全部字符 + 游戏内所有英文/数字/常用标点 + 旧版中文文本字符（保险）
输出:
  patch/game/fonts/NotoSansSC-Lucy-Regular.ttf
  patch/game/fonts/NotoSansSC-Lucy-Bold.ttf
用法: python tools/make_font.py
依赖: fontTools（复用 scheherazade_cn/tools/pylib）
"""
import io
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r"__WORKSPACE__\scheherazade_cn\tools\pylib")
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.subset import Subsetter, Options  # noqa: E402

SRC = {
    "regular": r"__WORKSPACE__\scheherazade_cn\data\fonts\cn_w500.ttf",
    "bold": r"__WORKSPACE__\scheherazade_cn\data\fonts\cn_w700.ttf",
}
OUTDIR = os.path.join(BASE, "patch", "game", "fonts")
NAME = {"regular": "NotoSansSC-Lucy-Regular.ttf", "bold": "NotoSansSC-Lucy-Bold.ttf"}

EXTRA = (
    u"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    u" .,:;!?'\"()[]{}<>+-*/=%&#@$^~_|\\`"
    u"，。、；：？！…—－“”‘’（）《》〈〉【】「」『』·～￥"
    u"©®™°±×÷→←↑↓♪★☆♥♦♣♠■□●○◆◇"
)


def load(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    text = set(EXTRA)  # 韩文「한국어」由游戏自带 GowunDodum 显示，见 zz_cn_font.rpy
    for name, p in (
        ("final_dialogue.json", os.path.join(BASE, "data", "final_dialogue.json")),
        ("final_dialogue_marked.json", os.path.join(BASE, "data", "final_dialogue_marked.json")),
        ("final_strings.json", os.path.join(BASE, "data", "final_strings.json")),
        ("zh_blocks.json", os.path.join(BASE, "data", "zh_blocks.json")),
    ):
        if not os.path.exists(p):
            print("跳过不存在的", name)
            continue
        data = load(p)
        if isinstance(data, dict):
            vals = data.values()
        else:
            # zh_blocks 只取 common.rpy：该文件保留游戏原译文，其余 old 文本已被替换
            vals = [r.get("zh") for r in data if r.get("file") == "common.rpy"]
        for v in vals:
            if isinstance(v, str):
                text.update(v)
    text = set(c for c in text if ord(c) >= 32)
    # 数字全角、常见全角标点、旧文本里的少见字都由 zh_blocks 覆盖；再补 GB2312 一级字保底
    # （保证玩家起名/存档名等游戏内输入也能显示）
    for b1 in range(0xB0, 0xD8):
        for b2 in range(0xA1, 0xFF):
            try:
                ch = bytes([b1, b2]).decode("gb2312")
            except Exception:
                continue
            text.add(ch)
    text.discard(u"\ufffd")
    # 引擎 UI 用的 common.rpy 也随补丁分发，其字符集一并纳入（含我们修正过的全角标点）
    cm_path = os.path.join(BASE, "patch", "game", "tl", "zh", "common.rpy")
    if os.path.exists(cm_path):
        with io.open(cm_path, encoding="utf-8-sig") as f:
            text.update(ch for ch in f.read() if ord(ch) >= 32)
    print("字符集大小: %d" % len(text))
    chars = u"".join(sorted(text))

    if not os.path.isdir(OUTDIR):
        os.makedirs(OUTDIR)
    for weight, src in SRC.items():
        font = TTFont(src)
        cmap = font.getBestCmap()
        missing = [c for c in chars if ord(c) not in cmap]
        if missing:
            md = os.path.join(BASE, "data", "font_missing_%s.txt" % weight)
            with io.open(md, "w", encoding="utf-8") as f:
                f.write(u"\n".join(u"%s U+%04X" % (c, ord(c)) for c in missing))
            print("[%s] 字体缺字 %d 个 -> %s" % (weight, len(missing), md))
            print("     U+: " + " ".join("U+%04X" % ord(c) for c in missing[:30]))
        opts = Options()
        opts.name_IDs = ["*"]          # 保留 name 表（含版权与 OFL 许可声明）
        opts.name_languages = ["*"]
        opts.layout_features = ["*"]
        opts.notdef_outline = True
        opts.recalc_bounds = True
        opts.drop_tables = []
        sub = Subsetter(options=opts)
        sub.populate(text=chars)
        sub.subset(font)
        dst = os.path.join(OUTDIR, NAME[weight])
        font.save(dst)
        font.close()
        print("[%s] %s -> %s  (%d 字节)"
              % (weight, os.path.basename(src), NAME[weight], os.path.getsize(dst)))
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
