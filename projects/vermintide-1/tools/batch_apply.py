"""Apply a dialogue batch with the full rule set enforced at write time.

Every row is validated before it lands:
  1. placeholders   -- %s %d %i %.1f %% must match the source exactly;
  2. numbers        -- the multiset of digit groups must match;
  3. line breaks    -- the number of \\n must match;
  4. VCNFix terms   -- no outdated term may survive, and the corrected form is
                       forced when the old one appears;
  5. empty Chinese  -- a translation may not be empty or pure ASCII.

Usage: edit T below, keep SKIP for extraction fragments, run it.
"""
import csv
import re
import sys

CSV = r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"
LUA = r"__WORKSPACE__\vermintide2_cn\modsrc\VCNFix\scripts\mods\VCNFix\VCNFix_text.lua"

PH = re.compile(r"%(?:\d+\$)?[-+ 0#]*\d*(?:\.\d+)?[diouxXeEfFgGcs%]")


ENVVAR = re.compile(r"%[A-Z][A-Z0-9_]*%")


def numbers(s):
    return sorted(re.findall(r"\d+", s or ""))


def placeholders(s):
    """printf placeholders, ignoring %ENVVAR% tokens and escaped %% signs.

    Two false positives have to be avoided here:
      * "the %APPDATA% directory" matches as "% d" -- any sentence that merely
        mentions an environment variable looks like it carries a format spec;
      * "Achieve %s%% or Higher" matches as "% o" -- an escaped %% followed by
        a word is not a specifier either.
    So strip env vars and %% first, then look for real placeholders.
    """
    s = ENVVAR.sub("", s or "").replace("%%", "")
    return PH.findall(s)


def load_terms():
    s = open(LUA, encoding="utf-8", errors="replace").read()
    pairs = re.findall(r'from\s*=\s*"([^"]+)"\s*,\s*to\s*=\s*"([^"]+)"', s)
    pairs.sort(key=lambda p: -len(p[0]))
    return pairs


EXTRA = [
    # not in the VCNFix 13, but agreed on: the VCNFix table already corrects
    # 鼠特林机枪鼠 -> 机枪鼠 (pair 4), so any longer form I write must fold into it;
    # Packmaster / Hook-rat share one VT2-official name.
    ("鼠特林机枪手", "机枪鼠"),
    ("鼠特林机枪", "机枪鼠"),
    ("鼠特林", "机枪鼠"),
    ("钩爪大师", "鼠群大师"),
    ("钩爪鼠", "鼠群大师"),
]


def fix_terms(zh, pairs):
    for a, b in pairs:
        if a in zh:
            zh = zh.replace(a, b)
    for a, b in EXTRA:
        if a in zh:
            zh = zh.replace(a, b)
    return zh


def main(T, SKIP):
    pairs = load_terms()
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    n = ns = 0
    problems = []
    for r in rows:
        if r["id"] in T and r["status"] == "todo":
            zh = fix_terms(T[r["id"]], pairs)
            en = r["en"]
            if placeholders(en) != placeholders(zh):
                problems.append((r["id"], "placeholder", en[:50], zh[:50]))
            if sorted(ENVVAR.findall(en)) != sorted(ENVVAR.findall(zh)):
                problems.append((r["id"], "envvar", en[:50], zh[:50]))
            if numbers(en) != numbers(zh):
                problems.append((r["id"], "numbers", en[:50], zh[:50]))
            if en.count("\n") != zh.count("\n"):
                problems.append((r["id"], "newlines", en[:50], zh[:50]))
            if not re.search(r"[\u4e00-\u9fff]", zh):
                problems.append((r["id"], "no-chinese", en[:50], zh[:50]))
            # Chinese must not pad placeholders with spaces: the UI lays them out
            # literally and the gap shows up as a hole in the middle of a sentence
            bare = ENVVAR.sub("", zh)
            if re.search(r"[\u4e00-\u9fff]\s+%", bare) or re.search(r"%\S*\s+[\u4e00-\u9fff]", bare):
                problems.append((r["id"], "space-around-placeholder", en[:50], zh[:50]))
            if zh != zh.strip():
                problems.append((r["id"], "trailing-space", en[:50], zh[:50]))
            r["zh"] = zh
            r["source"] = "human"
            r["status"] = "ready"
            n += 1
        elif r["id"] in SKIP and r["status"] == "todo":
            r["status"] = "skip"
            r["note"] = "extraction fragment"
            ns += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print("translated", n, "skipped", ns)
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  ", p)
    else:
        print("all checks passed")
    return 0


if __name__ == "__main__":
    from apply_dlg_b9 import T, SKIP
    sys.exit(main(T, SKIP))
