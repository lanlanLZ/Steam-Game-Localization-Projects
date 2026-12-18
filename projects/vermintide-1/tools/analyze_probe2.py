"""Split the probe misses into framework keys and real game keys."""
import csv
import os

LOG = r"__WORKSPACE__\_build\probe_keys.txt"
CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]


def main():
    d = {}
    for p in CORPORA:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["status"] == "ready":
                d[r["en"]] = r["zh"]

    pairs = []
    for line in open(LOG, encoding="utf-8", errors="replace"):
        k, _, v = line.rstrip("\n").partition("\t")
        if k:
            pairs.append((k, v))

    hit = [(k, v) for k, v in pairs if k in d or v in d]
    miss = [(k, v) for k, v in pairs if not (k in d or v in d)]
    vmf = [m for m in miss if m[0].startswith("vmf_")]
    other = [m for m in miss if not m[0].startswith("vmf_")]

    print("requests            :", len(pairs))
    print("dictionary answers  : %d (%.1f%%)" % (len(hit), 100.0 * len(hit) / len(pairs)))
    print("misses              :", len(miss))
    print("  - mod framework   :", len(vmf))
    print("  - other           :", len(other))
    if pairs:
        real = len(pairs) - len(vmf)
        print()
        print("game-only match rate: %d/%d = %.1f%%"
              % (len(hit), real, 100.0 * len(hit) / real if real else 0))

    print()
    print("non-framework misses:")
    for k, v in other[:40]:
        print("   [%s] -> [%s]" % (k[:60], v[:40]))

    print()
    print("framework keys sample:")
    for k, v in vmf[:8]:
        print("   ", k)


if __name__ == "__main__":
    main()
