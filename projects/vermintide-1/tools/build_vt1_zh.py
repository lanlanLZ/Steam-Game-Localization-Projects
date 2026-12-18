"""Build the VT1 v1 translation skeleton, VT2-first.

Priority (per user decision 2026-10-25):
  1. VT2 official Chinese -- and where our VCNFix mod corrected it, the corrected
     version wins (the whole point of that mod).
  2. ALI213 (2015 fan patch) -- REFERENCE ONLY.  Its wording is not VT2-consistent,
     so it is stored as `draft` and must be rewritten in VT2 style/terms.
  3. Anything else -> `todo`.

Outputs
  _build/corpus/vt2_ref.csv    en, zh_official, zh_corrected, source_row
  _build/corpus/term_base.csv  en, zh, kind, vt1_count
  _build/corpus/vt1_zh.csv     id, table, en, zh, source, status, note
"""
import csv
import os
import re
import sys

CORPUS = r"__WORKSPACE__\_build\corpus"
VT2 = r"__WORKSPACE__\vermintide2_cn\en_zh.csv"
FIX_LUA = (r"__WORKSPACE__\vermintide2_cn\modsrc\VCNFix\scripts\mods\VCNFix"
           r"\VCNFix_text.lua")
NAMES = os.path.join(CORPUS, "vt2_names.csv")
ALI = os.path.join(CORPUS, "ali213_dict.csv")


def norm(s):
    s = (s or "").replace("\r", "")
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def parse_lua_fixes(path):
    """mod.texts = { ["official"] = "corrected", ... }  ->  dict"""
    txt = open(path, encoding="utf-8").read()
    fixes = {}
    for m in re.finditer(r'\["((?:[^"\\]|\\.)*)"\]\s*=\s*"((?:[^"\\]|\\.)*)"', txt):
        a = m.group(1).encode().decode("unicode_escape") if "\\" in m.group(1) else m.group(1)
        b = m.group(2).encode().decode("unicode_escape") if "\\" in m.group(2) else m.group(2)
        fixes[a] = b
    terms = []
    for m in re.finditer(r'\{\s*from\s*=\s*"([^"]*)"\s*,\s*to\s*=\s*"([^"]*)"', txt):
        terms.append((m.group(1), m.group(2)))
    return fixes, terms


def placeholders(s):
    return re.findall(r"%(?:\d+\$)?[-+ 0#]*\d*(?:\.\d+)?[diouxXeEfFgGcs%]", s or "")


def main():
    fixes, terms = parse_lua_fixes(FIX_LUA)
    print("VCNFix: %d string fixes, %d term replacements" % (len(fixes), len(terms)))

    # English-only scope: table_ui/table_shorts also contain Spanish, German,
    # Italian ... rows that leaked through the earlier "pure ASCII" split.  They
    # are never shown in the English client, so they are not our work.
    with open(os.path.join(CORPUS, "lang_en.csv"), encoding="utf-8-sig") as f:
        english = {norm(r["text_en"]) for r in csv.DictReader(f)}

    # ---- VT2 reference, with our corrections applied
    vt2 = {}
    with open(VT2, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            k = norm(r["en"])
            if not k or k in vt2:
                continue
            zh = r["zh"]
            fixed = fixes.get(zh)
            vt2[k] = (zh, fixed or zh)

    # ---- ALI213, reference only
    ali = {}
    with open(ALI, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k = norm(r["en"])
            if k and k not in ali:
                ali[k] = r["zh"]

    # ---- term base (drop obvious non-names)
    stop = set("""you your yours we our ours it its they them their he she his her
        no yes all any some none open close back next done ok okaysettings settings
        mission missions vote destroy speed normal poison flame shield sword mace
        crossbow staff introduction damage attack light heavy fire water earth
        we it he she they this that these those there here when while what which
        who whom whose how why not and or but if then else for with without from
        into onto over under again more less most least very just only also""".split())
    terms_out = []
    with open(NAMES, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            en = r["en"]
            if en.lower() in stop:
                continue
            kind = "name" if (" " in en or re.search(r"[\u4e00-\u9fff]{1,2}[\u00b7]", r["zh"])) else "word"
            terms_out.append((en, r["zh"], kind, r["vt1_count"]))

    # ---- skeleton
    rows = []
    stats = {"vt2": 0, "ali213": 0, "new": 0, "draft": 0, "ready": 0, "todo": 0}
    for table in ("table_ui.csv", "table_shorts.csv"):
        with open(os.path.join(CORPUS, table), encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                en = r["text_en"]
                k = norm(en)
                if k not in english:
                    continue
                src, zh, status, note = "new", "", "todo", ""
                if k in vt2:
                    src, zh, status = "vt2", vt2[k][1], "ready"
                    if k in ali and norm(ali[k]) != norm(zh):
                        note = "ali213 differs (ignored, vt2 wins)"
                elif k in ali:
                    src, zh, status = "ali213", ali[k], "draft"
                    note = "reference only - rewrite in vt2 style"
                if zh:
                    pe, pz = placeholders(en), placeholders(zh)
                    if sorted(pe) != sorted(pz):
                        status = "draft" if status == "ready" else status
                        note = (note + "; " if note else "") + "placeholder mismatch"
                stats[src] += 1
                stats[status] += 1
                rows.append((r["id"], table.replace(".csv", ""), en, zh, src, status, note))

    with open(os.path.join(CORPUS, "vt2_ref.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["en", "zh_official", "zh_corrected"])
        for k, (official, corrected) in vt2.items():
            w.writerow([k, official, corrected])

    with open(os.path.join(CORPUS, "term_base.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["en", "zh", "kind", "vt1_count", "source"])
        for en, zh, kind, cnt in terms_out:
            w.writerow([en, zh, kind, cnt, "vt2"])
        for a, b in terms:
            w.writerow([a, b, "corrected", "", "VCNFix"])

    with open(os.path.join(CORPUS, "vt1_zh.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "table", "en", "zh", "source", "status", "note"])
        w.writerows(rows)

    print("vt2 ref: %d  term base: %d  skeleton: %d" % (len(vt2), len(terms_out) + len(terms), len(rows)))
    print("source:", {k: stats[k] for k in ("vt2", "ali213", "new")})
    print("status:", {k: stats[k] for k in ("ready", "draft", "todo")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
