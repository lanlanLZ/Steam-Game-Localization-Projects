# -*- coding: utf-8 -*-
"""Count stale bulk pointers inside SoundNodeWave blobs of patched packages."""
import os, sys, struct, glob

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '02_工具与依赖', '01_Python', 'lzokay_pkg'))
import patch_subs as P
import ue3pkg2 as U

REL = os.path.join(HERE, '..', '..', '01_发布包', 'ASAMU', 'ASAMU_简体中文完整汉化_v1.3', 'files')

def audit(path):
    p = U.Pkg(path)
    P.NAME_TABLE = p.names
    P.NONE_IDX = p.names.index('None')
    tot = ok = 0
    bad_offs = []
    for idx, e in enumerate(p.exports):
        if p.class_name(e) != 'SoundNodeWave':
            continue
        s = p.lo(e['ser_off'])
        blob = bytes(p.logical[s:s + e['ser_size']])
        tags, end = P.read_tags(blob, 4)
        trailer = blob[end:]
        tabs = e['ser_off'] + end
        tot += 1
        if len(trailer) < 32:
            bad_offs.append((idx, 'short trailer'))
            continue
        f12 = struct.unpack_from('<i', trailer, 12)[0]
        f28 = struct.unpack_from('<i', trailer, 28)[0]
        ogg = trailer.find(b'OggS')
        if f12 == tabs + 16 and f28 == tabs + 32 and ogg == 32:
            ok += 1
        else:
            bad_offs.append((idx, 'f12 %+d f28 %+d ogg@%d' % (f12 - tabs, f28 - tabs, ogg)))
    return tot, ok, bad_offs

targets = [os.path.join(REL, 'Startup_LOC_INT.upk')]
targets += sorted(glob.glob(os.path.join(REL, 'Maps', '*.upk')))
for t in targets:
    tot, ok, bad = audit(t)
    print('%-26s sounds %-4d consistent %-4d stale %-4d %s' %
          (os.path.basename(t), tot, ok, tot - ok, bad[:3]))
