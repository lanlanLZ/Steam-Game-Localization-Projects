"""Subset a Traditional-Chinese TTF for the 35MM dialog characters, using fonttools."""
import json, os, sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(TOOLS, "fonttools_pkg"))

from fontTools.ttLib import TTFont, TTCollection
from fontTools import subset

NS_BLOCKS = r"__PROJECT_ROOT__\03_素材与数据\ns_analysis\ns_blocks.json"
OUT = r"__PROJECT_ROOT__\04_工具\cjk_subset.ttf"
SRC_TTC = r"__LOCAL_PATH__"

def collect_chars():
    chars = set()
    with open(NS_BLOCKS, encoding="utf-8") as f:
        blocks = json.load(f)
    for b in blocks:
        for ch in (b.get("zh") or ""):
            if ord(ch) > 0x2E7F:  # skip ASCII/symbols, they are added below
                chars.add(ch)
    # also include the epilepsy-warning style chars? keep the dialog set only for now
    return chars

def main():
    chars = collect_chars()
    print("unique CJK chars in NS zh:", len(chars))
    ascii_chars = {chr(c) for c in range(0x20, 0x7F)}
    punct = set("，。！？；：、·…—–‘’“”（）《》【】「」『』～￥％＋－×÷°\u00a0\u3000")
    all_chars = chars | ascii_chars | punct
    print("total chars to include:", len(all_chars))

    ttc = TTCollection(SRC_TTC, lazy=True)
    print("TTC fonts:", len(ttc.fonts), [f["name"].getDebugName(1) for f in ttc.fonts])
    font = ttc.fonts[0]
    print("using:", font["name"].getDebugName(1), "glyphs:", len(font.getGlyphOrder()))

    # check coverage
    cmap = font.getBestCmap()
    missing = [c for c in chars if ord(c) not in cmap]
    print("missing CJK chars:", len(missing), "".join(missing[:40]))

    opts = subset.Options()
    opts.name_IDs = ["*"]
    opts.name_legacy = True
    opts.name_languages = ["*"]
    opts.layout_features = ["*"]
    opts.notdef_outline = True
    opts.recalc_bounds = True
    opts.drop_tables = []
    opts.passthrough_tables = False

    sub = subset.Subsetter(options=opts)
    sub.populate(unicodes={ord(c) for c in all_chars})
    sub.subset(font)
    font.save(OUT)
    sz = os.path.getsize(OUT)
    print("saved:", OUT, sz, "bytes")
    chk = TTFont(OUT)
    cm = chk.getBestCmap()
    miss2 = [c for c in chars if ord(c) not in cm]
    print("re-verify: glyphs=%d missing=%d" % (len(chk.getGlyphOrder()), len(miss2)))
    print("tables:", sorted(chk.keys()))

if __name__ == "__main__":
    main()
