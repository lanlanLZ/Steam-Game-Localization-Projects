"""Classify the corpus by which string table it came from.

Every table in the localisation bundle holds one kind of text: menu labels,
dialogue, item descriptions, lorebook entries.  Instead of guessing by length,
measure each table's shape (median length, capitalisation, punctuation, quotes)
and label it, so a first release can target the UI tables only.
"""
import csv
import os
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle
from extract_corpus import string_tables, looks_like_ui_text

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
OUT_DIR = r"__WORKSPACE__\_build\corpus"
NAMES = ['ab0abf5ac607baf5', 'ab0abf5ac607baf5.patch_028', 'ab0abf5ac607baf5.patch_029']

SENTENCE_END = re.compile(r'[.!?]$')


def classify(texts):
    n = len(texts)
    if n == 0:
        return 'empty', {}
    lens = [len(t) for t in texts]
    med = statistics.median(lens)
    long_ratio = sum(1 for L in lens if L > 80) / n
    end_punct = sum(1 for t in texts if SENTENCE_END.search(t.strip())) / n
    caps = sum(1 for t in texts if t[:1].isupper()) / n
    space = sum(1 for t in texts if ' ' in t) / n
    fmt = sum(1 for t in texts if '%' in t) / n
    info = dict(n=n, med=med, long=round(long_ratio, 2), punct=round(end_punct, 2),
                caps=round(caps, 2), space=round(space, 2), fmt=round(fmt, 2))
    if med <= 25 and long_ratio < 0.05 and end_punct < 0.25:
        kind = 'ui'          # short labels: buttons, settings, item names
    elif med <= 45 and end_punct < 0.6:
        kind = 'shorts'
    elif long_ratio > 0.35 or end_punct > 0.7:
        kind = 'dialogue'
    else:
        kind = 'mixed'
    return kind, info


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    buckets = {'ui': [], 'shorts': [], 'dialogue': [], 'mixed': [], 'empty': []}
    report = []
    for name in NAMES:
        p = os.path.join(BUNDLE, name)
        if not os.path.exists(p):
            continue
        data, _ = read_bundle(p)
        for idx, run in enumerate(string_tables(data)):
            texts = [s.strip() for s in run if looks_like_ui_text(s) and s.strip()]
            if len(texts) < 8:
                continue
            kind, info = classify(texts)
            buckets[kind].extend(texts)
            report.append((name, idx, kind, len(texts), info['med'],
                           info['long'], info['punct']))

    for kind, items in buckets.items():
        uniq = sorted(set(items))
        path = os.path.join(OUT_DIR, 'table_%s.csv' % kind)
        with open(path, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['id', 'length', 'text_en', 'text_zh'])
            for i, t in enumerate(uniq, 1):
                w.writerow([i, len(t), t, ''])
        print('%-9s %6d strings  %8d chars -> %s'
              % (kind, len(uniq), sum(len(t) for t in uniq), os.path.basename(path)))

    with open(os.path.join(OUT_DIR, 'table_report.csv'), 'w',
              encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['bundle', 'table', 'kind', 'strings', 'median_len',
                    'long_ratio', 'end_punct'])
        w.writerows(report)
    print('tables classified: %d -> table_report.csv' % len(report))
    print('sample UI:', ' | '.join(sorted(set(buckets['ui']))[:12]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
