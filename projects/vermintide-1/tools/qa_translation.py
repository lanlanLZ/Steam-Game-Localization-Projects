"""QA pass over the VT1 translation.

Checks, in the order the brief asked for:
  1. omissions / untranslated   : zh empty, or zh still contains long ASCII runs
  2. numbers                    : digit multiset must match the English
  3. placeholders               : %s/%d/%i/%.1f/%% sequence must match
  4. line breaks                : \n count must match (UI layout depends on it)
  5. punctuation                : ASCII , . ; : ! ? inside Chinese, unbalanced
                                  quotes/brackets, stray double spaces
  6. consistency                : same English -> different Chinese
  7. length                     : zh absurdly longer than en

Output: _build/corpus/qa_report.csv + a summary on stdout.
"""
import collections
import csv
import re
import sys

CSV = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"
OUT = r"__WORKSPACE__\_build\corpus\qa_report.csv"

CJK = re.compile(r"[\u4e00-\u9fff]")
PH = re.compile(r"%(?:\d+\$)?[-+ 0#]*\d*(?:\.\d+)?[diouxXeEfFgGcs%]")


def digits(s):
    return collections.Counter(re.findall(r"\d+", s or ""))


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    issues = []

    def add(r, kind, detail):
        issues.append(dict(id=r["id"], table=r["table"], kind=kind,
                           en=r["en"], zh=r["zh"], detail=detail))

    by_en = collections.defaultdict(set)
    for r in rows:
        if r["status"] != "ready":
            continue
        en, zh = r["en"], r["zh"]
        if not zh.strip():
            add(r, "empty", "")
            continue

        # 1. untranslated: latin letters left in a Chinese string
        latin = re.findall(r"[A-Za-z]{4,}", zh)
        if not CJK.search(zh) and re.search(r"[A-Za-z]{3,}", zh):
            add(r, "untranslated", "no Chinese at all")
        elif latin and len("".join(latin)) > len(zh) * 0.5:
            add(r, "untranslated", "mostly latin: %s" % ",".join(latin[:3]))

        # 2. numbers
        de, dz = digits(en), digits(zh)
        if de != dz:
            add(r, "numbers", "en=%s zh=%s" % (dict(de), dict(dz)))

        # 3. placeholders
        pe, pz = PH.findall(en), PH.findall(zh)
        if pe != pz:
            add(r, "placeholders", "en=%s zh=%s" % (pe, pz))

        # 4. line breaks
        if en.count("\n") != zh.count("\n"):
            add(r, "newlines", "en=%d zh=%d" % (en.count("\n"), zh.count("\n")))

        # 5. punctuation
        body = PH.sub("", zh)
        if CJK.search(body):
            for ch, name in ((",", "comma"), (".", "period"), (";", "semicolon"),
                             (":", "colon"), ("!", "bang"), ("?", "question")):
                # ASCII punctuation directly after a Chinese character
                if re.search(r"[\u4e00-\u9fff]\%s" % ch, body):
                    add(r, "punct-ascii", name)
                    break
            if re.search(r"[\u4e00-\u9fff] [\u4e00-\u9fff]", body):
                add(r, "punct-space", "space between Chinese characters")
            if "  " in body:
                add(r, "double-space", "")
        if zh.count("“") != zh.count("”"):
            add(r, "quotes", "unbalanced “”")
        if zh.count("（") != zh.count("）"):
            add(r, "quotes", "unbalanced （）")

        # 6. consistency
        by_en[en.strip().lower()].add(zh.strip())

        # 7. length
        if len(zh) > max(12, len(en) * 1.2):
            add(r, "length", "en=%d zh=%d" % (len(en), len(zh)))

    for en, zhs in by_en.items():
        if len(zhs) > 1 and len(en) > 3:
            for r in rows:
                if r["status"] == "ready" and r["en"].strip().lower() == en:
                    add(r, "inconsistent", " | ".join(sorted(zhs))[:120])
                    break

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "table", "kind", "en", "zh", "detail"])
        w.writeheader()
        w.writerows(issues)

    c = collections.Counter(i["kind"] for i in issues)
    print("rows ready:", sum(1 for r in rows if r["status"] == "ready"))
    print("issues:", len(issues), dict(c))
    print("report:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
