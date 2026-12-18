# -*- coding: utf-8 -*-
"""Final punctuation normalizer for translated entries.

Rules (mechanical only, never rewrites wording):
 1. ASCII ellipsis "..." -> "……"
 2. Ellipsis runs -> exactly "……" (two chars)
 3. ASCII dash runs "--" and single em dash "—" -> "——"
 4. ASCII punctuation (, . ; : ! ? ( ) " ') directly adjacent to a CJK char
    becomes the full-width equivalent.
 5. Spaces between two CJK chars are removed.
 6. Trailing/leading spaces trimmed.

Usage: python punct_final.py [--apply]
Writes data/punct_final_report.txt
"""
import io, json, os, re, sys

BASE = r"__WORKSPACE__/talesofmaana_cn"
TAG_RE = re.compile(r"\{[^{}]*\}")
INTERP_RE = re.compile(r"\[[^\[\]]*\]")
CJK = r"[\u3400-\u4dbf\u4e00-\u9fff]"
ASCII_TO_FULL = {
    ",": "，", ".": "。", ";": "；", ":": "：", "!": "！", "?": "？",
    "(": "（", ")": "）", '"': "“", "'": "‘",
}
stats = {}


def bump(k, n=1):
    stats[k] = stats.get(k, 0) + n


def fix_zh(s):
    orig = s
    # 1/2 ellipsis
    n = len(re.findall(r"\.\.\.", s))
    if n:
        s = re.sub(r"\.{3,}", "……", s)
        bump("ascii-ellipsis", n)
    if "…" in s:
        new = re.sub(r"…+", "……", s)
        if new != s:
            bump("ellipsis-run")
            s = new
    # 3 dash
    if "--" in s:
        s = re.sub(r"-{2,}", "——", s)
        bump("ascii-dash")
    if "—" in s:
        new = re.sub(r"—+", "——", s)
        if new != s:
            bump("em-dash-run")
            s = new
    # 4 half-width punctuation adjacent to CJK
    out = []
    for idx, ch in enumerate(s):
        if ch in ASCII_TO_FULL:
            prev = s[idx - 1] if idx > 0 else ""
            nxt = s[idx + 1] if idx + 1 < len(s) else ""
            if re.match(CJK, prev or "") or re.match(CJK, nxt or ""):
                out.append(ASCII_TO_FULL[ch])
                bump("halfwidth-" + ch)
                continue
        out.append(ch)
    s = "".join(out)
    # 5 CJK space CJK
    new = re.sub(r"(?<=%s) +(?=%s)" % (CJK, CJK), "", s)
    if new != s:
        bump("cjk-space")
        s = new
    # 6 outer spaces (never strip newlines: some strings keep trailing \n)
    if s != s.strip(" \t"):
        bump("outer-space")
        s = s.strip(" \t")
    return s


def main():
    apply_mode = "--apply" in sys.argv
    report = []
    changed_total = 0
    for name in sorted(os.listdir(os.path.join(BASE, "data", "translations"))):
        if not name.endswith(".json"):
            continue
        p = os.path.join(BASE, "data", "translations", name)
        with io.open(p, encoding="utf-8") as f:
            data = json.load(f)
        changed = 0
        samples = []
        for e in data["entries"]:
            before = e["zh"]
            after = fix_zh(before)
            if after != before:
                changed += 1
                changed_total += 1
                if len(samples) < 5:
                    samples.append("%s: %s -> %s" % (e["i"], before[:80], after[:80]))
                e["zh"] = after
        if changed:
            report.append("[%s] changed=%d" % (name, changed))
            report.extend("   " + x for x in samples)
            if apply_mode:
                with io.open(p, "w", encoding="utf-8", newline="\n") as f:
                    json.dump(data, f, ensure_ascii=False, indent=1)
                    f.write("\n")
    report.append("total entries changed=%d (apply=%s)" % (changed_total, apply_mode))
    report.append("rule stats: " + json.dumps(stats, ensure_ascii=False, sort_keys=True))
    out = os.path.join(BASE, "data", "punct_final_report.txt")
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
