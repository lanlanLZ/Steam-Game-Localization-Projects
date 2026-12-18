"""Rename font resources inside a bundle to hijack font selection.

Font resources are identified by (type_hash='font', name_hash).  If the engine
resolves a font by its name (e.g. one name per size in a family), then giving a
CJK-capable font the name of a Latin font makes the UI load the CJK one.

Plan per bundle:
  * every Latin font (<= 256 glyphs) gets its name_hash mangled (XOR 1) so it
    no longer answers to its old name;
  * each CJK font (thousands of glyphs) inherits one of those freed names,
    matched by closest pixel size.

Only the 8-byte name hash at font_id+8 changes, so the bundle layout is intact.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle, write_bundle
from font_parse_both import fonts_in

LATIN_MAX_GLYPHS = 400


def main(argv):
    outdir = argv[1]
    files = argv[2:]
    os.makedirs(outdir, exist_ok=True)
    for path in files:
        raw = open(path, 'rb').read()
        magic = struct.unpack_from('<I', raw, 0)[0]
        data, _ = read_bundle(path)
        buf = bytearray(data)
        fonts = fonts_in(data)
        latin = [f for f in fonts if f['count'] < LATIN_MAX_GLYPHS]
        cjk = [f for f in fonts if f['count'] >= LATIN_MAX_GLYPHS]
        if not latin or not cjk:
            print('%-26s latin=%d cjk=%d -> skipped'
                  % (os.path.basename(path), len(latin), len(cjk)))
            continue
        latin.sort(key=lambda f: f['font_size'])
        cjk.sort(key=lambda f: f['font_size'])
        print('%-26s latin=%s cjk=%s'
              % (os.path.basename(path),
                 [(int(f['font_size']), f['count']) for f in latin],
                 [(int(f['font_size']), f['count']) for f in cjk]))
        freed = []
        for f in latin:
            name_off = f['id_off'] + 8
            name = struct.unpack_from('<Q', buf, name_off)[0]
            freed.append((f['font_size'], name))
            struct.pack_into('<Q', buf, name_off, name ^ 1)
        for i, f in enumerate(cjk):
            if i >= len(freed):
                break
            target_size, target_name = freed[i]
            name_off = f['id_off'] + 8
            struct.pack_into('<Q', buf, name_off, target_name)
            print('      CJK %.0fpx/%d -> name of latin %.0fpx'
                  % (f['font_size'], f['count'], target_size))
        dst = os.path.join(outdir, os.path.basename(path))
        size = write_bundle(dst, bytes(buf), level=1, magic=magic)
        back, _ = read_bundle(dst)
        print('      -> %s (%d bytes) round-trip=%s'
              % (dst, size, 'OK' if back == bytes(buf) else 'FAIL'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
