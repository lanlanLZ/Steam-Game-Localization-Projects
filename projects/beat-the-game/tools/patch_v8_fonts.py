# -*- coding: utf-8 -*-
"""v8：只补字体。把最新 zh_ui_map.tsv 里所有汉字增量合并进当前已安装的字体，
输出 04_发布/v8/beat_Data/{resources.assets, sharedassets0.assets}"""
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
OUT = ROOT + r"\04_发布\v8\beat_Data"
TSV = ROOT + r"\03_译表\正式\zh_ui_map.tsv"
CJK_SRC = r"__TOOLS_DIR__\字体\01_思源黑体\SourceHanSansSC-Regular.ttf"


def all_chars():
    chars = set()
    with io.open(TSV, encoding="utf-8") as f:
        next(f, None)
        for line in f:
            if "\t" in line:
                chars |= {c for c in line.split("\t", 1)[1] if ord(c) > 0x2000}
    return "".join(sorted(chars))


def merge_cjk(base_bytes, chars, tag):
    base = TTFont(io.BytesIO(base_bytes), lazy=False)
    target = base["head"].unitsPerEm
    cm0 = base.getBestCmap()
    need = [c for c in chars if ord(c) not in cm0]
    if not need:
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


def main():
    os.makedirs(OUT, exist_ok=True)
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
