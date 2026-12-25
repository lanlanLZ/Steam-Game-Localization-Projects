#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""从霞鹜文楷重建 shared/wenkai_glyphs.py（项目展示页与概览图使用的字形子集）。

用法：
    set LXGW_FONT=<字体路径>/LXGWWenKai-Regular.ttf
    python shared/build_wenkai_glyphs.py

需要增加用到的汉字时，把字追加到下面的 CHARS 后重新运行。
"""
from __future__ import annotations

import io
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from glyph_extract import Font, contours_to_path  # noqa: E402


FONT = (
    os.environ.get("LXGW_FONT")
    or os.environ.get("WENKAI_FONT")
    or os.environ.get("WENKAI_TTF")
    or ""
)
OUT = HERE / "wenkai_glyphs.py"

# 展示页与概览图会出现的字符：ASCII 可打印字符 + 当前页面用到的中文与标点。
NON_ASCII = (
    "·—‘’“”…、。下不个于仅份但作依保做儿公分到包化发只可合和品在坑墨备复多大存完工已布库建开录往"
    "总成手据摊数整文新暂更未本来案档概汉现的看程笔纸翻能脚自表要览计记证译账赖踩载达还这部都重需"
    "％（），／：；"
)
CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + NON_ASCII


def advances(font: Font) -> list[int]:
    hhea = font.tab["hhea"][0]
    n = int.from_bytes(font.b[hhea + 34:hhea + 36], "big")
    hmtx = font.tab["hmtx"][0]
    return [int.from_bytes(font.b[hmtx + i * 4:hmtx + i * 4 + 2], "big") for i in range(n)]


def main() -> int:
    if not FONT or not os.path.isfile(FONT):
        sys.exit("找不到霞鹜文楷字体，请设置 LXGW_FONT、WENKAI_FONT 或 WENKAI_TTF 指向字体文件")
    font = Font(FONT)
    adv = advances(font)
    table: dict[str, tuple[str, int]] = {}
    seen: set[str] = set()
    for ch in CHARS:
        if ch in seen:
            continue
        gid = font.map.get(ord(ch))
        if not gid:
            continue
        contours = font.glyph_contours(gid)
        scale = 1000.0 / font.upem
        path = contours_to_path(contours, scale=scale, oy=0.0) if contours else ""
        raw_advance = adv[min(gid, len(adv) - 1)] if adv else None
        advance = int(round(raw_advance * scale)) if raw_advance is not None else 500
        table[ch] = (path, advance)
        seen.add(ch)

    buf = io.StringIO()
    buf.write("# -*- coding: utf-8 -*-\n")
    buf.write('"""自动生成，勿手改：霞鹜文楷（SIL OFL 1.1）单字轮廓 + 字宽，1000 单位 em，基线 y=0（y 轴已翻转）。\n\n')
    buf.write('由 shared/build_wenkai_glyphs.py + shared/glyph_extract.py 从 LXGWWenKai-Regular.ttf 提取，\n')
    buf.write('覆盖工程库概览图与图标用到的字符。\n"""\n\n')
    buf.write("from __future__ import annotations\n\n")
    buf.write("GLYPHS = {\n")
    for ch in sorted(table):
        path, advance = table[ch]
        buf.write("    %r: (%r, %d),\n" % (ch, path, advance))
    buf.write("}\n")
    OUT.write_text(buf.getvalue(), encoding="utf-8", newline="\n")
    print(f"wrote {OUT} chars={len(table)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
