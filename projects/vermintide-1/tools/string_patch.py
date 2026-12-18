"""Equal-length string replacement inside Vermintide bundle files.

The localisation blob stores NUL-terminated strings back to back, so a
replacement must keep the exact byte length (pad with spaces, which the
renderer draws as blank).  Any length change would shift every following
string.

Bundle *patch* files use magic 0xF0000005 instead of 0xF0000004; the original
magic is preserved on write.

Usage:
    python string_patch.py --out <dir> [--file <bundle>] "PLAY|鼠 " "OPTIONS|中文 " ...

Without --file the main strings bundle is used.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle

G = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\bundle"
DEFAULT = os.path.join(G, 'ab0abf5ac607baf5')


def main(argv):
    outdir = None
    target = DEFAULT
    pairs = []
    i = 1
    while i < len(argv):
        if argv[i] == '--out':
            outdir = argv[i + 1]; i += 2
        elif argv[i] == '--file':
            target = argv[i + 1]; i += 2
        elif argv[i] == '--level':
            i += 2
        else:
            pairs.append(argv[i]); i += 1
    if not outdir or not pairs:
        print(__doc__)
        return 2
    raw = open(target, 'rb').read()
    magic = struct.unpack_from('<I', raw, 0)[0]
    data, _ = read_bundle(target)
    data = bytearray(data)
    print('%s  magic=%#x  %d bytes decompressed' % (os.path.basename(target), magic, len(data)))
    for spec in pairs:
        old, _, new = spec.partition('|')
        ob = old.encode('utf-8')
        nb = new.encode('utf-8')
        if len(ob) != len(nb):
            print('LENGTH MISMATCH for %r: old=%d new=%d bytes' % (old, len(ob), len(nb)))
            return 1
        needle = ob + b'\x00'
        count = data.count(needle)
        if count == 0:
            print('  skip  %-24r (not found)' % old)
            continue
        start = 0
        for _ in range(count):
            pos = data.find(needle, start)
            data[pos:pos + len(nb)] = nb
            start = pos + len(needle)
        print('  ok    %-24r -> %-16r x%d' % (old, new, count))
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, os.path.basename(target))
    size = write_bundle(dst, bytes(data), level=9, magic=magic)
    back, _ = read_bundle(dst)
    ok = back == bytes(data)
    print('wrote %s (%d bytes) magic=%#x round-trip=%s'
          % (dst, size, struct.unpack_from('<I', open(dst, 'rb').read(), 0)[0],
             'OK' if ok else 'FAILED'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
