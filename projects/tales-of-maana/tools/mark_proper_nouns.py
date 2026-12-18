# -*- coding: utf-8 -*-
"""Mark proper nouns (names, places, orgs, ships, shops) in dialogue lines.

Reads  data/final_dialogue.json  -> writes data/final_dialogue_marked.json (with --apply)
Styles: bold / underline / color / colorbold / bracket
Also writes docs/noun_markup.json so build_zh.py knows which style is active.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLOSSARY = ROOT / "docs" / "glossary.csv"
DIALOGUE = ROOT / "data" / "final_dialogue.json"
OUT = ROOT / "data" / "final_dialogue_marked.json"
CONFIG = ROOT / "docs" / "noun_markup.json"
STATS = ROOT / "data" / "markup_stats.txt"

CATEGORIES = {"人名", "姓氏", "恶魔", "古代恶魔", "地名", "世界", "组织", "店名", "船名"}
BLACKLIST = {"大街"}
TAG_RE = re.compile(r"\{[^{}]*\}")


def load_entities():
    rows = list(csv.DictReader(open(GLOSSARY, encoding="utf-8-sig")))
    seen = {}
    for r in rows:
        cat = (r.get("category") or "").strip()
        zh = (r.get("zh") or "").strip()
        if not zh or cat not in CATEGORIES or zh in BLACKLIST:
            continue
        seen.setdefault(zh, cat)
    # longest first so "露西·沃克" wins over "露西"
    return sorted(seen.items(), key=lambda kv: (-len(kv[0]), kv[0]))


def wrap(form, style, color):
    if style == "bold":
        return "{b}" + form + "{/b}"
    if style == "underline":
        return "{u}" + form + "{/u}"
    if style == "color":
        return "{color=" + color + "}" + form + "{/color}"
    if style == "colorbold":
        return "{b}{color=" + color + "}" + form + "{/color}{/b}"
    if style == "bracket":
        return "\u3010" + form + "\u3011"
    raise SystemExit("unknown style: " + style)


def find_occurrences(text, entities):
    tag_spans = [(m.start(), m.end()) for m in TAG_RE.finditer(text)]

    def in_tag(pos):
        for s, e in tag_spans:
            if s <= pos < e:
                return True
        return False

    cands = []
    for form, cat in entities:
        start = 0
        while True:
            i = text.find(form, start)
            if i < 0:
                break
            start = i + 1
            if in_tag(i):
                continue
            cands.append((i, i + len(form), form, cat))
    # greedy: longest match first, then leftmost; no overlaps
    cands.sort(key=lambda c: (-(c[1] - c[0]), c[0]))
    used = [False] * len(text)
    chosen = []
    for s, e, form, cat in cands:
        if any(used[s:e]):
            continue
        chosen.append((s, e, form, cat))
        for k in range(s, e):
            used[k] = True
    chosen.sort(key=lambda c: c[0])
    return chosen


def mark_text(text, entities, style, color):
    chosen = find_occurrences(text, entities)
    out = []
    last = 0
    counts = {}
    for s, e, form, cat in chosen:
        out.append(text[last:s])
        out.append(wrap(form, style, color))
        last = e
        counts[cat] = counts.get(cat, 0) + 1
    out.append(text[last:])
    return "".join(out), counts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", default="", help="bold|underline|color|colorbold|bracket")
    ap.add_argument("--color", default="#F6C177")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    if not DIALOGUE.exists():
        raise SystemExit("missing " + str(DIALOGUE))
    entities = load_entities()
    style = args.style
    if not style and CONFIG.exists():
        style = json.loads(CONFIG.read_text(encoding="utf-8")).get("style", "")
    if not style:
        style = "bold"

    dialogue = json.loads(DIALOGUE.read_text(encoding="utf-8"))
    marked = {}
    total = 0
    changed = 0
    per_cat = {}
    per_form = {}
    samples = []
    for key, zh in dialogue.items():
        new_zh, counts = mark_text(str(zh), entities, style, args.color)
        marked[key] = new_zh
        if counts:
            changed += 1
            if len(samples) < 8:
                samples.append((key, zh, new_zh))
        for cat, n in counts.items():
            per_cat[cat] = per_cat.get(cat, 0) + n
            total += n

    lines = []
    lines.append("style=" + style + " color=" + args.color)
    lines.append("dialogue entries=%d changed=%d insertions=%d" % (len(dialogue), changed, total))
    lines.append("-- per category --")
    for cat, n in sorted(per_cat.items(), key=lambda kv: -kv[1]):
        lines.append("  %s=%d" % (cat, n))
    lines.append("-- samples --")
    for key, old, new in samples:
        lines.append("[" + str(key) + "]")
        lines.append("  " + old)
        lines.append("  " + new)
    text = "\n".join(lines)
    STATS.write_text(text, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("style=%s entries=%d changed=%d insertions=%d" % (style, len(dialogue), changed, total))
    for cat, n in sorted(per_cat.items(), key=lambda kv: -kv[1]):
        print("  %-6s %d" % (cat, n))

    if args.apply:
        OUT.write_text(json.dumps(marked, ensure_ascii=False, indent=1), encoding="utf-8")
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(
            json.dumps({"style": style, "color": args.color, "enabled": True}, ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
        print("wrote " + str(OUT))
        print("wrote " + str(CONFIG))


if __name__ == "__main__":
    main()
