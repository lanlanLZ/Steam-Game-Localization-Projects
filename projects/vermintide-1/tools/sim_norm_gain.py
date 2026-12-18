"""Estimate the gain from whitespace-normalised matching.

The probe shows resolved values that differ from our corpus only by trailing
spaces (e.g. "...Reiksguard.   ").  Adding a normalised secondary lookup should
convert a chunk of the current misses into hits.
"""
import csv
import io
import re

LOG = r"__WORKSPACE__\_build\probe_keys.txt"
OUT = r"__WORKSPACE__\_build\norm_gain.txt"
CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]


def norm(s):
    s = (s or "").replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"[ \t]+", " ", s)
    s = "\n".join(l.strip() for l in s.split("\n"))
    return s.strip()


def main():
    exact = {}
    for p in CORPORA:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["status"] == "ready":
                exact[r["en"]] = r["zh"]
    normed = {}
    for k, v in exact.items():
        normed.setdefault(norm(k), v)

    pairs = []
    for line in io.open(LOG, encoding="utf-8", errors="replace"):
        k, _, v = line.rstrip("\n").partition("\t")
        if k and not k.startswith("vmf_"):
            pairs.append((k, v))

    e = sum(1 for k, v in pairs if k in exact or v in exact)
    n = 0
    gained = []
    for k, v in pairs:
        if k in exact or v in exact:
            continue
        if norm(v) in normed or norm(k) in normed:
            n += 1
            gained.append((k, v))

    out = ["game requests: %d" % len(pairs),
           "exact hits   : %d (%.1f%%)" % (e, 100.0 * e / len(pairs)),
           "extra by norm: %d" % n,
           "total        : %d (%.1f%%)" % (e + n, 100.0 * (e + n) / len(pairs)),
           "",
           "== recovered by normalisation =="]
    for k, v in gained:
        out.append("  %-58s | %s" % (k[:58], norm(v)[:80]))
    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("exact", e, "norm-gain", n, "of", len(pairs))


if __name__ == "__main__":
    main()
