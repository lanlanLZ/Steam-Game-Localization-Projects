"""Audit the paired en/zh strings and emit:
  audit_report.csv        - one row per problem
  glossary_candidates.csv - short term-like pairs
  audit_summary.txt       - counts by category
"""
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"__WORKSPACE__\vermintide2_cn")
CJK = re.compile(r"[\u4e00-\u9fff]")
NUM = re.compile(r"\d+(?:[.,]\d+)?")
# a conversion specifier, optionally followed by a literal percent sign
FMT = re.compile(r"%%|%[-+0#]*\d*(?:\.\d+)?[diouxXeEfgGscq]")
ASCII_WORD = re.compile(r"[A-Za-z]{3,}")


def load():
    with (ROOT / "en_zh.csv").open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def fmt_tokens(s):
    """Format tokens in order; literal %% is kept as its own token."""
    out = []
    for m in FMT.finditer(s):
        t = m.group(0)
        out.append("%" if t == "%%" else t[-1])
    return out


def main():
    rows = [r for r in load() if r.get("conf", "high") == "high"]
    report = []

    def add(cat, sev, r, detail=""):
        report.append({"category": cat, "severity": sev,
                       "en": r["en"], "zh": r["zh"], "detail": detail})

    for r in rows:
        en, zh = r["en"], r["zh"]
        en_nums, zh_nums = sorted(NUM.findall(en)), sorted(NUM.findall(zh))
        if en_nums != zh_nums:
            add("number_mismatch", "high", r, f"en={en_nums} zh={zh_nums}")

        ef, zf = fmt_tokens(en), fmt_tokens(zh)
        if len(ef) != len(zf):
            add("placeholder_count", "high", r,
                f"en={ef} zh={zf}")
        elif ef != zf:
            add("placeholder_order", "high", r,
                f"en={ef} zh={zf}")

        if zh.strip() == en.strip() and len(en) > 3:
            add("untranslated", "medium", r, "zh identical to en")
        elif not CJK.search(zh) and ASCII_WORD.search(en):
            add("no_chinese", "medium", r, "zh has no CJK")

        words = ASCII_WORD.findall(zh)
        if len(words) >= 3:
            add("mixed_english", "low", r, "zh contains english: " + ",".join(words[:6]))

        if len(en) >= 30:
            ratio = len(zh) / len(en)
            if ratio > 3.0 or ratio < 0.25:
                add("length_outlier", "low", r, f"ratio={ratio:.2f}")

    groups = defaultdict(set)
    for r in rows:
        groups[r["en"]].add(r["zh"])
    multi = {k: v for k, v in groups.items() if len(v) > 1 and k.strip()}
    for en, variants in multi.items():
        if len(en) > 90:
            continue
        r0 = next(r for r in rows if r["en"] == en)
        add("same_en_diff_zh", "medium", r0,
            f"{len(variants)} variants: " + " | ".join(sorted(variants)[:4]))

    with (ROOT / "audit_report.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["category", "severity", "en", "zh", "detail"])
        w.writeheader()
        w.writerows(report)

    counter = Counter()
    for r in rows:
        en, zh = r["en"].strip(), r["zh"].strip()
        if not en or not zh:
            continue
        if len(en) <= 28 and len(zh) <= 14 and not NUM.search(en) and not FMT.search(en) and CJK.search(zh):
            counter[(en, zh)] += 1
    by_en = defaultdict(Counter)
    for (en, zh), c in counter.items():
        by_en[en][zh] += c
    gl_rows = []
    for en, variants in by_en.items():
        for zh, c in variants.most_common():
            gl_rows.append({"term_en": en, "term_zh": zh, "count": c,
                            "variants_for_term": len(variants)})
    gl_rows.sort(key=lambda x: (-x["variants_for_term"], -x["count"], x["term_en"]))
    with (ROOT / "glossary_candidates.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["term_en", "term_zh", "count", "variants_for_term"])
        w.writeheader()
        w.writerows(gl_rows[:3000])

    cats = Counter(x["category"] for x in report)
    lines = [f"pairs: {len(rows)}", f"reported: {len(report)}", ""]
    for k, v in cats.most_common():
        lines.append(f"{k}: {v}")
    lines += ["", f"same_en_diff_zh groups: {len(multi)}"]
    (ROOT / "audit_summary.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
