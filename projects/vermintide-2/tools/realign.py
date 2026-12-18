"""Detect and correct constant index shifts between paired en/zh tables.

Some tables pair with a small offset (the Chinese table has a few extra/missing
entries near the start), which silently misaligns every row after it.  For each
block, try shifts in [-8, 8] and score by number-multiset and format-token
agreement; keep the shift only if it clearly beats the current alignment.
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"__WORKSPACE__\vermintide2_cn")
NUM = re.compile(r"\d+(?:[.,]\d+)?")
FMT = re.compile(r"%%|%[-+0#]*\d*(?:\.\d+)?[diouxXeEfgGscq]")


def nums(s):
    return sorted(NUM.findall(s.replace(",", "")))


def fmts(s):
    return ["%" if m.group(0) == "%%" else m.group(0)[-1] for m in FMT.finditer(s)]


def score_pair(a, b):
    s = 0.0
    if nums(a) or nums(b):
        s += 2.0 if nums(a) == nums(b) else 0.0
    if fmts(a) or fmts(b):
        s += 1.0 if fmts(a) == fmts(b) else 0.0
    return s, 3.0


def evaluate(en, zh, shift):
    if shift >= 0:
        pairs = list(zip(en, zh[shift:]))
    else:
        pairs = list(zip(en[-shift:], zh))
    if not pairs:
        return 0.0
    total = got = 0.0
    for a, b in pairs:
        s, w = score_pair(a, b)
        got += s
        total += w
    return got / total if total else 0.0


def main():
    rows = list(csv.DictReader((ROOT / "en_zh.csv").open(encoding="utf-8-sig", newline="")))
    blocks = defaultdict(list)
    for r in rows:
        blocks[r["block"]].append(r)

    fixed = []
    for block, rs in blocks.items():
        rs.sort(key=lambda r: int(r["idx"]))
        en = [r["en"] for r in rs]
        zh = [r["zh"] for r in rs]
        base = evaluate(en, zh, 0)
        best_s, best = 0, base
        for s in range(-8, 9):
            if s == 0:
                continue
            sc = evaluate(en, zh, s)
            if sc > best + 1e-9:
                best, best_s = sc, s
        if best_s and best - base > 0.15:
            fixed.append({"block": block, "shift": best_s, "base": round(base, 3), "best": round(best, 3),
                          "n": min(len(en), len(zh))})

    print(f"blocks with shift: {len(fixed)}")
    for f in fixed:
        print(f"  {f['block']} shift={f['shift']:+d} {f['base']:.2f} -> {f['best']:.2f} n={f['n']}")

    if not fixed:
        return

    by_block = {f["block"]: f["shift"] for f in fixed}
    out = []
    for block, rs in blocks.items():
        rs.sort(key=lambda r: int(r["idx"]))
        s = by_block.get(block, 0)
        en = [r["en"] for r in rs]
        zh = [r["zh"] for r in rs]
        if s >= 0:
            pairs = list(zip(en, zh[s:]))
        else:
            pairs = list(zip(en[-s:], zh))
        for i, (a, b) in enumerate(pairs):
            out.append({"block": block, "idx": i, "en": a, "zh": b})

    with (ROOT / "en_zh.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["block", "idx", "en", "zh"])
        w.writeheader()
        w.writerows(out)
    print("rewrote en_zh.csv rows:", len(out))


if __name__ == "__main__":
    main()
