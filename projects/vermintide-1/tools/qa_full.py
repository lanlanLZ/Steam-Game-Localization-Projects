"""Final QA sweep over both finished corpora.

Checks, for every ready row:
  1. placeholders and %ENVVAR% tokens match the source;
  2. digit groups match the source;
  3. line breaks match the source;
  4. no replacement characters (byte-level corruption);
  5. contains Chinese;
  6. no spaces around placeholders;
  7. none of the 13 outdated VCNFix terms survive;
  8. the translation is not identical to the source when the source is English.
"""
import csv
import re
import sys

CSV_UI = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"
CSV_DLG = r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"
LUA = r"__WORKSPACE__\vermintide2_cn\modsrc\VCNFix\scripts\mods\VCNFix\VCNFix_text.lua"

sys.path.insert(0, r"__WORKSPACE__\vermintide_cn\tools")
import batch_apply as B  # noqa: E402
from fix_qa_tails import NO_CHINESE_OK  # noqa: E402


def main():
    s = open(LUA, encoding="utf-8", errors="replace").read()
    old_terms = re.findall(r'from\s*=\s*"([^"]+)"', s)

    problems = []
    latin = 0
    rows = 0
    for path in (CSV_UI, CSV_DLG):
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if r["status"] != "ready":
                continue
            rows += 1
            en, zh = r["en"], r["zh"]
            if B.placeholders(en) != B.placeholders(zh):
                problems.append((r["id"], "placeholder"))
            if sorted(B.ENVVAR.findall(en)) != sorted(B.ENVVAR.findall(zh)):
                problems.append((r["id"], "envvar"))
            if B.numbers(en) != B.numbers(zh):
                problems.append((r["id"], "numbers"))
            if en.count("\n") != zh.count("\n"):
                problems.append((r["id"], "newlines"))
            if "\ufffd" in zh:
                problems.append((r["id"], "bad-bytes"))
            bare = B.ENVVAR.sub("", zh)
            if re.search(r"[\u4e00-\u9fff]\s+%", bare) or re.search(r"%\S*\s+[\u4e00-\u9fff]", bare):
                problems.append((r["id"], "space-around-placeholder"))
            if zh != zh.strip():
                problems.append((r["id"], "trailing-space"))
            for t in old_terms:
                if t in zh:
                    problems.append((r["id"], "old-term:" + t))
            if en in NO_CHINESE_OK:
                latin += 1
                if zh != en:
                    problems.append((r["id"], "latin-row-mutated"))
                continue
            if not re.search(r"[\u4e00-\u9fff]", zh):
                problems.append((r["id"], "no-chinese"))
            if re.fullmatch(r"[\x00-\x7f]*", en) and en == zh and len(en) > 3:
                problems.append((r["id"], "untranslated"))

    print("ready rows checked:", rows, "| latin-script by design:", latin)
    if problems:
        print("PROBLEMS:", len(problems))
        for p in problems[:40]:
            print("  ", p)
    else:
        print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
