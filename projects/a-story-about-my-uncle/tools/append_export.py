"""Append one rebuilt export to the end of a package and repoint its export row.

The engine only tolerates a rebuilt package while no *existing* object's data
moves by more than ~56 bytes, so everything else must stay byte identical:
we append the new blob after the last object and only rewrite that object's
own export row, then re-chunk / re-compress the whole file.

usage:  python append_export.py <orig.upk> <new_blob.bin> <export_index> <out.upk>
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '02_工具与依赖', 'lzokay_pkg'))

import lzokay
import ue3pkg2 as U

BLOCK = 0x20000
TAG = 0x9E2A83C1


def build(orig_path, blob, export_index, out_path, log=print):
    p0 = U.Pkg(orig_path)
    full = bytearray(p0.data[:p0.base]) + bytearray(p0.logical)

    e0 = p0.exports[export_index]
    new_off = len(full)
    full += blob

    pos = e0['table_off'] + p0.base
    struct.pack_into('<i', full, pos + 32, len(blob))
    struct.pack_into('<i', full, pos + 36, new_off)
    log('export %d: %d bytes -> offset %d (was %d)' % (export_index, len(blob), new_off, e0['ser_off']))

    data_end = len(full)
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

    i = p0.data.find(struct.pack('<iiii', *p0.chunks[0]), 0, 8192)
    assert i >= 0
    for k, (uo, us, co, cs) in enumerate(new_chunks):
        struct.pack_into('<iiii', prefix, i + 16 * k, uo, us, co, cs)

    out = bytes(prefix) + bytes(body)
    assert len(out) == cursor, (len(out), cursor)
    with open(out_path, 'wb') as f:
        f.write(out)
    log('wrote %s (%d bytes)' % (out_path, len(out)))

    chk = U.Pkg(out_path)
    e = chk.exports[export_index]
    assert e['ser_off'] == new_off and e['ser_size'] == len(blob), (e['ser_off'], e['ser_size'])
    assert len(chk.logical) == data_end - p0.base
    log('verify ok: size %d chunks %d logical %d' % (chk.size, len(chk.chunks), len(chk.logical)))
    return chk


if __name__ == '__main__':
    orig, blob_path, idx, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    with open(blob_path, 'rb') as f:
        data = f.read()
    build(orig, data, idx, out)
