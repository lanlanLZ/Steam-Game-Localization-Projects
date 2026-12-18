# -*- coding: utf-8 -*-
"""Extract all translatable strings from ASAMU localization files into JSON/CSV."""
import os, json, re, csv

GAME_INT = r"__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT"
OUT = r"__PROJECT_ROOT__\work"
os.makedirs(OUT, exist_ok=True)

UI_FILES = ["ASAMU.int", "GFxUI.int"]
SUB_FILES = [f for f in os.listdir(GAME_INT) if f.endswith('.int') and f not in UI_FILES]


def parse_ini(path):
    raw = open(path, 'rb').read()
    enc = 'utf-16' if raw[:2] == b'\xff\xfe' else 'cp1252'
    text = raw.decode(enc)
    section = None
    out = []
    for line in text.replace('\r\n', '\n').split('\n'):
        line = line.rstrip('\r')
        if not line.strip():
            continue
        if line.startswith('[') and line.endswith(']'):
            section = line[1:-1]
            continue
        if '=' in line:
            k, v = line.split('=', 1)
            out.append({'file': os.path.basename(path), 'section': section, 'key': k.strip(), 'value': v.strip()})
    return out


def parse_subs(path):
    raw = open(path, 'rb').read()
    text = raw.decode('cp1252', errors='replace')
    asset = None
    out = []
    for line in text.replace('\r\n', '\n').split('\n'):
        line = line.strip()
        if not line:
            continue
        m = re.match(r'^\[(.+?)\s+SoundNodeWave\]$', line)
        if m:
            asset = m.group(1)
            continue
        m = re.match(r'^Subtitles\[(\d+)\]=\("?Text="(.*)",Time=([\d.]+)\)?$', line)
        if m:
            idx, txt, t = m.group(1), m.group(2), m.group(3)
            out.append({'file': os.path.basename(path), 'asset': asset, 'idx': int(idx), 'time': float(t), 'value': txt})
        elif 'Text=' in line:
            # tolerant parse
            m2 = re.search(r'Text="(.*?)"', line)
            if m2 and asset:
                out.append({'file': os.path.basename(path), 'asset': asset, 'idx': len(out), 'time': 0.0, 'value': m2.group(1)})
    return out


ui = []
for f in UI_FILES:
    p = os.path.join(GAME_INT, f)
    if os.path.exists(p):
        ui += parse_ini(p)

subs = []
for f in sorted(SUB_FILES):
    subs += parse_subs(os.path.join(GAME_INT, f))

json.dump({'ui': ui, 'subs': subs}, open(os.path.join(OUT, 'strings_en.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

chars = set()
for r in ui + subs:
    chars |= set(r['value'])
letters = sorted(c for c in chars if ord(c) > 126)
print('UI entries:', len(ui), 'subtitle lines:', len(subs))
print('UI words:', sum(len(r['value'].split()) for r in ui), 'sub words:', sum(len(r['value'].split()) for r in subs))
print('non-ascii chars:', ''.join(letters))
print('files:', sorted({r['file'] for r in ui + subs}))
