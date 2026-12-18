"""Extract text runs (NUL-separated UTF-8 string tables) from the decompressed
strings bundle, classify by script, and pair English/Chinese tables by length."""
import json
import re
import sys
from pathlib import Path

CJK = re.compile(r"[\u4e00-\u9fff]")


def valid(seg: bytes) -> bool:
    if len(seg) > 2000:
        return False
    try:
        s = seg.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return not any(ord(c) < 32 and c not in "\t\n\r" for c in s)


def find_runs(d: bytes):
    runs = []
    n = len(d)
    pos = 0
    while pos < n:
        if pos > 0 and d[pos - 1] != 0:
            pos += 1
            continue
        end = d.find(b"\x00", pos)
        if end < 0:
            break
        if not valid(d[pos:end]):
            pos += 1
            continue
        start = pos
        p = end + 1
        count = 1
        while p < n:
            e = d.find(b"\x00", p)
            if e < 0 or not valid(d[p:e]):
                break
            count += 1
            p = e + 1
        if count >= 20:
            runs.append((start, p, count))
            pos = p
        else:
            pos = start + 1
    return runs


def classify(d: bytes, start: int, end: int):
    chunk = d[start:end]
    ascii_ratio = sum(1 for b in chunk if b < 128) / len(chunk)
    text = chunk.decode("utf-8", "replace")
    has_cjk = bool(CJK.search(text))
    return ascii_ratio, has_cjk


if __name__ == "__main__":
    path = Path(sys.argv[1])
    d = path.read_bytes()
    runs = find_runs(d)
    info = []
    for start, end, count in runs:
        ratio, cjk = classify(d, start, end)
        info.append({"start": start, "end": end, "count": count, "ascii": round(ratio, 3), "cjk": cjk})
    Path(r"__WORKSPACE__\vermintide2_cn\runs.json").write_text(
        json.dumps(info, indent=1), encoding="utf-8")
    print(f"runs: {len(info)}")
    for r in info:
        print(f"  {r['start']:#010x}..{r['end']:#010x} n={r['count']:5d} ascii={r['ascii']:.2f} cjk={r['cjk']}")
