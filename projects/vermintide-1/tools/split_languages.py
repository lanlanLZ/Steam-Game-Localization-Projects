"""Separate the localisation tables by language, then build an English-only corpus.

The strings bundle ships several languages already (English, Spanish, German,
French, Italian, Polish, Portuguese, Russian, Swedish).  Mixing them into one
corpus would triple the translation work and confuse term counting, so each
table is scored against stopwords of every shipped language and kept only if
English wins.
"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle
from extract_corpus import string_tables, looks_like_ui_text

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
OUT_DIR = r"__WORKSPACE__\_build\corpus"
NAMES = ['ab0abf5ac607baf5', 'ab0abf5ac607baf5.patch_028', 'ab0abf5ac607baf5.patch_029']

STOPWORDS = {
    'en': set("the and you your with that this for are was not have from they will "
              "what there their been has were but all can when one out who".split()),
    'es': set("el la los las de que y en un una con por para del se su sus es son "
              "pero como más está todo hay muy".split()),
    'de': set("der die das und ist nicht ein eine mit für auf sich dem den des "
              "auch wird sind aber wie noch nur".split()),
    'fr': set("le la les des de et un une est pour dans avec sur pas que qui "
              "plus ce cette sont mais nous vous".split()),
    'it': set("il lo la gli le di che e un una per con del della sono non "
              "più come anche questo questa ma".split()),
    'pl': set("nie jest się na do z że to tak jak ale po od za przez "
              "który która które jego jej ich".split()),
    'pt': set("que não uma com para dos das por mais como mas seu sua "
              "ele ela isso isto está são".split()),
    'sv': set("och att det som är på för med till av den de en ett "
              "inte har kan men".split()),
}

WORD = re.compile(r"[A-Za-zÀ-ÿ']+")


def score_language(texts):
    counts = {k: 0 for k in STOPWORDS}
    total = 0
    for t in texts:
        for w in WORD.findall(t.lower()):
            total += 1
            for lang, sw in STOPWORDS.items():
                if w in sw:
                    counts[lang] += 1
    if total == 0:
        return 'unknown', 0.0
    best = max(counts, key=counts.get)
    hits = counts[best]
    return best, (hits / total if total else 0.0)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    per_lang = {}
    stats = []
    for name in NAMES:
        p = os.path.join(BUNDLE, name)
        if not os.path.exists(p):
            continue
        data, _ = read_bundle(p)
        for idx, run in enumerate(string_tables(data)):
            texts = [s.strip() for s in run if looks_like_ui_text(s) and s.strip()]
            if len(texts) < 8:
                continue
            lang, ratio = score_language(texts)
            stats.append((name, idx, lang, round(ratio, 3), len(texts)))
            if ratio < 0.02:
                continue                     # no stopwords at all: names/ids
            per_lang.setdefault(lang, set()).update(texts)

    for lang, items in sorted(per_lang.items(), key=lambda kv: -len(kv[1])):
        uniq = sorted(items)
        path = os.path.join(OUT_DIR, 'lang_%s.csv' % lang)
        with open(path, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['id', 'length', 'text_en', 'text_zh'])
            for i, t in enumerate(uniq, 1):
                w.writerow([i, len(t), t, ''])
        print('%-8s %6d strings  %8d chars -> %s'
              % (lang, len(uniq), sum(len(t) for t in uniq), os.path.basename(path)))

    with open(os.path.join(OUT_DIR, 'tables_by_language.csv'), 'w',
              encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['bundle', 'table', 'language', 'confidence', 'strings'])
        w.writerows(stats)
    print('tables scored: %d' % len(stats))
    return 0


if __name__ == '__main__':
    sys.exit(main())
