# -*- coding: utf-8 -*-
"""v1.3: same pipeline as v1.2, but every UI label comes from work/ui_zh_all.json.

Steps: patch ASAMU.int  ->  subset SourceHanSansSC to the glyphs actually used
->  pad so glyph index == code-0x20 up to 0xFFFF  ->  ffdec -replace id=3 (Florencesans),
then 1 (Splendid), 6 (Headline One), 8 (04b08), 10 (Hurufo Numero)
->  gfx_wrap writes the movie back into Startup.upk.

Set FORCE_STAGE=1 to write the patched .int to work/ASAMU_v13.int instead of the
live game dir (build first, install later with install_v13.py).
"""
import json, os, re, shutil, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\pylib')
from fontTools.ttLib import TTFont
from fontTools import subset as fsubset
import build_padded_ttf as B

GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU'
LOC = os.path.join(GAME, 'Localization', 'INT', 'ASAMU.int')
JAVA = r'__TOOLS_DIR__\04_Java\jre\zulu8.78.0.19-ca-jre8.0.412-win_x64\bin\java.exe'
FFDEC = r'__TOOLS_DIR__\04_Java\JPEXS\ffdec-cli.jar'
TMPD = os.path.join(HERE, '..', 'work', 'tmpjna')
ZH_JSON = os.path.join(HERE, '..', 'work', 'ui_zh_all.json')
OUT_UPK = os.path.join(HERE, '..', 'work', 'Startup_v13.upk')


def read_int(path):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xff\xfe')
    return (raw[2:] if bom else raw).decode('utf-16-le'), bom


def set_labels(text, labels):
    out = []
    hit = set()
    for line in text.split('\n'):
        m = re.match(r'^(\s*)([A-Za-z0-9_\[\]]+)="', line)
        if m and m.group(2) in labels:
            out.append('%s%s="%s"' % (m.group(1), m.group(2), labels[m.group(2)]))
            hit.add(m.group(2))
        else:
            out.append(line)
    miss = [k for k in labels if k not in hit]
    print('labels replaced: %d/%d' % (len(hit), len(labels)))
    if miss:
        print('NOT IN ASAMU.int:', miss)
    return '\n'.join(out)


def chars_of(text):
    return {c for c in text if ord(c) > 0x2000}


def write_int(text, bom):
    data = text.encode('utf-16-le')
    blob = (b'\xff\xfe' + data) if bom else data
    if os.environ.get('FORCE_STAGE') == '1':
        alt = os.path.join(HERE, '..', 'work', 'ASAMU_v13.int')
        open(alt, 'wb').write(blob)
        print('staged (FORCE_STAGE) ->', alt, len(blob))
        return alt
    try:
        open(LOC, 'wb').write(blob)
        print('wrote', LOC, len(blob))
        return LOC
    except PermissionError:
        alt = os.path.join(HERE, '..', 'work', 'ASAMU_v13.int')
        open(alt, 'wb').write(blob)
        print('!! live ASAMU.int not writable here -> staged', alt, len(blob))
        return alt


def main():
    labels = json.load(open(ZH_JSON, encoding='utf-8'))
    print('ui_zh_all.json entries:', len(labels))

    text, bom = read_int(LOC)
    os.makedirs(os.path.join(HERE, '..', '01_原版备份', '_backup_INT'), exist_ok=True)
    bak = os.path.join(HERE, '..', '01_原版备份', '_backup_INT', 'ASAMU.int.v12_%s' % time.strftime('%m%d_%H%M%S'))
    shutil.copy2(LOC, bak)
    print('backup ->', bak)

    text = set_labels(text, labels)
    chars = set(chr(c) for c in range(0x20, 0x7F)) | chars_of(text)
    print('chars:', len(chars))

    data = text.encode('utf-16-le')
    write_int(text, bom)

    inst = os.path.join(HERE, '..', 'work', 'SourceHanSansSC-Regular.ttf')
    font = TTFont(inst)
    uni = sorted({ord(c) for c in chars})
    opts = fsubset.Options()
    opts.layout_features = ['*']
    subsetter = fsubset.Subsetter(options=opts)
    subsetter.populate(unicodes=uni)
    subsetter.subset(font)
    sub = os.path.join(HERE, '..', 'work', 'v13_subset.ttf')
    font.save(sub)
    print('subset saved', os.path.getsize(sub))

    pad = os.path.join(HERE, '..', 'work', 'v13_pad.ttf')
    B.main(sub, pad, last=0xFFFF)
    print('padded', os.path.getsize(pad))

    os.makedirs(TMPD, exist_ok=True)
    cur = os.path.join(HERE, '..', 'work', 'fonts_en.gfx')
    # all five fonts registered in GFxUI.int [Fonts] live in fonts_en:
    #   BoldFont/1 Splendid, NormalFont/3 Florencesans, HeadlineFont/6 Headline One,
    #   ScreenFont/8 04b08, SubtitleFont/10 Hurufo Numero.
    # Every one of them must carry the CJK glyphs, otherwise any control that
    # resolves through it renders tofu boxes.
    for i, fid in enumerate((3, 1, 6, 8, 10)):
        nxt = os.path.join(HERE, '..', 'work', 'v13_step%d.gfx' % i)
        subprocess.run([JAVA, '-Djava.io.tmpdir=' + TMPD, '-jar', FFDEC,
                        '-replace', cur, nxt, str(fid), pad], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cur = nxt
        print('replaced id', fid, os.path.getsize(cur))

    import gfx_wrap
    gfx_wrap.wrap(open(cur, 'rb').read(), 35837, out_path=OUT_UPK)
    print('done ->', OUT_UPK)


if __name__ == '__main__':
    main()
