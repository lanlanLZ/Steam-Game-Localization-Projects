"""Extract recurring terms from the corpus so translations stay consistent.

Counts single words and two-word capitalised phrases, skipping stopwords, and
writes a candidate glossary sorted by frequency.
"""
import csv
import os
import re
import sys
from collections import Counter

CORPUS = r"__WORKSPACE__\_build\corpus\strings_en.csv"
OUT = r"__WORKSPACE__\_build\corpus\glossary_candidates.csv"

STOP = set("""a an the and or but if then than that this these those of to in on at by for
with from as is are was were be been being it its it's you your yours we our they their
he she his her him them i me my mine not no yes do does did done can could will would shall
should may might must have has had up down out over under into onto about after before
when while where who whom which what why how all any some more most much many few very
just only also too so such same other another each every both either neither there here
now then once again still yet even ever never always""".split())

WORDS = re.compile(r"[A-Za-z][A-Za-z'\-]+")
PHRASE = re.compile(r"\b([A-Z][a-z]+(?:[\s\-][A-Z][a-z]+)+)\b")


def main():
    rows = list(csv.DictReader(open(CORPUS, encoding='utf-8-sig')))
    words, phrases = Counter(), Counter()
    for r in rows:
        text = r['text_en']
        for w in WORDS.findall(text):
            lw = w.lower()
            if len(lw) < 3 or lw in STOP:
                continue
            words[lw] += 1
        for p in PHRASE.findall(text):
            phrases[p] += 1

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['term', 'kind', 'count', 'zh'])
        for term, n in words.most_common(1500):
            w.writerow([term, 'word', n, ''])
        for term, n in phrases.most_common(800):
            if n >= 3:
                w.writerow([term, 'phrase', n, ''])

    print('corpus strings: %d' % len(rows))
    print('distinct words: %d   distinct phrases: %d' % (len(words), len(phrases)))
    print('-> %s' % OUT)
    print('top words:', ', '.join('%s(%d)' % (w, n) for w, n in words.most_common(15)))
    print('top phrases:', ', '.join('%s(%d)' % (p, n) for p, n in phrases.most_common(8)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
