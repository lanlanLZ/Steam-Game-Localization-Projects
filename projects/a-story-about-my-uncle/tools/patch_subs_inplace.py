"""Zero-movement subtitle patch for *_LOC_INT.upk map packages.

The previous writer (patch_subs.py) re-laid every export from headers_size,
which changed every object's serial offset and size.  The game hangs on level
load with such packages, so this writer keeps the package byte-for-byte
identical in *layout*:

  * every object stays at its original ser_off / ser_size (no export-table
    rewrite, no relayout, chunk uncompressed offsets unchanged);
  * the rebuilt SoundNodeWave blob is forced to exactly its original length by
    padding the Chinese cue text with trailing spaces (invisible), and by using
    the dev-only SourceFilePath / SourceFileTimestamp strings as the 1-byte
    granularity trim/pad reservoir (they are never read at runtime);
  * only the chunk compressed sizes change, since the bytes changed.

Usage:
    python patch_subs_inplace.py <package.upk> -o out.upk [--dry]
"""
import glob
import json
import os
import struct
import sys

ASAMU = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
import lzokay
import patch_subs as P
from ue3pkg2 import Pkg

TAG = 0x9E2A83C1
BLOCK = 0x20000
WORK = os.path.join(ASAMU, 'work')
RESERVOIR = ('SourceFilePath', 'SourceFileTimestamp')


def none_tag():
    return struct.pack('<i', P.NONE_IDX) + b'\x00\x00\x00\x00'


def build_cues(payload, trans, pads):
    """Rebuild TArray<FSubtitleCue>; pads = {cue index: trailing spaces}."""
    cues = P.parse_cues(payload)
    out = bytearray(struct.pack('<i', len(cues)))
    for i, c in enumerate(cues):
        if c['text'] is None:
            raise SystemExit('cue without Text tag')
        text = trans.get(c['text'], c['text']) + ' ' * pads.get(i, 0)
        for t in c['tags']:
            head = bytearray(t['header'])
            if t['name'] == 'Text':
                pay = P.write_fstring(text)
                struct.pack_into('<i', head, 16, len(pay))
                out += head + pay
            elif t['name'] == 'Time':
                struct.pack_into('<i', head, 16, 4)
                out += head + struct.pack('<f', c['time'])
            else:
                raise SystemExit('unexpected cue tag %r' % t['name'])
        out += none_tag()
    return bytes(out), len(cues)


def build_localized(payload, trans, pads):
    """Rebuild LocalizedSubtitles array; only the INT entry gets translated."""
    entries = P.parse_localized(payload)
    out = bytearray(struct.pack('<i', len(entries)))
    total = 0
    for e in entries:
        for t in e['tags']:
            head = bytearray(t['header'])
            if t['name'] == 'LanguageExt':
                pay = P.write_fstring(e['lang'])
                struct.pack_into('<i', head, 16, len(pay))
                out += head + pay
            elif t['name'] == 'Subtitles':
                if e['lang'] == 'INT':
                    pay, n = build_cues(e['subs'], trans, pads)
                    total += n
                else:
                    pay = e['subs']
                struct.pack_into('<i', head, 16, len(pay))
                out += head + pay
            else:
                out += head + bytes(t['payload'])
        out += none_tag()
    return bytes(out), total


def set_payload(head, pay):
    struct.pack_into('<i', head, 16, len(pay))
    return bytes(head) + pay


def patch_blob(blob, trans, log):
    """Return a blob with exactly the same length as the input."""
    orig_len = len(blob)
    prefix = blob[:4]
    tags, end = P.read_tags(blob, 4)
    trailer = blob[end:]

    # --- first pass: build every rebuilt payload with no padding ------------
    plan = []          # (tag index, 'cues'|'loc', built bytes, cue count)
    for ti, t in enumerate(tags):
        if t['name'] == 'Subtitles':
            pay, n = build_cues(bytes(t['payload']), trans, {})
            plan.append((ti, 'cues', pay, n))
        elif t['name'] == 'LocalizedSubtitles':
            pay, n = build_localized(bytes(t['payload']), trans, {})
            plan.append((ti, 'loc', pay, n))

    def assembled():
        out = bytearray(prefix)
        for ti, t in enumerate(tags):
            hit = [p for p in plan if p[0] == ti]
            head = bytearray(t['header'])
            if hit:
                pay = hit[0][2]
                struct.pack_into('<i', head, 16, len(pay))
                out += head + pay
            else:
                out += head + bytes(t['payload'])
        out += none_tag()
        out += trailer
        return out

    base = assembled()
    delta = orig_len - len(base)
    if delta == 0:
        return bytes(base), 0, 0

    # --- second pass: absorb delta in the dev-only path strings -------------
    # Cue text is never padded: trailing blanks would shift centred subtitles.
    # SourceFilePath is a dev metadata string, never read at runtime, and its
    # ANSI encoding gives exactly 1 byte of granularity in both directions.
    pads = {}
    adj = delta                    # >0 grow reservoir by adj chars, <0 shrink

    # rebuild with pads
    plan2 = []
    for ti, t in enumerate(tags):
        if t['name'] == 'Subtitles':
            sub = {i: v for (t2, i), v in pads.items() if t2 == ti}
            pay, _ = build_cues(bytes(t['payload']), trans, sub)
            plan2.append((ti, pay))
        elif t['name'] == 'LocalizedSubtitles':
            sub = {(t2, i): v for (t2, i), v in pads.items() if t2 == ti}
            entries = P.parse_localized(bytes(t['payload']))
            out = bytearray(struct.pack('<i', len(entries)))
            for e in entries:
                for t3 in e['tags']:
                    head = bytearray(t3['header'])
                    if t3['name'] == 'LanguageExt':
                        pay = P.write_fstring(e['lang'])
                        struct.pack_into('<i', head, 16, len(pay))
                        out += head + pay
                    elif t3['name'] == 'Subtitles':
                        if e['lang'] == 'INT':
                            subi = {i: v for (t2, i), v in sub.items()}
                            pay, _ = build_cues(e['subs'], trans, subi)
                        else:
                            pay = e['subs']
                        struct.pack_into('<i', head, 16, len(pay))
                        out += head + pay
                    else:
                        out += head + bytes(t3['payload'])
                out += none_tag()
            plan2.append((ti, bytes(out)))
        else:
            plan2.append((ti, None))

    # reservoir adjust
    res_info = None
    if adj:
        for ti, t in enumerate(tags):
            if t['name'] in RESERVOIR:
                s, _ = P.read_fstring(t['payload'], 0)
                if not all(ord(ch) < 128 for ch in s):
                    continue
                if adj < 0 and len(s) + adj < 8:
                    continue
                res_info = (ti, s, adj)
                break
        if res_info is None:
            raise SystemExit('no reservoir to absorb %d bytes' % adj)

    out = bytearray(prefix)
    for ti, t in enumerate(tags):
        head = bytearray(t['header'])
        pay = dict(plan2)[ti]
        if ti == (res_info[0] if res_info else -1):
            s, a = res_info[1], res_info[2]
            s2 = (s + ' ' * a) if a > 0 else s[:len(s) + a]
            pay = P.write_fstring(s2)
        if pay is None:
            out += head + bytes(t['payload'])
        else:
            struct.pack_into('<i', head, 16, len(pay))
            out += head + pay
    out += none_tag()
    out += trailer

    if len(out) != orig_len:
        raise SystemExit('blob size mismatch: %d vs %d' % (len(out), orig_len))
    return bytes(out), delta, res_info[2] if res_info else 0


def main():
    src = sys.argv[1]
    out_path = None
    if '-o' in sys.argv:
        out_path = sys.argv[sys.argv.index('-o') + 1]
    dry = '--dry' in sys.argv
    trans_path = os.environ.get('SUBS_TRANS') or os.path.join(WORK, 'subs_zh.json')
    trans = json.load(open(trans_path, encoding='utf-8'))

    p = Pkg(src)
    P.NAME_TABLE = p.names
    P.NONE_IDX = p.names.index('None')

    full = bytearray(p.data[:p.base]) + bytearray(p.logical)
    assert len(full) == p.chunks[-1][0] + p.chunks[-1][1]

    patched = 0
    for idx, e in enumerate(p.exports):
        if p.class_name(e) != 'SoundNodeWave':
            continue
        so = e['ser_off']
        blob = bytes(full[so:so + e['ser_size']])
        nb, delta, trim = patch_blob(blob, trans,
                                     '%d %s' % (idx, p.export_name(e)))
        if nb != blob:
            patched += 1
            full[so:so + e['ser_size']] = nb
        if abs(delta) > 400 and '-' in sys.argv:
            print('  export %3d %-44s delta %+5d trim %+3d' %
                  (idx, p.export_name(e), delta, trim))
    print('patched blobs:', patched, 'logical size:', len(full),
          '(unchanged)' if len(full) == max(c[0] + c[1] for c in p.chunks) else '')
    if dry:
        return
    if not out_path:
        out_path = os.path.join(WORK, 'maps_v3', os.path.basename(src))

    # ---- recompress, keeping the original chunk *uncompressed* layout -------
    pat = struct.pack('<iiii', *p.chunks[0])
    pos = p.data.find(pat, 0, 4096)
    assert pos >= 0, 'chunk table not found'
    raw_end = p.chunks[0][2]
    prefix = bytearray(p.data[:raw_end])
    body = bytearray()
    cursor = raw_end
    chunks = []
    for (uo, us, co, cs) in p.chunks:
        data = bytes(full[uo:uo + us])
        blocks = [data[j:j + BLOCK] for j in range(0, len(data), BLOCK)]
        comp = []
        for b in blocks:
            try:
                c = lzokay.compress(b)
            except Exception:
                c = b
            if not b or len(c) >= len(b):
                c = b
            comp.append(c)
        hdr = bytearray(struct.pack('<IIII', TAG, BLOCK,
                                    sum(len(c) for c in comp),
                                    sum(len(b) for b in blocks)))
        for c, b in zip(comp, blocks):
            hdr += struct.pack('<II', len(c), len(b))
        nco = cursor
        ncs = len(hdr) + sum(len(c) for c in comp)
        chunks.append((uo, us, nco, ncs))
        body += hdr
        for c in comp:
            body += c
        cursor = nco + ncs
    for k, (uo, us, co, cs) in enumerate(chunks):
        struct.pack_into('<iiii', prefix, pos + 16 * k, uo, us, co, cs)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'wb') as f:
        f.write(prefix)
        f.write(body)
    print('wrote %s %d bytes (orig %d)' % (out_path, os.path.getsize(out_path), p.size))

    # ---- verify -----------------------------------------------------------
    q = Pkg(out_path)
    bad = 0
    for a, b in zip(p.exports, q.exports):
        if a['ser_off'] != b['ser_off'] or a['ser_size'] != b['ser_size']:
            bad += 1
    print('verify: exports %d/%d, offset+size drift %d, chunks %d/%d' %
          (q.export_count, p.export_count, bad, len(q.chunks), len(p.chunks)))
    diff = sum(1 for a, b in zip(p.logical, q.logical) if a != b)
    print('logical bytes differing:', diff, 'of', len(p.logical))
    P.NAME_TABLE = q.names
    P.NONE_IDX = q.names.index('None')
    shown = 0
    for e in q.exports:
        if q.class_name(e) != 'SoundNodeWave':
            continue
        blob = bytes(q.logical[q.lo(e['ser_off']):q.lo(e['ser_off']) + e['ser_size']])
        tags, _ = P.read_tags(blob, 4)
        for t in tags:
            if t['name'] != 'Subtitles':
                continue
            for c in P.parse_cues(bytes(t['payload'])):
                if c['text'] and any(ord(ch) > 127 for ch in c['text']) and shown < 3:
                    print('   %-40s %r' % (q.export_name(e), c['text'][:40]))
                    shown += 1


if __name__ == '__main__':
    main()
