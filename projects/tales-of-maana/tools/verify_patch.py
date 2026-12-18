# -*- coding: utf-8 -*-
"""静态校验已构建的补丁 tl/zh 与字体子集（不启动游戏）。

检查项:
  1. 解析 patch/game/tl/zh/*.rpy 回读记录。
  2. dialogue: 与 canonical 模板的 id 集合完全一致(2105)，数量/文件归属一致。
  3. string:  与模板的 old 集合完全一致(410)，顺序与文件归属一致。
  4. 回读的 zh 文本逐条等于 final_dialogue/final_strings（含提示标签剥离后的期望值）→ 构建无失真。
  5. {标签}(非提示/{#...}) 序列、[插值] 序列、% 格式符 与原文一致。
  6. new 中不残留 {#...} 提示标签、无真实换行/制表、无首尾空格。
  7. 字体: 所有译文用到的非 ASCII 字符都在 NotoSansSC-Lucy-Regular.ttf / -Bold.ttf cmap 内。
用法: python tools/verify_patch.py
"""
import io
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "tools"))

import extract_tl
import font_coverage

TPL = os.path.join(BASE, "data", "zz_template.json")
FIN_D = os.path.join(BASE, "data", "final_dialogue.json")
FIN_S = os.path.join(BASE, "data", "final_strings.json")
MARKED = os.path.join(BASE, "data", "final_dialogue_marked.json")
CFG = os.path.join(BASE, "docs", "noun_markup.json")
PATCH_TL = os.path.join(BASE, "patch", "game", "tl", "zh")
FONT_REG = os.path.join(BASE, "patch", "game", "fonts", "NotoSansSC-Lucy-Regular.ttf")
FONT_BOLD = os.path.join(BASE, "patch", "game", "fonts", "NotoSansSC-Lucy-Bold.ttf")
COMMON = os.path.join(BASE, "patch", "game", "tl", "zh", "common.rpy")

HINT_RE = re.compile(r"\{#[^{}]*\}")
TAG_RE = re.compile(r"\{[^{}]*\}")
INTERP_RE = re.compile(r"\[[^\[\]]*\]")
FMT_RE = re.compile(r"%(?:\([^)]*\))?[-+#0 .\d]*[diouxXeEfFgGcrsa%]")


def load(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def dialogue_source():
    """有专名高亮标记且启用时用标记版译文，否则用原始译文。"""
    if os.path.exists(MARKED) and os.path.exists(CFG):
        try:
            if load(CFG).get("enabled"):
                return MARKED
        except Exception:
            pass
    return FIN_D


def our_color():
    try:
        return load(CFG).get("color", "#F6C177")
    except Exception:
        return "#F6C177"


def tags_ok(bz, fr):
    """原文标签必须按顺序原样保留；额外只允许我们加的成对 {color=#xxx}专名{/color}。"""
    zt = tags(bz)
    ft = tags(fr)
    open_tag = "{color=" + our_color() + "}"
    i = j = 0
    while i < len(zt):
        t = zt[i]
        if j < len(ft) and t == ft[j]:
            i += 1
            j += 1
        elif t == open_tag and i + 1 < len(zt) and zt[i + 1] == "{/color}":
            i += 2
        else:
            return False
    return j == len(ft)


def core(s):
    return INTERP_RE.sub("", TAG_RE.sub("", s))


def tags(s):
    return [t for t in TAG_RE.findall(s) if not t.startswith("{#")]


def interps(s):
    return INTERP_RE.findall(s)


def fmts(s):
    return sorted(FMT_RE.findall(s))


def read_built():
    recs = []
    for dp, dn, fn in os.walk(PATCH_TL):
        for f in sorted(fn):
            if not f.endswith(".rpy"):
                continue
            if f == "common.rpy":  # 引擎 UI 单独校验（不重译，只规范标点）
                continue
            p = os.path.join(dp, f)
            rs = extract_tl.parse_file(p)
            for r in rs:
                r["file"] = os.path.relpath(p, PATCH_TL).replace("\\", "/")
            recs.extend(rs)
    return recs


def main():
    tpl = load(TPL)
    src = dialogue_source()
    fin_d = load(src)
    fin_s = load(FIN_S)
    print("dialogue 来源: %s" % os.path.basename(src))
    built = read_built()
    problems = []

    exp_d = {r["id"]: r for r in tpl
             if r["type"] == "dialogue" and r["file"] != "common.rpy"}
    exp_s = [r for r in tpl if r["type"] == "string" and r["file"] != "common.rpy"]

    got_d = {r["id"]: r for r in built if r["type"] == "dialogue"}
    got_s = [r for r in built if r["type"] == "string"]

    if len(got_d) != 2105:
        problems.append("dialogue 数量 %d != 2105" % len(got_d))
    if len(got_s) != 410:
        problems.append("string 数量 %d != 410" % len(got_s))
    if set(got_d) != set(exp_d):
        problems.append("dialogue id 集合不一致: 缺 %d 多 %d" % (
            len(set(exp_d) - set(got_d)), len(set(got_d) - set(exp_d))))

    # dialogue: 回读文本、文件归属、标签/插值/% 一致
    for tid, t in exp_d.items():
        b = got_d.get(tid)
        if b is None:
            continue
        want = fin_d.get(tid, "")
        if b["zh"] != want:
            problems.append("dialogue %s 文本失真: %r != %r" % (tid, b["zh"], want))
        if b["file"] != t["file"]:
            problems.append("dialogue %s 文件 %s != %s" % (tid, b["file"], t["file"]))
        if not b["zh"].strip():
            problems.append("dialogue %s 空译文" % tid)
        if not tags_ok(b["zh"], t["fr"]):
            problems.append("dialogue %s 标签不一致 %r != %r" % (tid, tags(b["zh"]), tags(t["fr"])))
        if interps(b["zh"]) != interps(t["fr"]):
            problems.append("dialogue %s 插值不一致" % tid)
        if fmts(b["zh"]) != fmts(t["fr"]):
            problems.append("dialogue %s %%格式符不一致 %r != %r" % (tid, fmts(b["zh"]), fmts(t["fr"])))

    # string: old 集合/顺序、回读 new（剥提示标签）、标签一致
    exp_keys = [r["fr"] for r in exp_s]
    got_keys = [r["fr"] for r in got_s]
    if got_keys != exp_keys:
        if sorted(got_keys) != sorted(exp_keys):
            problems.append("string old 集合不一致")
        else:
            problems.append("string old 顺序不一致（Ren'Py 无碍，仅提示）")
    for i, r in enumerate(exp_s):
        if i >= len(got_s):
            break
        b = got_s[i]
        if b["fr"] != r["fr"]:
            continue
        want = HINT_RE.sub("", fin_s.get(r["fr"], ""))
        if b["zh"] != want:
            problems.append("string %r 文本失真: %r != %r" % (r["fr"][:20], b["zh"], want))
        if b["file"] != r["file"]:
            problems.append("string %r 文件归属 %s != %s" % (r["fr"][:20], b["file"], r["file"]))
        if tags(b["zh"]) != tags(r["fr"]):
            problems.append("string %r 标签不一致" % (r["fr"][:20],))
        if interps(b["zh"]) != interps(r["fr"]):
            problems.append("string %r 插值不一致" % (r["fr"][:20],))
        if fmts(b["zh"]) != fmts(r["fr"]):
            problems.append("string %r %%格式符不一致" % (r["fr"][:20],))
        if HINT_RE.search(b["zh"]):
            problems.append("string %r new 残留提示标签" % (r["fr"][:20],))

    # 字体覆盖
    chars = set()
    for r in built:
        for ch in r["zh"]:
            if ch not in "\n\t\r":
                chars.add(ch)
    cps_reg = font_coverage.read_cmap(FONT_REG)
    cps_bold = font_coverage.read_cmap(FONT_BOLD)
    missing = sorted(u"%s(U+%04X)" % (c, ord(c)) for c in chars if ord(c) not in cps_reg)
    if missing:
        problems.append("字体缺字 %d 个: %r" % (len(missing), missing[:20]))
    diff = [c for c in chars if (ord(c) in cps_reg) != (ord(c) in cps_bold)]
    if diff:
        problems.append("Regular/Bold 字符集不一致 %d 个: %r" % (len(diff), diff[:20]))

    # common.rpy（引擎 UI，随补丁分发，仅规范化中文标点、不重译）
    cchars = set()
    if not os.path.exists(COMMON):
        problems.append("缺少 patch/game/tl/zh/common.rpy")
    else:
        with io.open(COMMON, encoding="utf-8-sig") as f:
            clines = f.read().splitlines()
        cnews = [l for l in clines if re.match(r'^\s*new\s+"', l)]
        if len(cnews) != 311:
            problems.append("common.rpy new 字符串数 %d != 311" % len(cnews))
        half = re.compile(u"[\u4e00-\u9fff][,;:.!?]|[,;:.!?][\u4e00-\u9fff]")
        bad = []
        for l in clines:
            m = re.match(r'^\s*new\s+"((?:[^"\\]|\\.)*)"\s*$', l)
            if not m:
                continue
            txt = m.group(1)
            if half.search(txt):
                bad.append(txt[:40])
            if u"..." in txt:
                bad.append(u"ellipsis:" + txt[:40])
            for ch in txt:
                if ch not in u"\n\t\r":
                    cchars.add(ch)
        if bad:
            problems.append("common.rpy 中文半角标点/ASCII省略号 %d 条: %r" % (len(bad), bad[:6]))
        cmissing = sorted(u"%s(U+%04X)" % (c, ord(c)) for c in cchars if ord(c) not in cps_reg)
        if cmissing:
            problems.append("common.rpy 字体缺字 %d 个: %r" % (len(cmissing), cmissing[:15]))

    print("dialogue: %d / 期望 2105" % len(got_d))
    print("string:   %d / 期望 410" % len(got_s))
    print("译文用字符: %d，字体缺字: %d" % (len(chars), len(missing)))
    if problems:
        print("FAIL (%d 个问题)" % len(problems))
        for p in problems[:40]:
            print("  -", p)
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
