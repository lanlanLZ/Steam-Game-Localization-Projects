"""Pair each Chinese string table with the nearest English table of the same size.

Language tables are interleaved with small unrelated tables, so block segmentation by
adjacency is unreliable.  Instead: pick pure-ASCII runs as English candidates, CJK runs
as Chinese candidates, and match by entry count (+-1) and offset distance.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(r"__WORKSPACE__\vermintide2_cn")
BUNDLE = ROOT / "strings_bundle.bin"
RUNS = json.loads((ROOT / "runs.json").read_text(encoding="utf-8"))

KANA = re.compile(r"[\u3040-\u30ff]")
HANGUL = re.compile(r"[\uac00-\ud7af]")
CJK = re.compile(r"[\u4e00-\u9fff]")
NUM = re.compile(r"\d+(?:[.,]\d+)?")


def is_zh_text(t: str) -> bool:
    return bool(CJK.search(t)) and not KANA.search(t) and not HANGUL.search(t)


def strings_of(d, start, end):
    parts = d[start:end].split(b"\x00")
    if parts and parts[-1] == b"":
        parts = parts[:-1]
    return [p.decode("utf-8", "replace") for p in parts]


def main():
    d = BUNDLE.read_bytes()
    zh_runs, en_runs = [], []
    for r in RUNS:
        txt = d[r["start"]:r["end"]].decode("utf-8", "replace")
        if r["cjk"] and is_zh_text(txt):
            zh_runs.append(r)
        elif r["ascii"] >= 0.999 and not CJK.search(txt):
            en_runs.append(r)

    pairs = []
    used = set()
    for z in zh_runs:
        cands = [e for e in en_runs if e["start"] not in used and abs(e["count"] - z["count"]) <= 1]
        if not cands:
            continue
        e = min(cands, key=lambda x: abs(x["start"] - z["start"]))
        used.add(e["start"])
        pairs.append((e, z))

    rows, dropped = [], []
    for e, z in pairs:
        en = [s for s in strings_of(d, e["start"], e["end"]) if s != ""]
        zh = [s for s in strings_of(d, z["start"], z["end"]) if s != ""]
        if len(en) != len(zh):
            dropped.append((hex(e["start"]), hex(z["start"]), len(en), len(zh)))
            continue
        bad = sum(1 for a, b in zip(en, zh) if sorted(NUM.findall(a)) != sorted(NUM.findall(b)))
        if bad > len(en) * 0.2:
            dropped.append((hex(e["start"]), hex(z["start"]), f"mismatch {bad}/{len(en)}"))
            continue
        for i, (a, b) in enumerate(zip(en, zh)):
            rows.append({"block": hex(e["start"]), "idx": i, "en": a, "zh": b})

    with (ROOT / "en_zh.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["block", "idx", "en", "zh"])
        w.writeheader()
        w.writerows(rows)

    bad = sum(1 for r in rows if sorted(NUM.findall(r["en"])) != sorted(NUM.findall(r["zh"])))
    print(f"tables={len(pairs)} pairs={len(rows)} number_mismatch={bad} dropped={len(dropped)}")
    for x in dropped[:8]:
        print("  drop", x)


if __name__ == "__main__":
    main()
