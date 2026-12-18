"""Probe analysis, part 3: judge each request by the *resolved English*, not the key.

The engine hands the localiser a key such as
`description_exotic_witch_hunter_wh_2h_sword`, and lookup() returns the English
sentence.  Our dictionary is keyed on English sentences, so the resolved value
is what matters.

Writes UTF-8 output because the console codepage is GBK and chokes on characters
like ® found in the corpus.
"""
import csv
import io

LOG = r"__WORKSPACE__\_build\probe_keys.txt"
OUT = r"__WORKSPACE__\_build\probe_report3.txt"
CORPORA = [r"__WORKSPACE__\_build\corpus\vt1_zh.csv",
           r"__WORKSPACE__\_build\corpus\vt1_dlg.csv"]


def norm(s):
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(line.strip() for line in s.split("\n")).strip()


def main():
    d = {}
    for p in CORPORA:
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["status"] == "ready":
                d[norm(r["en"])] = r["zh"]
    keys = {norm(k): k for k in d}

    pairs = []
    for line in io.open(LOG, encoding="utf-8", errors="replace"):
        k, _, v = line.rstrip("\n").partition("\t")
        if k:
            pairs.append((k, v))

    vmf = [(k, v) for k, v in pairs if k.startswith("vmf_")]
    game = [(k, v) for k, v in pairs if not k.startswith("vmf_")]

    by_key = [x for x in game if norm(x[0]) in keys]
    by_val = [x for x in game if norm(x[0]) not in keys and norm(x[1]) in keys]
    miss = [x for x in game if norm(x[0]) not in keys and norm(x[1]) not in keys]

    out = []
    out.append("requests total      : %d" % len(pairs))
    out.append("  mod framework     : %d" % len(vmf))
    out.append("  game              : %d" % len(game))
    out.append("")
    out.append("game hit by key     : %d" % len(by_key))
    out.append("game hit by resolved: %d" % len(by_val))
    out.append("game misses         : %d" % len(miss))
    if game:
        out.append("game match rate     : %.1f%%"
                   % (100.0 * (len(by_key) + len(by_val)) / len(game)))
    out.append("")
    out.append("== game misses (key -> resolved) ==")
    for k, v in miss:
        out.append("  KEY: %s" % k[:90])
        out.append("  VAL: %s" % norm(v)[:150])

    io.open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
