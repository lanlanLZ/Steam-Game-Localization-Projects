# -*- coding: utf-8 -*-
"""v5：只为「运行时翻译表」补字体字形——把 03_译表/正式/zh_ui_map.tsv 里所有汉字
增量合并进游戏里现有的全部动态字体（resources.assets 22 个 + sharedassets0 的 HighVoltage Rough）。
以当前已安装（v0.2/v4 合并过）的字体为基线，只补缺字。
"""
import os, sys, io, tempfile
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
OUT = ROOT + r"\04_发布\v5\beat_Data"
TSV = ROOT + r"\03_译表\正式\zh_ui_map.tsv"
CJK_SRC = r"__TOOLS_DIR__\字体\01_思源黑体\SourceHanSansSC-Regular.ttf"

def load_chars():
    chars = set()
    with io.open(TSV, encoding="utf-8") as f:
        next(f, None)
        for line in f:
            line = line.rstrip("\n")
            if "\t" not in line:
                continue
            zh = line.split("\t", 1)[1]
            chars |= {c for c in zh if ord(c) > 0x2000}
    return "".join(sorted(chars))

def merge_cjk(base_bytes, chars, tag):
    base = TTFont(io.BytesIO(base_bytes), lazy=False)
    target = base["head"].unitsPerEm
    cm0 = base.getBestCmap()
    need = [c for c in chars if ord(c) not in cm0]
    if not need:
        print(f"   {tag}: 已覆盖")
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
    print(f"   {tag}: upem {target} +{len(need)} -> {len(data)}B missing {len(missing)}")
    return data, missing

def main():
    os.makedirs(OUT, exist_ok=True)
    chars = load_chars()
    print("chars:", len(chars))
    # resources.assets
    env = UnityPy.load(GAME + r"\resources.assets")
    for o in list(env.objects):
        if o.type.name != "Font":
            continue
        t = o.read_typetree()
        data, _ = merge_cjk(bytes(t["m_FontData"]), chars, "res:" + str(t.get("m_Name")))
        t["m_FontData"] = list(data)
        o.save_typetree(t)
    sf = list(env.files.values())[0]
    open(OUT + r"\resources.assets", "wb").write(sf.save())
    print("resources ok", os.path.getsize(OUT + r"\resources.assets"))
    # sharedassets0.assets
    env2 = UnityPy.load(GAME + r"\sharedassets0.assets")
    for o in list(env2.objects):
        if o.type.name != "Font":
            continue
        t = o.read_typetree()
        data, _ = merge_cjk(bytes(t["m_FontData"]), chars, "sh0:" + str(t.get("m_Name")))
        t["m_FontData"] = list(data)
        o.save_typetree(t)
    sf2 = list(env2.files.values())[0]
    open(OUT + r"\sharedassets0.assets", "wb").write(sf2.save())
    print("sharedassets0 ok", os.path.getsize(OUT + r"\sharedassets0.assets"))

if __name__ == "__main__":
    main()
