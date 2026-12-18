# -*- coding: utf-8 -*-
"""Decode the bulk-data header that precedes the Ogg payload in SoundNodeWave blobs."""
import os, sys, struct, glob

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '02_工具与依赖', '01_Python', 'lzokay_pkg'))
import patch_subs as P
import ue3pkg2 as U

maps = sorted(glob.glob(os.path.join(HERE, '..', '01_原版备份', '_backup_poc', '*.upk')))
rows = []
for mp in maps:
    p = U.Pkg(mp)
    P.NAME_TABLE = p.names
    P.NONE_IDX = p.names.index('None')
    for idx, e in enumerate(p.exports):
        if p.class_name(e) != 'SoundNodeWave':
            continue
        s = p.lo(e['ser_off'])
        blob = bytes(p.logical[s:s + e['ser_size']])
        tags, end = P.read_tags(blob, 4)
        trailer = blob[end:]
        tabs = e['ser_off'] + end       # absolute logical offset of trailer
        ogg = trailer.find(b'OggS')
        fields = []
        for k in range(0, min(len(trailer), 48), 4):
            v = struct.unpack_from('<i', trailer, k)[0]
            rel = v - tabs
            fields.append('+%02d:%d(%+d)' % (k, v, rel) if -100000 < rel < 100000 else '+%02d:%d' % (k, v))
        rows.append((os.path.basename(mp), idx, p.export_name(e), tabs, end, len(trailer), ogg, fields))

bad = 0
for r in rows:
    name, idx, en, tabs, end, tl, ogg, fields = r
    if idx < 0:
        continue
    flag = '' if (ogg == 32 and fields[3].endswith('(+16)') and fields[7].endswith('(+32)')) else '  <<< DIFF'
    if flag:
        bad += 1
    print('%-24s #%-3d trailerAbs=%-8d tags=%-6d trailer=%-7d ogg@%-4d %s%s' %
          (name, idx, tabs, end, tl, ogg, ' '.join(fields[:8]), flag))
print('rows', len(rows), 'unexpected', bad)
