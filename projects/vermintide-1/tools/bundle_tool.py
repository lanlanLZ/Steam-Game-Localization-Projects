"""Vermintide (Stingray) bundle reader/writer.

Container format (as observed on Vermintide 1, build 3833958):

  offset 0   u32  magic         0xF0000004
  offset 4   u32  total_size    uncompressed size of the whole bundle
  offset 8   u32  0
  offset 12  u32  first_chunk_size  (compressed bytes of chunk #1)
  offset 16  ...  zlib chunk #1
             u32  compressed size of chunk #2
             ...  zlib chunk #2
             ...

Every chunk decompresses to 64 KiB except the last one.  The decompressed
stream holds a 0x100-byte header, a resource-id table and the resource
payloads; offsets inside it are absolute, so as long as the decompressed
size does not change we can rewrite the file freely.
"""
import struct
import sys
import zlib
from pathlib import Path

MAGIC = 0xF0000004          # regular bundle
MAGIC_PATCH = 0xF0000005    # incremental patch bundle, same container layout
CHUNK = 64 * 1024


def read_bundle(path):
    raw = Path(path).read_bytes()
    magic, total, unk, first = struct.unpack_from("<4I", raw, 0)
    if magic not in (MAGIC, MAGIC_PATCH):
        raise ValueError(f"bad magic {magic:#x}")
    chunks = []
    pos = 16
    size = first
    while True:
        if pos + size > len(raw):
            raise ValueError(f"chunk overruns file at {pos}")
        out = zlib.decompressobj().decompress(raw[pos:pos + size])
        chunks.append(out)
        pos += size
        if sum(map(len, chunks)) >= total or pos + 4 > len(raw):
            break
        size = struct.unpack_from("<I", raw, pos)[0]
        pos += 4
        if size == 0:
            break
    data = b"".join(chunks)
    if len(data) < total:
        raise ValueError(f"short bundle: {len(data)} < {total}")
    return data[:total], raw


def write_bundle(path, data, level=9, magic=MAGIC):
    data = bytes(data)
    # Chunks are always a full 64 KiB when decompressed (the last one is
    # zero padded); keep that layout so the engine's streaming reader is happy.
    padded = data + b"\0" * (-len(data) % CHUNK)
    chunks = [padded[i:i + CHUNK] for i in range(0, len(padded), CHUNK)]
    if not chunks:
        chunks = [b""]
    packed = [zlib.compress(c, level) for c in chunks]
    out = bytearray()
    out += struct.pack("<4I", magic, len(data), 0, len(packed[0]))
    out += packed[0]
    for p in packed[1:]:
        out += struct.pack("<I", len(p))
        out += p
    Path(path).write_bytes(out)
    return len(out)


def repack(src, dst, patch=None, level=9):
    """Copy a bundle, optionally applying patch(data)->data."""
    data, _ = read_bundle(src)
    if patch:
        new = patch(data)
        if len(new) != len(data):
            raise ValueError("patch changed the decompressed size; offsets would shift")
        data = new
    return write_bundle(dst, data, level)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: bundle_tool.py <in.bundle> <out.bundle>")
        raise SystemExit(2)
    src, dst = sys.argv[1], sys.argv[2]
    size = repack(src, dst)
    a, _ = read_bundle(src)
    b, _ = read_bundle(dst)
    print(f"in  {Path(src).stat().st_size} bytes, {len(a)} decompressed")
    print(f"out {size} bytes, {len(b)} decompressed")
    print("round-trip identical:", a == b)
