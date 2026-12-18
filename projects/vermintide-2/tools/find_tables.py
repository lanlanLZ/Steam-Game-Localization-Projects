"""Locate each string table's index array and map key-hash -> string.

Rule discovered on the English table: strings start at S, index has N entries of
8 bytes at S - 8N, and each entry's offset is relative to the index start, with
the string at index_start + offset.  The first records may be header entries.
"""
import json
import struct
from pathlib import Path

ROOT = Path(r"__WORKSPACE__\vermintide2_cn")
D = (ROOT / "strings_bundle.bin").read_bytes()
RUNS = json.loads((ROOT / "runs.json").read_text(encoding="utf-8"))


def valid_string_at(p: int) -> bool:
    if p <= 0 or p >= len(D):
        return False
    e = D.find(b"\x00", p)
    if e < 0 or e - p < 1 or e - p > 1200:
        return False
    try:
        s = D[p:e].decode("utf-8")
    except UnicodeDecodeError:
        return False
    return not any(ord(c) < 32 and c not in "\t\n\r" for c in s)


def try_index(S: int, run_end: int, count: int):
    """Return (N, entries, score) for the best index candidate before S."""
    best = None
    size = run_end - S
    for N in range(max(3, count - 4), count + 6):
        idx = S - 8 * N
        if idx < 0:
            break
        entries = [struct.unpack_from("<II", D, idx + 8 * i) for i in range(N)]
        ok = 0
        checked = 0
        for h, o in entries:
            p = idx + o
            if o < 8 * N:
                continue
            checked += 1
            if p < run_end + 16 and valid_string_at(p):
                ok += 1
        if checked < N * 0.8:
            continue
        sc = ok / checked
        if sc > 0.95 and (best is None or sc > best[2]):
            best = (N, entries, sc)
            break
    return best


def main():
    found = 0
    for r in RUNS:
        if r["count"] < 20:
            continue
        res = try_index(r["start"], r["end"], r["count"])
        if res:
            found += 1
            if found <= 6:
                print(f"{r['start']:#x} n={r['count']} -> index N={res[0]} score={res[2]:.2f}")
    print("tables with index found:", found, "of", sum(1 for r in RUNS if r["count"] >= 20))


if __name__ == "__main__":
    main()
