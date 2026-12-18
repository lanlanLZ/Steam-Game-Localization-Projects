"""Hunt for the per-table index array (key hash -> string offset) that precedes a
string blob.  Looks for a run of u32 offsets that is non-decreasing and covers the
blob, with random-looking hashes next to them."""
import struct
import sys
from pathlib import Path

D = Path(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin").read_bytes()


def score_array(start, stride, count, blob_start, field):
    """field: 0 => (offset, hash), 1 => (hash, offset) for stride 8; for stride 4 only offset."""
    offs = []
    for i in range(count):
        p = start + i * stride
        if p + stride > blob_start:
            return None
        if stride == 4:
            v = struct.unpack_from("<I", D, p)[0]
            offs.append(v)
        else:
            a, b = struct.unpack_from("<II", D, p)
            offs.append(b if field == 1 else a)
    if offs[0] != 0:
        return None
    if any(offs[i] > offs[i + 1] for i in range(len(offs) - 1)):
        return None
    span = offs[-1]
    if not (1000 < span < (blob_start and 200000)):
        return None
    return span


def main():
    blob_start = 0x1E98
    count = 783
    found = []
    for stride in (4, 8, 12):
        start = blob_start - count * stride
        if start < 0:
            continue
        for field in ((0, 1) if stride >= 8 else (0,)):
            span = score_array(start, stride, count, blob_start, field)
            if span:
                found.append((stride, field, start, span))
    for f in found:
        print("candidate stride=%d field=%d start=%#x span=%#x" % f)
    if not found:
        print("no monotonic array ending exactly at blob start; trying loose scan")
        best = None
        for start in range(0x1000, blob_start - 4 * 200):
            for stride in (4, 8):
                for field in ((0, 1) if stride == 8 else (0,)):
                    # quick check: first value 0 and last < 0x20000
                    pass
        print("loose scan skipped")


if __name__ == "__main__":
    main()
