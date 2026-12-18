"""Move a rebuilt font object to the very end of the package.

The engine tolerates a rebuilt package only while no existing object's data
shifts by more than ~56 bytes.  Growing the font in place violates that, so we
keep every original object at its original offset (pages are overwritten in
place, same length) and append the new font blob after the last object, then
point the font's export entry at it.

usage:  python make_append.py <built_patched.upk> <out.upk>
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '02_工具与依赖', 'lzokay_pkg'))

import lzokay
import ue3pkg2 as U

ORIG = os.path.join(HERE, '..', '01_原版备份', '_backup_poc', 'Startup_LOC_INT.upk')
FONT_EXPORT = 36
PAGE_EXPORTS = [247, 248, 249, 250]
BLOCK = 0x20000
TAG = 0x9E2A83C1


def main(src, dst):
    p0 = U.Pkg(ORIG)
    p2 = U.Pkg(src)

    full = bytearray(p0.data[:p0.base]) + bytearray(p0.logical)

    for idx in PAGE_EXPORTS:
        e0, e2 = p0.exports[idx], p2.exports[idx]
        blob = p2.logical[p2.lo(e2['ser_off']): p2.lo(e2['ser_off']) + e2['ser_size']]
        assert len(blob) == e0['ser_size'], (idx, len(blob), e0['ser_size'])
        pos = p0.base + p0.lo(e0['ser_off'])
        full[pos:pos + len(blob)] = blob

    fe2 = p2.exports[FONT_EXPORT]
    font_blob = p2.logical[p2.lo(fe2['ser_off']): p2.lo(fe2['ser_off']) + fe2['ser_size']]
    new_off = len(full)
    full += font_blob
    e0 = p0.exports[FONT_EXPORT]
    pos = e0['table_off'] + p0.base
    struct.pack_into('<i', full, pos + 32, len(font_blob))
    struct.pack_into('<i', full, pos + 36, new_off)
    data_end = len(full)
    print('font blob %d -> offset %d, package end %d (was %d)'
          % (len(font_blob), new_off, data_end, len(p0.data)))

    # ---- rebuild the compressed chunk stream
    raw_end = p0.chunks[0][2]
    prefix = bytearray(p0.data[:raw_end])
    starts = [c[0] for c in p0.chunks]
    bounds = starts[1:] + [data_end]
    body = bytearray()
    cursor = raw_end
    new_chunks = []
    for k, uo in enumerate(starts):
        us = bounds[k] - uo
        data = bytes(full[uo:uo + us])
        blocks = [data[i:i + BLOCK] for i in range(0, len(data), BLOCK)]
        comp = [lzokay.compress(b) for b in blocks]
        hdr = struct.pack('<IIII', TAG, BLOCK, 0, us)
        for c, b in zip(comp, blocks):
            hdr += struct.pack('<II', len(c), len(b))
        co = cursor
        cs = len(hdr) + sum(len(c) for c in comp)
        new_chunks.append((uo, us, co, cs))
        body += hdr
        for c in comp:
            body += c
        cursor = co + cs

    i = p0.data.find(struct.pack('<iiii', *p0.chunks[0]), 0, 4096)
    assert i >= 0
    for k, (uo, us, co, cs) in enumerate(new_chunks):
        struct.pack_into('<iiii', prefix, i + 16 * k, uo, us, co, cs)

    out = bytes(prefix) + bytes(body)
    assert len(out) == cursor, (len(out), cursor)
    with open(dst, 'wb') as f:
        f.write(out)
    print('wrote', dst, len(out))

    chk = U.Pkg(dst)
    e = chk.exports[FONT_EXPORT]
    print('verify: size %d hdr %d chunks %d logical %d font ser_off %d ser_size %d'
          % (chk.size, chk.headers_size, len(chk.chunks), len(chk.logical),
             e['ser_off'], e['ser_size']))
    assert e['ser_off'] == new_off and e['ser_size'] == len(font_blob)
    assert len(chk.logical) == data_end - p0.base


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
