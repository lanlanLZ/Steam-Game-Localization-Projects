"""Fast local text-run finder: given a seed offset, expand to the maximal run of
NUL-terminated valid UTF-8 strings around it and report start/end/count."""
import sys
from pathlib import Path

CTRL = set(range(0, 9)) | set(range(10, 32)) | {127}


def valid(seg: bytes) -> bool:
    if not seg or len(seg) > 800:
        return False
    try:
        s = seg.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return not any(ord(c) < 32 for c in s)


def run_bounds(d: bytes, seed: int):
    # find the string containing seed: previous NUL .. next NUL
    left = d.rfind(b"\x00", 0, seed) + 1
    right = d.find(b"\x00", seed)
    if right < 0 or not valid(d[left:right]):
        return None
    start = left
    while start > 0:
        prev = d.rfind(b"\x00", 0, start - 1)
        if prev < 0:
            break
        seg = d[prev + 1:start - 1]
        if not valid(seg):
            break
        start = prev + 1
    end = right + 1
    n = 0
    while end < len(d):
        nxt = d.find(b"\x00", end)
        if nxt < 0 or not valid(d[end:nxt]):
            break
        end = nxt + 1
    n = d[start:end].count(b"\x00")
    return start, end, n


if __name__ == "__main__":
    d = Path(sys.argv[1]).read_bytes()
    for arg in sys.argv[2:]:
        seed = int(arg, 0)
        b = run_bounds(d, seed)
        if not b:
            print(hex(seed), "no run")
            continue
        start, end, n = b
        chunk = d[start:end]
        print(f"seed={seed:#x} run={start:#x}..{end:#x} strings={n} ascii={sum(1 for x in chunk if x < 128)/len(chunk):.2f}")
        print("   first:", chunk.split(b"\x00", 2)[0][:60].decode("utf-8", "replace"))
