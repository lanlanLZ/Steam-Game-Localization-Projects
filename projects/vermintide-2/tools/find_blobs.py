"""Detect contiguous NUL-separated UTF-8 string blobs in a decompressed bundle."""
import sys
from pathlib import Path

CTRL = set(range(0, 9)) | set(range(10, 32)) | {127}


def is_text_string(b: bytes) -> bool:
    if not b or len(b) > 600:
        return False
    try:
        s = b.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return not any(ord(c) < 32 for c in s)


def scan(d: bytes):
    blobs = []
    pos = 0
    n = len(d)
    while pos < n:
        # try to start a blob at pos
        start = pos
        count = 0
        p = pos
        while p < n:
            end = d.find(b"\x00", p)
            if end < 0:
                break
            s = d[p:end]
            if not is_text_string(s):
                break
            count += 1
            p = end + 1
        if count >= 40:
            blobs.append((start, p, count))
            pos = p
        else:
            pos = start + 1
    return blobs


if __name__ == "__main__":
    path = Path(sys.argv[1])
    d = path.read_bytes()
    blobs = scan(d)
    print(f"blobs: {len(blobs)}")
    for start, end, count in blobs:
        chunk = d[start:end]
        sample = chunk.split(b"\x00", 3)[:3]
        ascii_ratio = sum(1 for b in chunk if b < 128) / max(1, len(chunk))
        print(f"  {start:#010x}..{end:#010x} strings={count:5d} ascii={ascii_ratio:.2f} "
              f"sample={[s[:40].decode('utf-8', 'replace') for s in sample]}")
