# -*- coding: utf-8 -*-
"""按 canonical zz 模板重建 tl/zh 的 .rpy 文件（使用最终译文）。

输入:
  data/zz_template.json     # canonical 模板（type/file/line/id/speaker/fr）
  data/final_dialogue.json  # {id: zh}
  data/final_strings.json   # {old_fr: zh}
输出:
  patch/game/tl/zh/<file>.rpy  （common.rpy 不重建，沿用游戏原文件）
用法: python tools/build_zh.py [--out DIR] [--date "2026-11-10 00:00"]
"""
import io
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(BASE, "data", "zz_template.json")
FIN_D = os.path.join(BASE, "data", "final_dialogue.json")
FIN_S = os.path.join(BASE, "data", "final_strings.json")
MARKED = os.path.join(BASE, "data", "final_dialogue_marked.json")
CFG = os.path.join(BASE, "docs", "noun_markup.json")


def dialogue_source():
    """有专名高亮标记且启用时用标记版译文，否则用原始译文。"""
    if os.path.exists(MARKED) and os.path.exists(CFG):
        try:
            if load(CFG).get("enabled"):
                return MARKED
        except Exception:
            pass
    return FIN_D

BOM = u"\ufeff"

# Ren'Py 的 {#...} 是给译者的提示标签，只出现在 old 原文里；new 译文必须去掉，
# 否则游戏界面会显示像「{#auto_page}自」这样的字面文本。
HINT_RE = re.compile(r"\{#[^{}]*\}")


def load(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def rq(s):
    """Ren'Py 双引号字符串转义：反斜杠、引号、真实换行/回车/制表符。"""
    s = s.replace("\\", "\\\\").replace('"', '\\"')
    s = s.replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return s


def main():
    out = os.path.join(BASE, "patch", "game", "tl", "zh")
    date = "2026-11-10 00:00"
    args = sys.argv[1:]
    if "--out" in args:
        out = args[args.index("--out") + 1]
    if "--date" in args:
        date = args[args.index("--date") + 1]

    tpl = load(TPL)
    src = dialogue_source()
    fin_d = load(src)
    fin_s = load(FIN_S)
    print("dialogue 来源: %s" % os.path.basename(src))

    files = []          # [(file, [records])] 保持模板顺序
    index = {}
    for r in tpl:
        f = r["file"]
        if f not in index:
            index[f] = len(files)
            files.append((f, []))
        files[index[f]][1].append(r)

    made = 0
    miss_d = sorted(set(r["id"] for r in tpl
                        if r["type"] == "dialogue" and r["file"] != "common.rpy") - set(fin_d))
    miss_s = sorted(set(r["fr"] for r in tpl
                        if r["type"] == "string" and r["file"] != "common.rpy") - set(fin_s))
    # common.rpy 由游戏原文件提供，不参与重建
    miss_d = [i for i in miss_d if i]
    if miss_d or miss_s:
        print("缺 dialogue 译文 %d 条: %s" % (len(miss_d), miss_d[:5]))
        print("缺 string 译文 %d 条: %s" % (len(miss_s), [m[:30] for m in miss_s[:5]]))
        print("FAIL (先补全再构建)")
        return 1

    for fname, recs in files:
        if fname == "common.rpy":
            continue
        lines = [BOM + u"# TODO: Translation updated at " + date, u""]
        dialogues = [r for r in recs if r["type"] == "dialogue"]
        strs = [r for r in recs if r["type"] == "string"]
        for r in dialogues:
            zh = fin_d[r["id"]]
            spk = r.get("speaker") or ""
            prefix = (spk + " ") if spk and spk not in ("NARR", "narrator") else ""
            lines.append(u"# game/%s:%s" % (fname, r.get("line") or 0))
            lines.append(u"translate zh %s:" % r["id"])
            lines.append(u"")
            lines.append(u'    # "%s"' % rq(r["fr"]))
            lines.append(u'    %s"%s"' % (prefix, rq(zh)))
            lines.append(u"")
        if strs:
            lines.append(u"translate zh strings:")
            lines.append(u"")
            for r in strs:
                zh = fin_s[r["fr"]]
                zh = HINT_RE.sub(u"", zh)
                lines.append(u"    # game/%s:%s" % (fname, r.get("line") or 0))
                lines.append(u'    old "%s"' % rq(r["fr"]))
                lines.append(u'    new "%s"' % rq(zh))
                lines.append(u"")
        dst = os.path.join(out, fname)
        d = os.path.dirname(dst)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        txt = u"\n".join(lines).rstrip(u"\n") + u"\n"
        with io.open(dst, "w", encoding="utf-8", newline="\n") as f:
            f.write(txt)
        made += 1
    print("写出 %d 个 tl/zh 文件到 %s" % (made, os.path.relpath(out, BASE)))
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
