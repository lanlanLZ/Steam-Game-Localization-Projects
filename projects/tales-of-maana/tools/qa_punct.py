# -*- coding: utf-8 -*-
"""全面自检：标点/字符/残留/专名用法扫描（输出 UTF-8 报告）。"""
import io, json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "data", "qa_punct_report.txt")

TAG_RE = re.compile(r"\{[^{}]*\}")
INTERP_RE = re.compile(r"\[[^\[\]]*\]")
FMT_RE = re.compile(r"%(?:\([^)]*\))?[-+#0 .\d]*[diouxXeEfFgGcrsa%]")

def load(p):
    return json.load(io.open(p, encoding="utf-8"))

def strip_markup(s):
    return FMT_RE.sub("", INTERP_RE.sub("", TAG_RE.sub("", s)))

def is_cjk(c):
    return "\u4e00" <= c <= "\u9fff"

ASCII_PUNCT = ",.?!:;"
PATTERNS = [
    ("半角逗号/句号/问号等紧邻汉字", re.compile(r"[\u4e00-\u9fff][,.?!:;]|[,.?!:;][\u4e00-\u9fff]")),
    ("ASCII 省略号 ...", re.compile(r"\.\.\.")),
    ("ASCII 破折号 --", re.compile(r"--")),
    ("半角双引号 \"", re.compile(r'"')),
    ("半角单引号 '", re.compile(r"'")),
    ("半角括号紧邻汉字", re.compile(r"[\u4e00-\u9fff][()]|[()][\u4e00-\u9fff]")),
    ("单个 …（应统一为 ……）", re.compile(r"(?<!…)…(?!…)")),
    ("四个及以上点/省略号", re.compile(r"…{3,}|。{2,}|，{2,}")),
    ("汉字间空格", re.compile(r"[\u4e00-\u9fff] [\u4e00-\u9fff]")),
    ("标点前空格", re.compile(r" [，。？！：；、…—“”]")),
    ("波折号 ~ 或 ～", re.compile(r"[~〜]")),
    ("全角空格 U+3000", re.compile(r"\u3000")),
    ("拉丁字母夹在汉字文本中", re.compile(r"[\u4e00-\u9fff][A-Za-z]{2,}|[A-Za-z]{2,}[\u4e00-\u9fff]")),
    ("法语重音字符", re.compile(r"[ÀÂÄÇÉÈÊËÎÏÔÖÙÛÜŸŒÆàâäçéèêëîïôöùûüÿœæ]")),
    ("重复标点 ？！", re.compile(r"[？！]{2,}")),
    ("开头标点", re.compile(r"^[，。、：；？！…]")),
    ("方括号/花括号残留", re.compile(r"[\[\]{}]")),
]

def main():
    fin_d = load(os.path.join(BASE, "data", "final_dialogue.json"))
    fin_s = load(os.path.join(BASE, "data", "final_strings.json"))
    items = []  # (kind, key, zh, fr)
    tpl = load(os.path.join(BASE, "data", "zz_template.json"))
    frd = {r["id"]: r["fr"] for r in tpl if r["type"] == "dialogue"}
    frs = {r["fr"]: r["fr"] for r in tpl if r["type"] == "string"}
    for k, v in fin_d.items():
        items.append(("dialogue", k, v, frd.get(k, "")))
    for k, v in fin_s.items():
        items.append(("string", k, v, frs.get(k, "")))

    lines = []
    lines.append("总条目: %d (dialogue %d, string %d)" % (len(items), len(fin_d), len(fin_s)))
    lines.append("")
    totals = {}
    samples = {}
    for kind, key, zh, fr in items:
        core = strip_markup(zh)
        for name, pat in PATTERNS:
            m = pat.search(core)
            if m:
                totals[name] = totals.get(name, 0) + 1
                if len(samples.get(name, [])) < 12:
                    samples.setdefault(name, []).append((kind, key, zh))
    for name, pat in PATTERNS:
        c = totals.get(name, 0)
        lines.append("[%s] %d 条" % (name, c))
        for kind, key, zh in samples.get(name, [])[:8]:
            lines.append("    %s %s: %s" % (kind, key, zh[:100]))
        lines.append("")
    io.open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print("written", OUT)

if __name__ == "__main__":
    main()
