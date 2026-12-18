"""Unpack a Vermintide 2 Stingray bundle (magic 0xF0000007, zstd blocks).

Header:
  0x00 u32 magic = 0xF0000007
  0x04 u32 total uncompressed size
  0x08 u32 0
  0x0C u32 compressed size of block 1
  0x10 ... zstd frame 1
       u32 compressed size of block 2
       ... zstd frame 2
Each block decompresses to 64 KiB (last one padded).

Compression may use bundle/compression.dictionary.
"""
import struct
import sys
import zlib
from pathlib import Path

import zstandard as zstd

GAME = Path(r"__STEAM_DIR__\steamapps\common\Warhammer Vermintide 2")
DICT = GAME / "bundle" / "compression.dictionary"
CHUNK = 64 * 1024


def load_dict():
    if DICT.exists():
        return zstd.ZstdCompressionDict(DICT.read_bytes())
    return None


def decompress_frame(frame, dict_data):
    last_err = None
    variants = []
    if dict_data is not None:
        variants.append(zstd.ZstdDecompressor(dict_data=dict_data))
    variants.append(zstd.ZstdDecompressor())
    for dctx in variants:
        try:
            # max_output_size known: 64 KiB blocks
            return dctx.decompress(frame, max_output_size=CHUNK)
        except Exception as exc:  # noqa: BLE001
            last_err = exc
    raise last_err


def read_bundle(path, dict_data=None):
    raw = Path(path).read_bytes()
    magic, total, zero = struct.unpack_from("<III", raw, 0)
    pos = 12
    out = bytearray()
    blocks = 0
    while len(out) < total:
        (csize,) = struct.unpack_from("<I", raw, pos)
        pos += 4
        frame = raw[pos:pos + csize]
        pos += csize
        out += decompress_frame(frame, dict_data)
        blocks += 1
        if csize == 0 or pos >= len(raw):
            break
    return bytes(out[:total]), magic, blocks, len(raw)


if __name__ == "__main__":
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    d = load_dict()
    data, magic, blocks, size = read_bundle(src, d)
    dst.write_bytes(data)
    print(f"magic={magic:#x} blocks={blocks} file={size} decompressed={len(data)} -> {dst}")
