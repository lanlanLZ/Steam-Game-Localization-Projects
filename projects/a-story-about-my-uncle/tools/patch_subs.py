"""Patch subtitle text cooked inside *_LOC_INT.upk map packages.

Layout discovered in AG-Workshop_LOC_INT.upk, export `Narrator_Daughter_Prologue`
(USoundNodeWave): the export blob starts with a 4-byte prefix, then a standard
tagged property stream:

    bLoopingSound Bool, bManualWordWrap Bool, Duration Float, NumChannels Int,
    SampleRate Int, RawPCMDataSize Int,
    Subtitles        ArrayProperty  -> TArray<FSubtitleCue>
    LocalizedSubtitles ArrayProperty -> TArray<{ LanguageExt FString; Subtitles TArray }>
    SourceFilePath Str, SourceFileTimestamp Str, None

FSubtitleCue is itself a tagged struct: Text StrProperty, Time FloatProperty, None.

Usage:
    python patch_subs.py <package.upk> [-o out.upk] [--dry]
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\lzokay_pkg')
import lzokay
from ue3pkg2 import Pkg

TAG = 0x9E2A83C1
BLOCK = 0x20000
WORK = r'__PROJECT_ROOT__\work'
TRANS = os.environ.get('SUBS_TRANS') or os.path.join(WORK, 'subs_zh.json')


def i32(b, o):
    return struct.unpack_from('<i', b, o)[0]


def read_tags(blob, o):
    """Parse a tagged property stream.  Returns (tags, end) where end is the
    offset just past the trailing None FName."""
    tags = []
    while True:
        idx = i32(blob, o)
        if idx < 0 or idx >= 1 << 24:
            raise ValueError('bad name index %d at %d' % (idx, o))
        name = NAME_TABLE[idx]
        if name == 'None':
            return tags, o + 8
        typ = NAME_TABLE[i32(blob, o + 8)]
        size = i32(blob, o + 16)
        arr = i32(blob, o + 20)
        payload = blob[o + 24:o + 24 + size]
        tags.append(dict(name=name, type=typ, header=bytearray(blob[o:o + 24]),
                         payload=bytearray(payload), size=size, arr=arr))
        o += 24 + size
        if typ == 'BoolProperty':
            # bool payload is a single byte that is not counted in Size
            tags[-1]['payload'] = bytearray(payload) + bytearray(blob[o:o + 1])
            tags[-1]['bool'] = blob[o]
            o += 1
        elif typ == 'ByteProperty':
            tags[-1]['payload'] = bytearray(payload) + bytearray(blob[o:o + 1])
            o += 1


def read_fstring(b, o):
    n = i32(b, o)
    o += 4
    if n >= 0:
        s = b[o:o + n - 1].decode('latin-1')
        return s, o + n
    cnt = -n
    s = b[o:o + 2 * (cnt - 1)].decode('utf-16-le')
    return s, o + 2 * cnt


def write_fstring(s):
    if s == '':
        return struct.pack('<i', 0)
    if all(ord(c) < 128 for c in s):
        raw = s.encode('latin-1') + b'\x00'
        return struct.pack('<i', len(raw)) + raw
    raw = s.encode('utf-16-le') + b'\x00\x00'
    cnt = len(raw) // 2
    return struct.pack('<i', -cnt) + raw


def parse_cues(payload):
    """TArray<FSubtitleCue> payload -> list of (text, time, raw_suffix)."""
    count = i32(payload, 0)
    o = 4
    cues = []
    for _ in range(count):
        tags, end = read_tags(payload, o)
        text = time = None
        for t in tags:
            if t['name'] == 'Text':
                text, _ = read_fstring(t['payload'], 0)
            elif t['name'] == 'Time':
                time = struct.unpack('<f', t['payload'][:4])[0]
        cues.append(dict(text=text, time=time, tags=tags, raw=bytes(payload[o:end])))
        o = end
    return cues


def build_cues(cues, trans):
    out = bytearray(struct.pack('<i', len(cues)))
    for c in cues:
        text = trans.get(c['text'], c['text'])
        for t in c['tags']:
            head = bytearray(t['header'])
            if t['name'] == 'Text':
                pay = write_fstring(text)
                struct.pack_into('<i', head, 16, len(pay))
                out += head + pay
            elif t['name'] == 'Time':
                struct.pack_into('<i', head, 16, 4)
                out += head + struct.pack('<f', c['time'])
            else:
                raise SystemExit('unexpected cue tag %r' % t['name'])
        out += struct.pack('<i', NONE_IDX) + b'\x00\x00\x00\x00'
    return bytes(out)


def parse_localized(payload):
    count = i32(payload, 0)
    o = 4
    entries = []
    for _ in range(count):
        tags, end = read_tags(payload, o)
        lang = None
        subs = None
        for t in tags:
            if t['name'] == 'LanguageExt':
                lang, _ = read_fstring(t['payload'], 0)
            elif t['name'] == 'Subtitles':
                subs = bytes(t['payload'])
        entries.append(dict(lang=lang, subs=subs, tags=tags, raw=bytes(payload[o:end])))
        o = end
    return entries


def build_localized(entries, trans):
    out = bytearray(struct.pack('<i', len(entries)))
    for e in entries:
        for t in e['tags']:
            head = bytearray(t['header'])
            if t['name'] == 'LanguageExt':
                pay = write_fstring(e['lang'])
                struct.pack_into('<i', head, 16, len(pay))
                out += head + pay
            elif t['name'] == 'Subtitles':
                cues = parse_cues(e['subs'])
                pay = build_cues(cues, trans) if e['lang'] == 'INT' else e['subs']
                struct.pack_into('<i', head, 16, len(pay))
                out += head + pay
            else:
                out += head + bytes(t['payload'])
        out += struct.pack('<i', NONE_IDX) + b'\x00\x00\x00\x00'
    return bytes(out)


def main():
    src = sys.argv[1]
    dry = '--dry' in sys.argv
    force = '--force' in sys.argv
    out_path = None
    if '-o' in sys.argv:
        out_path = sys.argv[sys.argv.index('-o') + 1]

    trans = {}
    if os.path.exists(TRANS):
        with open(TRANS, encoding='utf-8') as f:
            trans = json.load(f)
    print('translations loaded:', len(trans))

    p = Pkg(src)
    global NAME_TABLE, NONE_IDX
    NAME_TABLE = p.names
    NONE_IDX = NAME_TABLE.index('None')

    new_blobs = {}
    bulk_refs = {}   # idx -> (old_trailer_abs, new_tags_end)
    for idx, e in enumerate(p.exports):
        cls = p.class_name(e)
        if cls != 'SoundNodeWave':
            continue
        s = p.lo(e['ser_off'])
        blob = bytes(p.logical[s:s + e['ser_size']])
        prefix = blob[:4]
        tags, end = read_tags(blob, 4)
        trailer = blob[end:]
        changed = False
        out = bytearray(prefix)
        for t in tags:
            head = bytearray(t['header'])
            pay = bytes(t['payload'])
            if t['name'] == 'Subtitles':
                newpay = build_cues(parse_cues(pay), trans)
                changed |= newpay != pay
                struct.pack_into('<i', head, 16, len(newpay))
                pay = newpay
            elif t['name'] == 'LocalizedSubtitles':
                newpay = build_localized(parse_localized(pay), trans)
                changed |= newpay != pay
                struct.pack_into('<i', head, 16, len(newpay))
                pay = newpay
            out += head + pay
        out += struct.pack('<i', NONE_IDX) + b'\x00\x00\x00\x00'
        out += trailer
        if changed or force:
            print('export %3d %-42s %s  %d -> %d bytes' %
                  (idx, p.export_name(e), cls, e['ser_size'], len(out)))
            new_blobs[idx] = bytes(out)
            bulk_refs[idx] = (e['ser_off'] + end, len(out) - len(trailer))
        else:
            print('export %3d %-42s %s  unchanged' % (idx, p.export_name(e), cls))

    if dry:
        return
    if not new_blobs:
        print('nothing changed')
        return
    if not out_path:
        out_path = os.path.join(WORK, os.path.basename(src).replace('.upk', '_zh.upk'))
    if force and out_path.endswith('_zh.upk'):
        out_path = out_path.replace('_zh.upk', '_nop.upk')

    full = bytearray(p.data[:p.base])
    full += p.logical[:p.headers_size - p.base]
    assert len(full) == p.headers_size

    off = p.headers_size
    new_off = {}
    for i, e in enumerate(p.exports):
        blob = new_blobs.get(i)
        if blob is None:
            blob = p.logical[p.lo(e['ser_off']):p.lo(e['ser_off']) + e['ser_size']]
        new_off[i] = (off, len(blob))
        off += len(blob)
        full += blob
    for i, e in enumerate(p.exports):
        pos = e['table_off'] + p.base
        so, ss = new_off[i]
        struct.pack_into('<i', full, pos + 32, ss)
        struct.pack_into('<i', full, pos + 36, so)

    # Repoint the bulk-data header.  The two absolute offsets stored right
    # before the Ogg payload (trailer+12 -> trailer+16, trailer+28 -> trailer+32)
    # must follow the object when the property stream shrinks; a stale value
    # makes the sound loader read the wrong bytes.
    fixed = 0
    for idx, (old_tab, new_end) in bulk_refs.items():
        so, ss = new_off[idx]
        new_tab = so + new_end
        tpos = so + new_end
        for rel, old_rel in ((12, 16), (28, 32)):
            got = struct.unpack_from('<i', full, tpos + rel)[0]
            want = new_tab + old_rel
            if got == old_tab + old_rel:
                struct.pack_into('<i', full, tpos + rel, want)
                fixed += 1
            else:
                print('  !! bulk ref mismatch export %d +%d: %d (expected %d)'
                      % (idx, rel, got, old_tab + old_rel))
    print('bulk refs repointed:', fixed, 'of', len(bulk_refs) * 2)

    # chunk table
    pat = struct.pack('<iiii', *p.chunks[0])
    i = p.data.find(pat, 0, 4096)
    assert i >= 0
    chunk_table_off = i
    raw_end = p.chunks[0][2]
    prefix = bytearray(p.data[:raw_end])

    old_start = [c[0] for c in p.chunks]
    bounds = old_start[1:] + [off]
    body = bytearray()
    cursor = raw_end
    new_chunks = []
    for k, uo in enumerate(old_start):
        us = bounds[k] - uo
        data = bytes(full[uo:uo + us])
        blocks = [data[j:j + BLOCK] for j in range(0, len(data), BLOCK)]
        comp = []
        for b in blocks:
            try:
                c = lzokay.compress(b)
            except Exception:
                c = b
            if len(c) >= len(b) or not b:
                c = b
            comp.append(c)
        hdr = bytearray(struct.pack('<IIII', TAG, BLOCK, sum(len(c) for c in comp),
                                    sum(len(b) for b in blocks)))
        for c, b in zip(comp, blocks):
            hdr += struct.pack('<II', len(c), len(b))
        co = cursor
        cs = len(hdr) + sum(len(c) for c in comp)
        new_chunks.append((uo, us, co, cs))
        body += hdr
        for c in comp:
            body += c
        cursor = co + cs
    for k, (uo, us, co, cs) in enumerate(new_chunks):
        struct.pack_into('<iiii', prefix, chunk_table_off + 16 * k, uo, us, co, cs)
    with open(out_path, 'wb') as f:
        f.write(prefix)
        f.write(body)
    print('wrote', out_path, os.path.getsize(out_path))

    q = Pkg(out_path)
    print('verify:', q.summary_line())
    bad = 0
    prev = q.headers_size
    for e in q.exports:
        if e['ser_off'] != prev:
            bad += 1
        prev = e['ser_off'] + e['ser_size']
    print('contiguity breaks', bad, 'end', prev)


if __name__ == '__main__':
    main()
