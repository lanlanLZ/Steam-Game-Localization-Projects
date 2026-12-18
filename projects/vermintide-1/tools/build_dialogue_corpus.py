"""Build the dialogue corpus: every English string not yet in vt1_zh.csv.

Pre-fills what can legitimately be reused:
  * an exact VT2 official match  -> source=vt2,  status=ready  (VT2 is the
    authority we agreed on);
  * otherwise an ALI213 entry     -> source=ali213, status=draft (reference only,
    ALI213 is demonstrably unreliable and must be reviewed).

Everything else is status=todo and has to be translated.

Output: _build/corpus/vt1_dlg.csv   (id, en, zh, source, status, note)
"""
import csv
import re
import sys

FULL = r"__WORKSPACE__\_build\corpus\lang_en.csv"
DONE = r"__WORKSPACE__\_build\corpus\vt1_zh.csv"
VT2 = r"__WORKSPACE__\vermintide2_cn\en_zh.csv"
ALI = r"__WORKSPACE__\_build\corpus\ali213_dict.csv"
OUT = r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"


def norm(s):
    s = (s or "").lower()
    s = re.sub(r"%[sdif]|%\.\d+f", " ", s)
    s = re.sub(r"[^0-9a-z ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main():
    done = {r["en"] for r in csv.DictReader(open(DONE, encoding="utf-8"))}

    vt2 = {}
    for r in csv.DictReader(open(VT2, encoding="utf-8-sig")):
        k = norm(r["en"])
        if k and k not in vt2:
            vt2[k] = r["zh"]

    ali = {}
    for r in csv.DictReader(open(ALI, encoding="utf-8")):
        k = norm(r.get("en") or "")
        if k and k not in ali:
            ali[k] = r.get("zh") or ""

    out = []
    n_vt2 = n_ali = n_todo = 0
    for r in csv.DictReader(open(FULL, encoding="utf-8")):
        en = r["text_en"]
        if en in done:
            continue
        k = norm(en)
        zh, src, st = "", "", "todo"
        if k in vt2:
            zh, src, st = vt2[k], "vt2", "ready"
            n_vt2 += 1
        elif k in ali:
            zh, src, st = ali[k], "ali213", "draft"
            n_ali += 1
        else:
            n_todo += 1
        out.append(dict(id=r["\ufeffid"], en=en, zh=zh, source=src, status=st, note=""))

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "en", "zh", "source", "status", "note"])
        w.writeheader()
        w.writerows(out)

    print("rows", len(out), "vt2", n_vt2, "ali213", n_ali, "todo", n_todo)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
