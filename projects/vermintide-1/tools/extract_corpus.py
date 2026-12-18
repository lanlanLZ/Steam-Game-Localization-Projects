"""Build the translation corpus and measure CJK glyph coverage.

Two independent deliverables:

1. Every translatable English string in the localisation bundle, deduplicated,
   written as a CSV that a translator (or a later automated pass) can fill in.

2. How much of everyday simplified Chinese the game's own 6887-glyph font
   already covers.  The font is a Japanese set (kana + 6356 hanzi), so the
   answer tells us how many characters a simplified-Chinese patch would still
   have to add -- a number we need before promising anything.
"""
import csv
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle
from font_parse_both import fonts_in

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
OUT = r"__WORKSPACE__\_build\corpus"

PRINTABLE = set(range(0x20, 0x7F))


def english_runs(data, min_len=3):
    """Yield printable-ASCII runs that look like UI text."""
    out = []
    cur = bytearray()
    for b in data:
        if b in PRINTABLE:
            cur.append(b)
        else:
            if len(cur) >= min_len:
                s = cur.decode('ascii')
                if any(c.isalpha() for c in s):
                    out.append(s)
            cur = bytearray()
    if len(cur) >= min_len:
        s = cur.decode('ascii')
        if any(c.isalpha() for c in s):
            out.append(s)
    return out


def looks_like_ui_text(s):
    """Filter out binary noise that happens to be printable."""
    if len(s) > 400:
        return False
    letters = sum(1 for c in s if c.isalpha())
    if letters < 2:
        return False
    if letters / max(1, len(s)) < 0.35:
        return False
    # reject things that look like paths / engine identifiers
    low = s.lower()
    for bad in ('materials/', 'resource_packages/', 'scripts/', '.lua', '.dds',
                'shader', 'twitch_', 'steam_', 'settings/', '.stream'):
        if bad in low:
            return False
    if s.count('/') >= 3 or s.count('\\') >= 3:
        return False
    return True


def string_tables(data):
    """Yield long runs of consecutive NUL-terminated printable strings.

    Real localisation data lives in such tables; isolated printable runs are
    just binary noise that happens to look like text.
    """
    n = len(data)
    i = 0
    run = []
    while i < n:
        start = i
        while i < n and data[i] in PRINTABLE:
            i += 1
        if i < n and data[i] == 0 and (i - start) >= 2:
            run.append(data[start:i].decode('ascii', 'ignore'))
            i += 1
            continue
        # not a terminated printable string: end the current run
        if len(run) >= 8:
            yield run
        run = []
        while i < n and data[i] not in PRINTABLE:
            i += 1
        if i < n:
            i += 1
    if len(run) >= 8:
        yield run


def collect_corpus():
    seen = {}
    tables = 0
    for name in ('ab0abf5ac607baf5', 'ab0abf5ac607baf5.patch_028',
                 'ab0abf5ac607baf5.patch_029'):
        p = os.path.join(BUNDLE, name)
        if not os.path.exists(p):
            continue
        data, _ = read_bundle(p)
        for run in string_tables(data):
            tables += 1
            for s in run:
                if not looks_like_ui_text(s):
                    continue
                key = s.strip()
                if key:
                    seen[key] = seen.get(key, 0) + 1
    print('  string tables found: %d' % tables)
    return seen


def font_codepoints():
    """Codepoint set of one of the game's CJK fonts."""
    for name in ('627688d5f382d16a',):
        p = os.path.join(BUNDLE, name)
        if not os.path.exists(p):
            continue
        data, _ = read_bundle(p)
        for f in fonts_in(data):
            if f['count'] < 1000:
                continue
            tab = f['table']
            cps = set()
            for k in range(f['count']):
                cp = struct.unpack_from('<I', data, tab + k * 32)[0]
                if 0 < cp <= 0x10FFFF:
                    cps.add(cp)
            return cps, f
    return set(), None


def gb2312_sets():
    """Level-1 and level-2 simplified Chinese sets from the GB2312 layout."""
    lv1, lv2 = set(), set()
    for hi in range(0xB0, 0xF8):
        for lo in range(0xA1, 0xFF):
            try:
                ch = bytes((hi, lo)).decode('gb2312')
            except Exception:
                continue
            (lv1 if hi <= 0xD7 else lv2).add(ch)
    return lv1, lv2


def main():
    os.makedirs(OUT, exist_ok=True)
    print('=== 1) translation corpus ===')
    corpus = collect_corpus()
    rows = sorted(corpus.items(), key=lambda kv: (-kv[1], kv[0]))
    csv_path = os.path.join(OUT, 'strings_en.csv')
    with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'occurrences', 'length', 'text_en', 'text_zh'])
        for i, (s, n) in enumerate(rows, 1):
            w.writerow([i, n, len(s), s, ''])
    total_chars = sum(len(s) for s, _ in rows)
    print('  unique strings: %d' % len(rows))
    print('  total characters: %d' % total_chars)
    print('  -> %s' % csv_path)

    print('=== 2) CJK coverage of the built-in font ===')
    cps, meta = font_codepoints()
    if not cps:
        print('  font not found')
        return 1
    han = {c for c in cps if 0x4E00 <= c <= 0x9FFF}
    kana = {c for c in cps if 0x3040 <= c <= 0x30FF}
    print('  font: %.0fpx %dx%d  glyphs=%d  han=%d  kana=%d'
          % (meta['font_size'], meta['atlas'][0], meta['atlas'][1],
             meta['count'], len(han), len(kana)))

    lv1, lv2 = gb2312_sets()
    font_chars = {chr(c) for c in cps}

    def cov(s):
        hit = sum(1 for ch in s if ch in font_chars)
        return hit, len(s), (100.0 * hit / len(s)) if s else 0.0

    h1, n1, p1 = cov(lv1)
    h2, n2, p2 = cov(lv2)
    print('  GB2312 level-1 (常用): %d/%d  %.1f%%' % (h1, n1, p1))
    print('  GB2312 level-2 (次常用): %d/%d  %.1f%%' % (h2, n2, p2))

    miss1 = sorted(ch for ch in lv1 if ch not in font_chars)
    miss2 = sorted(ch for ch in lv2 if ch not in font_chars)
    with open(os.path.join(OUT, 'missing_level1.txt'), 'w', encoding='utf-8') as f:
        f.write(''.join(miss1))
    with open(os.path.join(OUT, 'missing_level2.txt'), 'w', encoding='utf-8') as f:
        f.write(''.join(miss2))
    print('  missing level-1: %d  -> corpus/missing_level1.txt' % len(miss1))
    print('  missing level-2: %d  -> corpus/missing_level2.txt' % len(miss2))
    print('  sample missing (level-1): %s' % ''.join(miss1[:40]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
