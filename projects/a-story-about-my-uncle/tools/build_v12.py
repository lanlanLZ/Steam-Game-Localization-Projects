# -*- coding: utf-8 -*-
"""v1.2: build a CJK font covering tooltips + menu labels, patch both fonts_en
Florencesans(id3) and Splendid(id1), and set Chinese button labels."""
import os, subprocess, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\pylib')
from fontTools.ttLib import TTFont, TTCollection
from fontTools import subset as fsubset
import build_padded_ttf as B

GAME = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU'
LOC = os.path.join(GAME, 'Localization', 'INT', 'ASAMU.int')
JAVA = r'__TOOLS_DIR__\04_Java\jre\zulu8.78.0.19-ca-jre8.0.412-win_x64\bin\java.exe'
FFDEC = r'__TOOLS_DIR__\04_Java\JPEXS\ffdec-cli.jar'
TMPD = os.path.join(HERE, '..', 'work', 'tmpjna')

LABELS = {
    'ContinueBtnLabel': '继续游戏',
    'startBtnLabel': '新游戏',
    'LevelSelectLabel': '选择关卡',
    'customgameLabel': '额外内容',
    'MenuTitleCustomGameLabel': '额外内容',
    'MenuTitleLevelSelectLabel': '选择关卡',
    'MenuTitleLanguageLabel': '语言',
    'LanguageLabel': '语言',
    'TimeTrialLabel': '计时挑战',
    'PressAnyKeyLabel': '- 按任意键 -',
    'MenuTitleCreditsLabel': '制作人员',
    'OptionsLabel': '选项',
    'MenuTitleOptionsLabel': '选项',
    'ExitLabel': '退出',
    'MenuTitleExitLabel': '退出游戏',
    'BackLabel': '返回',
    'ResumeLabel': '继续',
    'AudioOptionsLabel': '音频选项',
    'MenuTitleAudioLabel': '音频选项',
    'GameOptionsLabel': '解锁内容',
    'MenuTitleGameLabel': '解锁内容',
    'HelpString': '帮助',
    'MenuTitleHelpLabel': '帮助',
}


def read_int(path):
    raw = open(path, 'rb').read()
    bom = raw.startswith(b'\xff\xfe')
    return (raw[2:] if bom else raw).decode('utf-16-le'), bom


def set_labels(text):
    out = []
    hit = 0
    for line in text.split('\n'):
        m = re.match(r'^(\s*)([A-Za-z0-9_]+)="', line)
        if m and m.group(2) in LABELS:
            out.append('%s%s="%s"' % (m.group(1), m.group(2), LABELS[m.group(2)]))
            hit += 1
        else:
            out.append(line)
    print('labels replaced:', hit)
    return '\n'.join(out)


def chars_of(text):
    return {c for c in text if ord(c) > 0x2000}


def main():
    text, bom = read_int(LOC)
    text = set_labels(text)
    chars = set(''.join(chr(c) for c in range(0x20, 0x7F)))
    chars |= chars_of(text)
    for v in LABELS.values():
        chars |= set(v)
    print('chars:', len(chars))
    # write ASAMU.int back
    data = text.encode('utf-16-le')
    open(LOC, 'wb').write((b'\xff\xfe' + data) if bom else data)

    src = r'__LOCAL_PATH__'
    inst = os.path.join(HERE, '..', 'work', 'SourceHanSansSC-Regular.ttf')
    font = TTFont(inst)
    uni = sorted({ord(c) for c in chars})
    opts = fsubset.Options()
    opts.layout_features = ['*']
    subsetter = fsubset.Subsetter(options=opts)
    subsetter.populate(unicodes=uni)
    subsetter.subset(font)
    sub = os.path.join(HERE, '..', 'work', 'v12_subset.ttf')
    font.save(sub)
    print('subset saved', os.path.getsize(sub))

    pad = os.path.join(HERE, '..', 'work', 'v12_pad.ttf')
    B.main(sub, pad, last=0xFFFF)
    print('padded', os.path.getsize(pad))

    os.makedirs(TMPD, exist_ok=True)
    cur = os.path.join(HERE, '..', 'work', 'fonts_en.gfx')
    for i, fid in enumerate((3, 1)):
        nxt = os.path.join(HERE, '..', 'work', 'v12_step%d.gfx' % i)
        subprocess.run([JAVA, '-Djava.io.tmpdir=' + TMPD, '-jar', FFDEC,
                        '-replace', cur, nxt, str(fid), pad], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        cur = nxt
        print('replaced id', fid, os.path.getsize(cur))

    import gfx_wrap
    gfx_wrap.wrap(open(cur, 'rb').read(), 35837, out_path=os.path.join(HERE, '..', 'work', 'Startup_v12.upk'))
    print('done')


if __name__ == '__main__':
    main()
