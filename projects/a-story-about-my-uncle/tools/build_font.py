import os
# -*- coding: utf-8 -*-
"""Build a CJK replacement for ASAMUSubtitleFont and repack Startup_LOC_INT.upk.

Stage 1 (proof of concept): glyph set is a small test set; pages keep their
original dimensions so the only export that changes size is the font itself.

Pipeline:
  rasterize TTF -> pack glyphs into the 4 existing page sizes -> DXT5 encode
  rebuild font export (plain UFont, IsRemapped=1 + CharRemap)
  repack package: new export data offsets + recompressed LZO chunks
"""
import sys, os, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
from ue3pkg2 import Pkg
from ttf_raster import Rasterizer
import lzokay
from dxt5 import dxt5_encode, dxt5_decode_alpha, write_bmp

# Always rebuild from the pristine backup, never from whatever is currently
# installed in the game folder (a stale install silently poisoned an earlier run).
GAME = r'__PROJECT_ROOT__/01_原版备份/_backup_poc/Startup_LOC_INT.upk'
FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work', 'SourceHanSansSC-Regular.ttf')
OUT_DIR = r'__PROJECT_ROOT__\work'
os.makedirs(OUT_DIR, exist_ok=True)

FONT_EXPORT = 36
PAGE_EXPORTS = [247, 248, 249, 250]
GLYPH_PX = 20
SS = 4
TAG = 0x9E2A83C1
BLOCK = 0x20000


def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]


class ShelfPacker(object):
    def __init__(self, pages):
        self.pages = [dict(p, x=1, y=1, shelf_h=0) for p in pages]

    def place(self, gw, gh):
        for pg in self.pages:
            if pg['x'] + gw + 1 <= pg['w'] and pg['y'] + gh + 1 <= pg['h']:
                x, y = pg['x'], pg['y']
                pg['x'] += gw + 1
                pg['shelf_h'] = max(pg['shelf_h'], gh)
                return pg, x, y
            if pg['x'] > 1 and pg['y'] + pg['shelf_h'] + gh + 1 <= pg['h']:
                pg['x'] = 1
                pg['y'] += pg['shelf_h'] + 1
                pg['shelf_h'] = gh
                x, y = pg['x'], pg['y']
                pg['x'] += gw + 1
                return pg, x, y
        return None, None, None


def build_charset():
    base = [chr(c) for c in range(0x20, 0x7f)]
    if '--ascii-only' in sys.argv:
        return base
    text = ''
    # also pull every character used by the translation files so the atlas
    # always covers the text we are about to ship.
    import glob
    import json as _json
    for path in sorted(glob.glob(os.path.join(OUT_DIR, 'subs*.json'))):
        try:
            with open(path, encoding='utf-8') as f:
                for v in _json.load(f).values():
                    text += v
        except Exception as exc:
            print('  (skip %s: %s)' % (os.path.basename(path), exc))
    punct = '，。！？：；（）“”《》、…—·'
    limit = os.environ.get('MAX_CHARS')
    if limit:
        text = text[:int(limit)]
    seen, out = set(), []
    for ch in base + list(text) + list(punct):
        if ch not in seen:
            seen.add(ch)
            out.append(ch)
    pad_to = int(os.environ.get('PAD_TO', '0'))
    if pad_to:
        i = 0
        while len(out) < pad_to:
            cp = 0xE000 + i
            i += 1
            if chr(cp) not in seen:
                seen.add(chr(cp))
                out.append(chr(cp))
    if '--exact-shape' in sys.argv and '--single' not in sys.argv:
        # pad to exactly 346 code points per resolution group so the rebuilt
        # font object keeps the original byte length (and every export offset).
        i = 0
        while len(out) < 346:
            cp = 0xE000 + i
            i += 1
            if chr(cp) not in seen:
                seen.add(chr(cp))
                out.append(chr(cp))
    return out


def main():
    nop = '--nop' in sys.argv
    raw = '--raw' in sys.argv
    keep_pages = '--keep-pages' in sys.argv   # new font, ORIGINAL page pixels
    keep_font = '--keep-font' in sys.argv     # original font, NEW page pixels
    pad_font = '--pad-font' in sys.argv       # zero-pad new font blob to the original length
    rawblocks = '--rawblocks' in sys.argv    # keep chunk headers but store every block uncompressed
    p = Pkg(GAME)
    raster = Rasterizer(FONT_PATH)

    fe = p.exports[FONT_EXPORT]
    font_blob = p.logical[p.lo(fe['ser_off']): p.lo(fe['ser_off']) + fe['ser_size']]
    o = 4
    tags = []
    while True:
        name = p.names[i32(font_blob, o)]
        if name == 'None':
            none_tag = font_blob[o:o + 8]
            o += 8
            break
        size = i32(font_blob, o + 16)
        tags.append(dict(header=font_blob[o:o + 24], name=name, payload=font_blob[o + 24:o + 24 + size]))
        o += 24 + size
    print('font props:', [t['name'] for t in tags], 'remap offset', o)
    tag_by_name = {t['name']: t for t in tags}

    page_info = []
    for idx in PAGE_EXPORTS:
        e = p.exports[idx]
        blob = p.logical[p.lo(e['ser_off']): p.lo(e['ser_off']) + e['ser_size']]
        sx, sy = i32(blob, 28), i32(blob, 56)
        # pixels start at 305: the trailing 56 bytes are a cache/bulk descriptor
        # (SizeX, SizeY, GUID, ...) that must be preserved verbatim.
        hdr = e['ser_size'] - sx * sy - 56
        assert hdr == 305, (idx, e['ser_size'], sx, sy, hdr)
        page_info.append(dict(idx=idx, sx=sx, sy=sy, hdr=hdr,
                              trailer=blob[hdr + sx * sy:], blob=blob))
        print('page', idx, p.export_name(e), 'size', e['ser_size'], 'dims', sx, sy, 'hdr', hdr)

    # ---- resolution groups.
    # MultiFont layout (verified from the original asset): Characters holds
    # ResolutionTestTable.Num() copies of the glyph list, and a code point maps to
    # index = CharRemap[cp] + resolution_index * (Characters.Num() / groups).
    single = '--single' in sys.argv
    triple = '--triple' in sys.argv
    if single or triple:
        # one atlas, one fixed pixel size.  'triple' keeps the original three
        # resolution groups (so the engine can pick any index) but points all
        # three at the very same glyph records.
        groups = 3 if triple else 1
        GROUPS = [(int(os.environ.get('FONT_PX', '13')), [0, 1, 2, 3])] * groups
    else:
        GROUPS = [(11, [0]), (16, [1]), (20, [2, 3])]
    spec = os.environ.get('GROUPS')
    if spec:
        GROUPS = []
        for part in spec.split(';'):
            px, pages = part.split(':')
            GROUPS.append((int(px), [int(x) for x in pages.split(',')]))
    print('GROUPS', GROUPS)
    charset = build_charset()
    pages = [bytearray(pi['sx'] * pi['sy']) for pi in page_info]
    records = []          # group-major: (cp, x, y, w, h, page_index, vo)
    for r, (px, page_ids) in enumerate(GROUPS):
        packer = ShelfPacker([dict(w=page_info[k]['sx'], h=page_info[k]['sy'], index=k) for k in page_ids])
        cnt = 0
        for ch in charset:
            # placeholder code points (private use) keep the record count but
            # share a single empty slot so they cost no atlas space
            if 0xE000 <= ord(ch) <= 0xF8FF:
                records.append((ord(ch), 0, 0, 2, 2, page_ids[0], 0))
                continue
            if ch == ' ':
                hh = max(6, px - 2)
                g = dict(w=3, h=hh, alpha=bytes(3 * hh), ink_top=0)
            else:
                g = raster.render(ch, px, ss=SS)
            if g is None or g['w'] <= 0 or g['h'] <= 0:
                continue
            pg, x, y = packer.place(g['w'], g['h'])
            if pg is None:
                print('  !! no space for', ch, 'at px', px)
                continue
            k = pg['index']
            pw = page_info[k]['sx']
            for yy in range(g['h']):
                off = (y + yy) * pw + x
                pages[k][off:off + g['w']] = g['alpha'][yy * g['w']:(yy + 1) * g['w']]
            records.append((ord(ch), x, y, g['w'], g['h'], k, g['ink_top']))
            cnt += 1
        print('group r=%d px=%d glyphs=%d pages=%s' % (r, px, cnt, page_ids))
    per_group = len(records) // len(GROUPS)
    print('glyphs', len(records), '/ charset', len(charset), 'per group', per_group,
          'pages used', sorted(set(r[5] for r in records)))

    chars = bytearray(struct.pack('<i', len(records)))
    for (cp, x, y, w, h, k, vo) in records:
        chars += struct.pack('<iiiiB', x, y, w, h, k) + struct.pack('<i', vo)
    tex = bytearray(struct.pack('<i', len(PAGE_EXPORTS)))
    for idx in PAGE_EXPORTS:
        tex += struct.pack('<i', idx + 1)

    def rebuild(name, payload):
        t = tag_by_name[name]
        hdr = bytearray(t['header'])
        struct.pack_into('<i', hdr, 16, len(payload))
        return bytes(hdr) + bytes(payload)

    out_font = bytearray(font_blob[:4])
    for t in tags:
        if t['name'] == 'Characters':
            out_font += rebuild('Characters', chars)
        elif t['name'] == 'Textures':
            out_font += rebuild('Textures', tex)
        elif t['name'] == 'ResolutionTestTable' and single:
            # one group, one reference resolution: the engine always picks this
            # entry, so the subtitle text keeps one fixed pixel size.
            payload = struct.pack('<i', 1) + struct.pack('<f', 1080.0)
            out_font += rebuild('ResolutionTestTable', payload)
        else:
            out_font += t['header'] + t['payload']
    out_font += none_tag
    remap = bytearray(struct.pack('<i', per_group))
    for i in range(per_group):
        remap += struct.pack('<HH', records[i][0], i)
    out_font += remap
    print('new font blob', len(out_font), 'old', len(font_blob))

    new_pages = {}
    for k, pi in enumerate(page_info):
        enc = dxt5_encode(bytes(pages[k]), pi['sx'], pi['sy'])
        new_pages[pi['idx']] = pi['blob'][:pi['hdr']] + enc + pi['trailer']
        print('page', pi['idx'], 'export', len(new_pages[pi['idx']]), 'pixels', len(enc))

    if '--white-pages' in sys.argv:
        for pi in page_info:
            npix = pi['sx'] * pi['sy']
            new_pages[pi['idx']] = pi['blob'][:pi['hdr']] + b'\xff' * npix + pi['trailer']
        print('*** white-pages: every page filled opaque white (glyphs become solid blocks)')

    for k, pi in enumerate(page_info):
        enc = new_pages[pi['idx']]
        dec = dxt5_decode_alpha(enc[pi['hdr']:pi['hdr'] + pi['sx'] * pi['sy']], pi['sx'], pi['sy'])
        srcp = pages[k]
        err = max(abs(x - y) for x, y in zip(dec, srcp)) if srcp else 0
        mean = sum(abs(x - y) for x, y in zip(dec, srcp)) / max(1, len(srcp))
        print('  page %d dxt5 roundtrip max_err %d mean %.2f' % (pi['idx'], err, mean))
        write_bmp(os.path.join(OUT_DIR, 'page_%d.bmp' % pi['idx']), dec, pi['sx'], pi['sy'], scale=2)

    if nop or raw:
        print('*** NOP mode: original font object and pages kept, only repacking')
        out_font = font_blob
        new_pages = {pi['idx']: pi['blob'] for pi in page_info}
    if keep_pages:
        print('*** keep-pages: new font object, original page pixels')
        new_pages = {pi['idx']: pi['blob'] for pi in page_info}
    if keep_font:
        print('*** keep-font: original font object, new page pixels')
        out_font = font_blob
    if pad_font and not (keep_font or nop or raw):
        before = len(out_font)
        out_font = bytes(out_font) + b'\x00' * (len(font_blob) - len(out_font))
        print('*** pad-font: %d -> %d bytes (original export length) so no export shifts' % (before, len(out_font)))

    # ---------------- rebuild absolute logical image
    full = bytearray(p.data[:p.base])
    full += p.logical[:p.headers_size - p.base]
    assert len(full) == p.headers_size, (len(full), p.headers_size)

    pieces = []
    off = p.headers_size
    new_offsets = {}
    for i, e in enumerate(p.exports):
        if i == FONT_EXPORT:
            blob = bytes(out_font)
        elif i in new_pages:
            blob = new_pages[i]
        else:
            blob = p.logical[p.lo(e['ser_off']):p.lo(e['ser_off']) + e['ser_size']]
        # relocate absolute self-references baked into the object header
        # (texture pages carry two: bulk descriptor + pixel data start)
        old_abs = e['ser_off']
        if old_abs and len(blob) > 320:
            head = bytearray(blob[:320])
            moved = False
            for j in range(0, 316):
                v = struct.unpack_from('<I', head, j)[0]
                if old_abs + 4 <= v <= old_abs + 400:
                    struct.pack_into('<I', head, j, off + (v - old_abs))
                    moved = True
            if moved:
                blob = bytes(head) + blob[320:]
        new_offsets[i] = (off, len(blob))
        pieces.append(blob)
        off += len(blob)
        shrink = os.environ.get('SHRINK')
        if shrink and i == int(os.environ.get('SHRINK_AT', '247')):
            n = int(shrink)
            d = d[:-n]
            pieces = [d]
            off += len(d)
            continue
        gap_at = os.environ.get('GAP_AT')
        if gap_at and i == int(gap_at):
            g = int(os.environ.get('GAP', '0'))
            pieces.append(bytes(g))
            off += g
        if i == FONT_EXPORT and os.environ.get('GAP'):
            g = int(os.environ['GAP'])
            pieces.append(bytes(g))
            off += g
    data_end = off
    if '--pad-tail' in sys.argv:
        target = len(p.logical) + p.base
        if data_end < target:
            pieces.append(bytes(target - data_end))
            data_end = target
            print('padded tail to original absolute size', target)
    print('data region', p.headers_size, '->', data_end, 'old end', len(p.logical) + p.base)

    # patch export table in place
    for i, e in enumerate(p.exports):
        pos = e['table_off'] + p.base
        so, ss = new_offsets[i]
        struct.pack_into('<i', full, pos + 32, ss)
        struct.pack_into('<i', full, pos + 36, so)
    for blob in pieces:
        full += blob
    if os.environ.get('GAP_TAIL'):
        full += bytes(int(os.environ['GAP_TAIL']))
        data_end = len(full)
    print('new absolute size', len(full))

    # ---------------- chunk table
    pat = struct.pack('<iiii', *p.chunks[0])
    i = p.data.find(pat, 0, 4096)
    assert i >= 0, 'chunk table not found'
    for k in range(len(p.chunks)):
        assert struct.unpack_from('<iiii', p.data, i + 16 * k) == tuple(p.chunks[k]), k
    chunk_table_off = i
    print('chunk table at', chunk_table_off, 'entries', len(p.chunks))
    raw_end = p.chunks[0][2]
    # File prefix must be the ORIGINAL file bytes (they contain the texture-allocation
    # block that sits between base and the first chunk; it is NOT part of the logical
    # image, so taking full[:raw_end] would clobber it with name-table bytes).
    prefix = bytearray(p.data[:raw_end])

    old_start = [c[0] for c in p.chunks]
    bounds = old_start[1:] + [data_end]
    body = bytearray()
    cursor = raw_end
    new_chunks = []
    for k, uo in enumerate(old_start):
        us = bounds[k] - uo
        data = bytes(full[uo:uo + us])
        if raw:
            co = cursor
            cs = us
            new_chunks.append((uo, us, co, cs))
            body += data
            cursor = co + cs
            continue
        blocks = [data[j:j + BLOCK] for j in range(0, len(data), BLOCK)]
        comp = []
        for b in blocks:
            if rawblocks:
                comp.append(b)
                continue
            try:
                c = lzokay.compress(b)
            except Exception:
                c = b
            if len(c) >= len(b) or len(b) == 0:
                c = b
            comp.append(c)
        hdr = bytearray(struct.pack('<IIII', TAG, BLOCK, sum(len(c) for c in comp), sum(len(b) for b in blocks)))
        for c, b in zip(comp, blocks):
            hdr += struct.pack('<II', len(c), len(b))
        co = cursor
        # CompressedSize counts the chunk header as well: parser checks co+cs==next co
        cs = len(hdr) + sum(len(c) for c in comp)
        new_chunks.append((uo, us, co, cs))
        body += hdr
        for c in comp:
            body += c
        cursor = co + cs
    for k, (uo, us, co, cs) in enumerate(new_chunks):
        struct.pack_into('<iiii', prefix, chunk_table_off + 16 * k, uo, us, co, cs)

    # header end may move: patch headers_size field in summary (f38 @ summary offset?)
    variant = ('triple' if triple else ('single' if single else ('exact' if '--exact-shape' in sys.argv else ('nop' if nop else ('fontonly' if keep_pages else ('pagesonly' if keep_font else ('padded' if pad_font else 'patched')))))))
    if raw:
        variant += '_raw'
    elif rawblocks:
        variant += '_rawblocks'
    if '--ascii-only' in sys.argv:
        variant += '_ascii'
    if '--white-pages' in sys.argv:
        variant += '_white'
    out_path = os.path.join(OUT_DIR, 'Startup_LOC_INT_%s.upk' % variant)
    with open(out_path, 'wb') as f:
        f.write(prefix)
        f.write(body)
    print('wrote', out_path, os.path.getsize(out_path))

    # ---------------- verify by re-parsing
    q = Pkg(out_path)
    print('verify:', q.summary_line())
    bad = 0
    prev_end = q.headers_size
    for e in q.exports:
        if e['ser_off'] != prev_end:
            bad += 1
        prev_end = e['ser_off'] + e['ser_size']
    print('contiguity breaks', bad, 'last end', prev_end)
    f2 = q.exports[FONT_EXPORT]
    print('font export class', q.class_name(f2), 'size', f2['ser_size'], 'name', q.export_name(f2))
    for idx in PAGE_EXPORTS:
        e = q.exports[idx]
        b = q.logical[q.lo(e['ser_off']):q.lo(e['ser_off']) + e['ser_size']]
        print('  page', idx, 'size', e['ser_size'], 'SizeX', i32(b, 28), 'SizeY', i32(b, 56))


if __name__ == '__main__':
    main()
