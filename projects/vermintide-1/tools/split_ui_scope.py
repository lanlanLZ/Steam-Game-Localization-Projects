"""Split the corpus into UI-facing strings and story/dialogue strings.

A first release only needs the menus.  UI labels also live in the UI data
bundle (widget definitions, button text, settings names), so intersecting the
corpus with the strings found there gives a defensible v1 scope instead of a
guess based on length.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bundle_tool import read_bundle
from extract_corpus import string_tables, looks_like_ui_text

GAME = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide"
BUNDLE = os.path.join(GAME, "bundle")
CORPUS = r"__WORKSPACE__\_build\corpus\strings_en.csv"
OUT_UI = r"__WORKSPACE__\_build\corpus\strings_ui_v1.csv"
OUT_STORY = r"__WORKSPACE__\_build\corpus\strings_story.csv"

UI_BUNDLES = ['4781bad4b7d3a395', '4781bad4b7d3a395.patch_028',
              '4781bad4b7d3a395.patch_029', 'ec181385e7000cf1',
              '33c9b8d393acaf70', '0772a95637ccdb98']


def ui_strings():
    seen = set()
    for name in UI_BUNDLES:
        p = os.path.join(BUNDLE, name)
        if not os.path.exists(p):
            continue
        try:
            data, _ = read_bundle(p)
        except Exception:
            continue
        for run in string_tables(data):
            for s in run:
                t = s.strip()
                if t and looks_like_ui_text(t):
                    seen.add(t)
        # widget definitions keep short labels that the table scan may miss
        for s in data.split(b'\x00'):
            if 2 <= len(s) <= 120:
                try:
                    t = s.decode('ascii')
                except Exception:
                    continue
                if looks_like_ui_text(t):
                    seen.add(t.strip())
    return seen


def main():
    rows = list(csv.DictReader(open(CORPUS, encoding='utf-8-sig')))
    ui = ui_strings()
    print('UI bundle strings: %d' % len(ui))
    v1 = [r for r in rows if r['text_en'].strip() in ui]
    story = [r for r in rows if r['text_en'].strip() not in ui]
    for path, part in ((OUT_UI, v1), (OUT_STORY, story)):
        with open(path, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['id', 'length', 'text_en', 'text_zh'])
            for i, r in enumerate(part, 1):
                w.writerow([i, r['length'], r['text_en'], ''])
    chars = sum(int(r['length']) for r in v1)
    print('v1 (UI)   : %d strings, %d chars -> %s' % (len(v1), chars, OUT_UI))
    print('story/rest: %d strings -> %s' % (len(story), OUT_STORY))
    print('sample v1:', ' | '.join(r['text_en'][:28] for r in v1[:8]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
