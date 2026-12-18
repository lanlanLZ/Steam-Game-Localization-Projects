"""Which loaded packages carry the font resources the UI actually uses?

The atlas turned out to be a DXT5 texture duplicated across hundreds of
packages, so the earlier "edit one bundle" attempts very likely edited a copy
the engine never loads.  This takes the list of packages the game really opened
(from the probe log) and reports which of them contain a font resource named
gw_body_32 / gw_head_32 / gw_arial_16, with sizes -- i.e. the exact set that has
to be edited for a change to be guaranteed visible.
"""
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle
from swap_font_names import mur

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
LOG = os.path.join(GAME, "binaries", "d3d11.log")

NAMES = ['gw_body_20', 'gw_body_32', 'gw_body_64', 'gw_head_20', 'gw_head_32',
         'gw_head_64', 'gw_arial_16', 'gw_arial_32', 'arial', 'arial_14',
         'arial_16', 'arial_18']


def opened_packages():
    seen = set()
    pat = re.compile(r'\[file\] W \.\.\\bundle/([0-9a-f]{16}(?:\.patch_\d+|\.stream)?)')
    with open(LOG, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            m = pat.search(line)
            if m:
                seen.add(m.group(1))
    return {n for n in seen if not n.endswith('.stream')}


def main():
    want = {mur('materials/fonts/' + n): n for n in NAMES}
    ftype = struct.pack('<Q', mur('font'))
    ttype = struct.pack('<Q', mur('texture'))
    pkgs = sorted(opened_packages())
    print('packages opened by the game: %d' % len(pkgs))
    total = 0
    found = []
    for n in pkgs:
        p = os.path.join(BUNDLE, n)
        if not os.path.exists(p):
            continue
        try:
            data, _ = read_bundle(p)
        except Exception:
            continue
        if not data:
            continue
        fonts, texs = set(), set()
        for tag, pat, bucket in (('font', ftype, fonts), ('tex', ttype, texs)):
            i = 0
            while True:
                j = data.find(pat, i)
                if j < 0:
                    break
                i = j + 1
                nm = struct.unpack_from('<Q', data, j + 8)[0]
                if nm in want:
                    bucket.add(want[nm])
        if fonts or texs:
            found.append((n, sorted(fonts), sorted(texs), os.path.getsize(p)))
            total += 1
    for n, f, t, sz in found:
        print('%-30s %8.1f MB  font=%s  tex=%s' % (n, sz / 1048576.0, ','.join(f) or '-', ','.join(t) or '-'))
    print('loaded packages carrying these resources: %d' % total)
    return 0


if __name__ == '__main__':
    sys.exit(main())
