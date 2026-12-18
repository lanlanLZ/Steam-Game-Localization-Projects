# -*- coding: utf-8 -*-
"""把思源黑体中需要的汉字合并进游戏原字体（HighVoltage Rough），保持拉丁字形不变。
用法: python merge_font.py <base.ttf> <cjk.ttf> <chars_file.txt> <out.ttf>
"""
import sys, os
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\fonttools_pkg")
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.merge import Merger
from fontTools.merge.options import Options as MergeOptions

def main(base_path, cjk_path, chars_path, out_path):
    chars = open(chars_path, encoding="utf-8").read()
    chars = "".join(sorted({c for c in chars if ord(c) > 0x2000}))  # 只留 CJK/标点，去掉 ASCII 空白
    print("chars:", len(chars), chars[:40])

    cjk = TTFont(cjk_path, lazy=False)
    # 1) 子集化：只保留需要的字，去掉布局表（合并时更干净）
    opts = subset.Options()
    opts.layout_features = []
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    opts.recalc_bounds = True
    opts.drop_tables += ["BASE", "STAT", "vhea", "vmtx", "VORG"]
    sub = subset.Subsetter(options=opts)
    sub.populate(text=chars)
    sub.subset(cjk)
    print("subset glyphs:", len(cjk.getGlyphOrder()), "upem:", cjk["head"].unitsPerEm)

    # 2) 缩放 upem 到基字体
    base = TTFont(base_path, lazy=False)
    target = base["head"].unitsPerEm
    if cjk["head"].unitsPerEm != target:
        scale_upem(cjk, target)
        print("scaled upem ->", cjk["head"].unitsPerEm)

    # 3) 合并
    tmp_cjk = out_path + ".cjk.ttf"
    cjk.save(tmp_cjk)
    mo = MergeOptions()
    tags = ["DSIG", "JSTF", "PCLT", "kern", "cvt ", "fpgm", "prep", "gasp", "VDMX"]
    mo.drop_tables = list(dict.fromkeys(list(mo.drop_tables) + tags))
    merged = Merger(mo).merge([base_path, tmp_cjk])
    merged["head"].unitsPerEm = target
    merged.save(out_path)
    os.remove(tmp_cjk)

    # 4) 自检
    chk = TTFont(out_path, lazy=True)
    cm = chk.getBestCmap()
    missing = [c for c in chars if ord(c) not in cm]
    print("merged upem:", chk["head"].unitsPerEm, "glyphs:", len(chk.getGlyphOrder()), "size:", os.path.getsize(out_path))
    print("missing:", "".join(missing) if missing else "none")
    return 0 if not missing else 2

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
