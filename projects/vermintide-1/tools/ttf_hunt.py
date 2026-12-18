"""Hunt for TrueType/OpenType font data anywhere in the game files.

The engine rasterises glyphs itself (no GDI/DirectWrite text APIs, no FreeType
DLL), so a font file must be shipped somewhere -- yet the bundle font resources
turned out to be unused at runtime.  This walks every bundle, the .stream files
and the binaries, looking for real sfnt headers validated by their table
directory (a self-consistent set of 'cmap' / 'glyf' / 'head' tags).

Writes findings to a log file so a long run can be inspected while it goes.
"""
import os
import struct
import sys
import zlib

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
LOG = r"__WORKSPACE__\_build\ttf_hunt.log"

SFNT_TAGS = (b'cmap', b'glyf', b'head', b'hhea', b'hmtx', b'loca', b'maxp',
             b'name', b'post', b'CFF ', b'OS/2')


def log(msg):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(msg + "\n")
    print(msg, flush=True)


def valid_sfnt(data, off):
    """Return the number of plausible tables if a real sfnt header sits at off."""
    if off + 12 > len(data):
        return 0
    tag = data[off:off + 4]
    if tag not in (b'\x00\x01\x00\x00', b'OTTO', b'true', b'ttcf'):
        return 0
    if tag == b'ttcf':
        return 1                                   # collection header is enough
    n = struct.unpack_from('>H', data, off + 4)[0]
    if not 3 <= n <= 400:
        return 0
    sr = struct.unpack_from('>H', data, off + 6)[0]
    if sr != (1 << (n.bit_length() - 1)) * 16:
        return 0
    good = 0
    for i in range(min(n, 40)):
        o = off + 12 + i * 16
        if o + 16 > len(data):
            return 0
        t = data[o:o + 4]
        toff = struct.unpack_from('>I', data, o + 8)[0]
        tlen = struct.unpack_from('>I', data, o + 12)[0]
        if t in SFNT_TAGS:
            good += 1
        if toff > len(data) or tlen > len(data):
            return 0
    return good if good >= 3 else 0


def scan(blob, where, hits):
    i = 0
    while True:
        j = blob.find(b'\x00\x01\x00\x00', i)
        if j < 0:
            break
        i = j + 1
        n = valid_sfnt(blob, j)
        if n:
            hits.append((where, j, n))
            log('  FOUND ttf  %s @0x%X  tables=%d' % (where, j, n))


def read_bundle(path):
    raw = open(path, 'rb').read()
    if len(raw) < 16:
        return None
    magic, total, _unk, first = struct.unpack_from('<4I', raw, 0)
    if magic not in (0xF0000004, 0xF0000005):
        return None
    out = bytearray()
    pos, size = 16, first
    while True:
        if size <= 0 or pos + size > len(raw):
            break
        try:
            out += zlib.decompressobj().decompress(raw[pos:pos + size])
        except Exception:
            break
        pos += size
        if len(out) >= total or pos + 4 > len(raw):
            break
        size = struct.unpack_from('<I', raw, pos)[0]
        pos += 4
    return bytes(out)


def main():
    open(LOG, 'w', encoding='utf-8').close()
    log('# TTF hunt started')

    # 1) binaries
    for root in (os.path.join(GAME, 'binaries'), os.path.join(GAME, 'binaries_dx12')):
        if not os.path.isdir(root):
            continue
        for n in sorted(os.listdir(root)):
            p = os.path.join(root, n)
            if not os.path.isfile(p):
                continue
            blob = open(p, 'rb').read()
            hits = []
            scan(blob, n, hits)
            log('binaries %-40s %10d  hits=%d' % (n, len(blob), len(hits)))

    # 2) bundles (decompressed) -- skip nothing, this is the whole point
    files = [n for n in sorted(os.listdir(BUNDLE)) if not n.endswith('.stream')]
    log('# scanning %d bundle files' % len(files))
    for k, n in enumerate(files):
        p = os.path.join(BUNDLE, n)
        if not os.path.isfile(p):
            continue
        data = read_bundle(p)
        if not data:
            continue
        hits = []
        scan(data, n, hits)
        if hits or k % 200 == 0:
            log('%6d/%d %-32s %12d  hits=%d' % (k, len(files), n, len(data), len(hits)))

    # 3) .stream files, raw
    streams = [n for n in sorted(os.listdir(BUNDLE)) if n.endswith('.stream')]
    log('# scanning %d stream files' % len(streams))
    for n in streams:
        p = os.path.join(BUNDLE, n)
        blob = open(p, 'rb').read()
        hits = []
        scan(blob, n, hits)
        log('stream %-40s %12d  hits=%d' % (n, len(blob), len(hits)))

    log('# TTF hunt finished')


if __name__ == '__main__':
    main()
