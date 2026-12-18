# -*- coding: utf-8 -*-
"""Independent structural verifier for a repacked UE3 seekfree package.

Checks: chunk table, chunk headers, per-block LZO decode, chain continuity,
file-size agreement, and compares decoded logical stream to the original.
"""
import struct
import sys

sys.path.insert(0, r'__TOOLS_DIR__/01_Python/lzokay_pkg')
import lzokay

TAG = 0x9E2A83C1
BLOCK = 0x20000
BASE = 793
TABLE_OFF = 117
NCHUNK = 10


def parse(path):
    d = open(path, 'rb').read()
    chunks = [struct.unpack_from('<iiii', d, TABLE_OFF + 16 * i) for i in range(NCHUNK)]
    print('file', path, len(d))
    out = []
    for i, (uo, us, co, cs) in enumerate(chunks):
        hdr = [struct.unpack_from('<iiii', d, co)[0:4]]
        tag, bsz, sc, su = hdr[0]
        n = (su + BLOCK - 1) // BLOCK
        pairs = [struct.unpack_from('<ii', d, co + 16 + 8 * j) for j in range(n)]
        data_at = co + 16 + 8 * n
        end = data_at + sum(p[0] for p in pairs)
        ok = (tag == TAG and bsz == BLOCK and sum(p[0] for p in pairs) == sc
              and sum(p[1] for p in pairs) == su and sc + 16 + 8 * n == cs)
        print(' chunk %d uo=%d us=%d co=%d cs=%d hdr(n=%d sc=%d su=%d) data=%d end=%d %s'
              % (i, uo, us, co, cs, n, sc, su, data_at, end, 'OK' if ok else 'BAD'))
        # decode blocks
        pos = data_at
        dec = b''
        for (bc, bu) in pairs:
            blob = d[pos:pos + bc]
            pos += bc
            if bc == bu:
                dec += blob
            else:
                dec += lzokay.decompress(blob, bu)
        assert len(dec) == us, (i, len(dec), us)
        out.append(dec)
    # chain check
    for i in range(NCHUNK - 1):
        uo, us, co, cs = chunks[i]
        assert uo + us == chunks[i + 1][0], ('chain', i)
        assert co + cs == chunks[i + 1][2], ('file chain', i)
    assert chunks[-1][2] + chunks[-1][3] == len(d), ('filesize', chunks[-1][2] + chunks[-1][3], len(d))
    logical = d[:BASE] + b''.join(out)
    return logical


def main():
    orig = parse(sys.argv[1])
    mine = parse(sys.argv[2])
    print('logical', len(orig), len(mine), 'identical:', orig == mine)
    if orig != mine:
        for i in range(min(len(orig), len(mine))):
            if orig[i] != mine[i]:
                print('first diff at', i)
                break


if __name__ == '__main__':
    main()
