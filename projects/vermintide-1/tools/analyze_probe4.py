"""Classify the remaining game-key misses into actionable vs not.

Categories:
  * voiceover  - key looks like an audio event and resolves to nil/empty;
  * no-text    - the key resolves to an empty string (engine builds text elsewhere);
  * near-miss  - the resolved English is almost in the dictionary; report the diff;
  * absent     - genuinely missing from the corpus.
"""
import csv
import difflib
import io

LOG = r"__WORKSPACE__\_build\probe_keys.txt"
OUT = r"__WORKSPACE__\_build\probe_report4.txt"
CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]


def norm(s):
    s = (s or "").replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(l.strip() for l in s.split("\n")).strip()


def main():
    d = {}
    for p in CORPORA:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["status"] == "ready":
                d[norm(r["en"])] = r["zh"]

    pairs = []
    for line in io.open(LOG, encoding="utf-8", errors="replace"):
        k, _, v = line.rstrip("\n").partition("\t")
        if k and not k.startswith("vmf_"):
            pairs.append((k, v))

    hit = [x for x in pairs if norm(x[1]) in d or norm(x[0]) in d]
    miss = [x for x in pairs if not (norm(x[1]) in d or norm(x[0]) in d)]

    vo, empty, near, absent = [], [], [], []
    for k, v in miss:
        nv = norm(v)
        if not nv or nv == "nil":
            if k.startswith(("ecr_", "esv_", "vo_", "event_")):
                vo.append((k, v))
            else:
                empty.append((k, v))
            continue
        close = difflib.get_close_matches(nv, d.keys(), n=1, cutoff=0.82)
        if close:
            near.append((k, v, close[0]))
        else:
            absent.append((k, v))

    out = []
    out.append("game requests %d | hits %d | misses %d" % (len(pairs), len(hit), len(miss)))
    out.append("  voiceover/nil : %d" % len(vo))
    out.append("  empty text    : %d" % len(empty))
    out.append("  near miss     : %d" % len(near))
    out.append("  absent        : %d" % len(absent))
    out.append("")

    out.append("== empty text (key resolves to nothing) ==")
    for k, v in empty:
        out.append("  %-62s [%s]" % (k[:62], v[:30]))
    out.append("")

    out.append("== near miss (resolved text differs slightly from a corpus row) ==")
    for k, v, c in near:
        out.append("  KEY : %s" % k[:80])
        out.append("  OUR : %s" % c[:150])
        out.append("  GOT : %s" % norm(v)[:150])
        out.append("")
    out.append("== absent (no close row) ==")
    for k, v in absent:
        out.append("  %-58s [%s]" % (k[:58], norm(v)[:70]))

    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
