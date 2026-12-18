"""Compare the keys the engine actually requested against our dictionary.

Reads the log written by VCNProbe (key \t resolved value, one per line) and
reports how many requests our 13,851-entry table would answer, plus samples of
the keys that miss so the key format can be corrected.
"""
import collections
import csv
import os
import sys

LOG = r"__WORKSPACE__\_build\probe_keys.txt"
CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]


def load_dict():
    d = {}
    for path in CORPORA:
        for r in csv.DictReader(open(path, encoding="utf-8")):
            if r["status"] == "ready":
                d[r["en"]] = r["zh"]
    return d


def main():
    if not os.path.exists(LOG):
        print("no log at", LOG)
        print("=> the probe mod did not run (wrong path, or the mod did not load)")
        return 1
    raw = open(LOG, encoding="utf-8", errors="replace").read().splitlines()
    print("log lines:", len(raw))
    if not raw:
        print("=> log is empty: lookup hook never fired")
        return 1

    pairs = []
    for line in raw:
        if "\t" in line:
            k, v = line.split("\t", 1)
            pairs.append((k, v))
    print("distinct requests:", len(pairs))

    d = load_dict()
    exact = 0
    wrapped = 0
    miss = []
    for k, v in pairs:
        if k in d or v in d:
            exact += 1
            continue
        inner = k.strip("<>")
        if inner != k and (inner in d or v.strip("<>") in d):
            wrapped += 1
            continue
        miss.append((k, v))

    print("answered by dictionary : %d (%.1f%%)" % (exact, 100.0 * exact / len(pairs)))
    print("answered after <> strip: %d" % wrapped)
    print("misses                 : %d" % len(miss))
    print()
    print("sample misses (request / resolved):")
    for k, v in miss[:30]:
        print("   %-56s | %s" % (k[:56], v[:40]))

    # group misses by shape to spot a systematic format difference
    shapes = collections.Counter()
    for k, v in miss:
        if k.startswith("<") and k.endswith(">"):
            shapes["<...>"] += 1
        elif k == v:
            shapes["request==resolved"] += 1
        elif k.upper() == k:
            shapes["UPPERCASE"] += 1
        else:
            shapes["plain"] += 1
    print()
    print("miss shapes:", dict(shapes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
