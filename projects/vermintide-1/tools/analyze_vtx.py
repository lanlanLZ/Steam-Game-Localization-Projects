"""Analyse a captured vertex buffer to recover text quads and atlas UV rects.

The probe dumps raw vertex data; this works out the layout, groups vertices into
quads, and reports the UV rectangles.  When the dump belongs to a known string
the UV sequence gives the codepoint -> atlas rect mapping directly.

Usage:
    python analyze_vtx.py <dump.bin> <stride> [--text "PLAY"]
"""
import struct
import sys


def read_floats(blob, stride):
    n = len(blob) // stride if stride else 0
    rows = []
    for i in range(n):
        off = i * stride
        if off + stride > len(blob):
            break
        count = stride // 4
        rows.append(struct.unpack_from('<%df' % count, blob, off))
    return rows


def layout_candidates(stride):
    """(name, uv_index) candidates for common vertex layouts."""
    n = stride // 4
    out = []
    if n >= 4:
        out.append(('pos2+uv2', (n - 2, n - 1)))
    if n >= 5:
        out.append(('pos3+uv2', (n - 2, n - 1)))
    if n >= 6:
        out.append(('pos3+col+uv2', (n - 2, n - 1)))
    if n >= 8:
        out.append(('pos3+nrm3+uv2', (n - 2, n - 1)))
    return out


def uvs_ok(rows, uv_idx):
    for r in rows:
        u, v = r[uv_idx[0]], r[uv_idx[1]]
        if not (-0.001 <= u <= 1.001 and -0.001 <= v <= 1.001):
            return False
    return True


def analyse(blob, stride, text=None):
    rows = read_floats(blob, stride)
    if not rows:
        print('empty dump')
        return 1
    print('stride=%d  vertices=%d  floats/vertex=%d' % (stride, len(rows), stride // 4))
    for name, uv_idx in layout_candidates(stride):
        if not uvs_ok(rows, uv_idx):
            continue
        print('  layout %-14s UV in [0,1] for all vertices' % name)
        us = [r[uv_idx[0]] for r in rows]
        vs = [r[uv_idx[1]] for r in rows]
        print('    u range %.4f..%.4f   v range %.4f..%.4f'
              % (min(us), max(us), min(vs), max(vs)))
        # which power-of-two atlas size makes the UVs land on integers?
        for dim in (256, 512, 1024, 2048):
            errs = []
            for r in rows:
                for k in (0, 1):
                    val = r[uv_idx[k]] * dim
                    errs.append(abs(val - round(val)))
            mean = sum(errs) / len(errs)
            if mean < 0.02:
                print('    snaps to %dpx atlas (mean error %.4f)' % (dim, mean))
        # group into quads of 4 and report distinct rects
        quads = []
        for i in range(0, len(rows) - 3, 4):
            g = rows[i:i + 4]
            qu = [r[uv_idx[0]] for r in g]
            qv = [r[uv_idx[1]] for r in g]
            quads.append((min(qu), min(qv), max(qu) - min(qu), max(qv) - min(qv)))
        print('    quads: %d' % len(quads))
        for q in quads[:12]:
            print('      uv rect = (%.4f, %.4f, %.4f, %.4f)  px@1024 = (%d,%d,%d,%d)'
                  % (q[0], q[1], q[2], q[3],
                     round(q[0] * 1024), round(q[1] * 1024),
                     round(q[2] * 1024), round(q[3] * 1024)))
        if text:
            chars = [c for c in text if c.strip()]
            print('    text="%s" (%d glyphs) vs %d quads' % (text, len(chars), len(quads)))
            for ch, q in zip(chars, quads):
                print('      %r -> px(%.0f,%.0f,%.0f,%.0f)'
                      % (ch, q[0] * 1024, q[1] * 1024, q[2] * 1024, q[3] * 1024))
        return 0
    print('  no layout matched: this is probably not a text vertex buffer')
    return 1


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    blob = open(argv[1], 'rb').read()
    stride = int(argv[2])
    text = None
    if '--text' in argv:
        text = argv[argv.index('--text') + 1]
    return analyse(blob, stride, text)


if __name__ == '__main__':
    sys.exit(main(sys.argv))
