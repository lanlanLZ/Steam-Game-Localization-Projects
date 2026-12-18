"""Final checks on the dictionary: normalisation collisions and expected hit rate.

1. Two different English keys must not normalise to the same string with
   different Chinese, otherwise TEXT_NORM would answer arbitrarily.
2. Replay the live probe log against the new lookup (exact -> normalised) to
   estimate the hit rate the game will see.
"""
import collections
import csv
import io
import os
import re
import sys

sys.path.insert(0, r"__WORKSPACE__\vermintide_cn\tools")

CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]
EXTRA = r"__WORKSPACE__\_build\corpus\vt1_extra.csv"
LOG = r"__WORKSPACE__\_build\probe_keys.txt"
OUT = r"__WORKSPACE__\_build\final_check.txt"


def norm(s):
    s = (s or "").replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"[ \t]+", " ", s)
    s = "\n".join(l.strip() for l in s.split("\n"))
    return s.strip()


def load():
    t = {}
    for p in CORPORA:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["status"] == "ready":
                t[r["en"]] = r["zh"]
    if os.path.exists(EXTRA):
        for r in csv.DictReader(open(EXTRA, encoding="utf-8")):
            t[r["en"]] = r["zh"]
    return t


def main():
    t = load()
    out = ["dictionary entries: %d" % len(t)]

    by_norm = collections.defaultdict(set)
    for k, v in t.items():
        by_norm[norm(k)].add(v)
    collide = {k: v for k, v in by_norm.items() if len(v) > 1}
    out.append("normalisation collisions with different zh: %d" % len(collide))
    for k, v in list(collide.items())[:8]:
        out.append("  %s -> %s" % (k[:60], list(v)[:2]))
    out.append("")

    tn = {}
    for k, v in t.items():
        tn.setdefault(norm(k), v)

    pairs = []
    for line in io.open(LOG, encoding="utf-8", errors="replace"):
        k, _, v = line.rstrip("\n").partition("\t")
        if k and not k.startswith("vmf_"):
            pairs.append((k, v))

    def look(s):
        if s in t:
            return t[s]
        n = norm(s)
        if n in tn:
            return tn[n]
        m = re.match(r"^<(.*)>$", s or "")
        if m:
            inner = m.group(1)
            if inner in t:
                return t[inner]
            if norm(inner) in tn:
                return tn[norm(inner)]
        return None

    hit = sum(1 for k, v in pairs if look(v) or look(k))
    out.append("game requests replayed: %d" % len(pairs))
    out.append("hits with exact+norm   : %d (%.1f%%)"
               % (hit, 100.0 * hit / len(pairs)))

    miss = [(k, v) for k, v in pairs if not (look(v) or look(k))]
    nil = [x for x in miss if not norm(x[1]) or norm(x[1]) == "nil"]
    out.append("remaining misses       : %d (of which nil/empty: %d)"
               % (len(miss), len(nil)))
    out.append("")
    for k, v in [x for x in miss if x not in nil][:15]:
        out.append("  %-58s | %s" % (k[:58], norm(v)[:70]))

    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("\n".join(out[:6]))


if __name__ == "__main__":
    main()
