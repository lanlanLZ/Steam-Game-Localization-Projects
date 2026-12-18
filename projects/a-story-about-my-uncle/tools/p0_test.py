# -*- coding: utf-8 -*-
"""P0 测试配置切换器（A Story About My Uncle）
用法:
  python p0_test.py show      # 看当前状态
  python p0_test.py font      # 中文标签 + [Fonts] 指向 UFont（一次启动测两件事）
  python p0_test.py text      # 只测文本层（中文标签，字体不动）
  python p0_test.py restore   # 全部还原
所有修改都从 _backup_INT 里的原文件重新生成，不会叠加。
"""
import sys, os, shutil

GAME_INT = r'__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT'
BK = r'__PROJECT_ROOT__\01_原版备份\_backup_INT'

# ---- 文本层用例 ----
# startBtnLabel: 纯中文（测 CJK 字形有没有）
# ContinueBtnLabel: ASCII 哨兵 "Continue>>"（证明 .int 改动真的被加载了）
# MenuTitleLanguageLabel: 中文短词
TEXT_PATCH = {
    'startBtnLabel': '开始游戏',
    'ContinueBtnLabel': 'Continue>>',
    'MenuTitleLanguageLabel': '语言',
}

# ---- 字体路径用例 ----
UFONT = r'UI_Fonts_Final.HUD.ASAMUSubtitleFont'
FONT_PATCH = {
    'NormalFont': UFONT,
    'NormalFontBold': UFONT,
    'BoldFont': UFONT,
}


def load(name):
    p = os.path.join(BK, name)
    raw = open(p, 'rb').read()
    return raw.decode('utf-16')


def save(text, name):
    p = os.path.join(GAME_INT, name)
    with open(p, 'wb') as f:
        f.write(text.encode('utf-16'))  # Windows: UTF-16LE + BOM
    return os.path.getsize(p)


def set_kv(text, key, value):
    """替换 'Key=...' 行的值，保留原文件的换行风格（LF 或 CRLF）"""
    sep = '\r\n' if '\r\n' in text else '\n'
    lines = text.split(sep)
    hit = 0
    for i, ln in enumerate(lines):
        if ln.startswith(key + '='):
            lines[i] = key + '=' + value
            hit += 1
    return sep.join(lines), hit


def apply_text():
    t = load('ASAMU.int')
    for k, v in TEXT_PATCH.items():
        t, n = set_kv(t, k, v)
        assert n == 1, f'{k} hit={n}'
    return save(t, 'ASAMU.int')


def apply_font():
    t = load('GFxUI.int')
    for k, v in FONT_PATCH.items():
        t, n = set_kv(t, k, v)
        assert n == 1, f'{k} hit={n}'
    return save(t, 'GFxUI.int')


def restore():
    for name in ('ASAMU.int', 'GFxUI.int'):
        shutil.copy2(os.path.join(BK, name), os.path.join(GAME_INT, name))
    print('restored ASAMU.int / GFxUI.int from backup')


def show():
    for name in ('ASAMU.int', 'GFxUI.int'):
        p = os.path.join(GAME_INT, name)
        raw = open(p, 'rb').read()
        t = raw.decode('utf-16')
        print(f'--- {name}  {len(raw)} B')
        for ln in t.replace('\r\n', '\n').split('\n'):
            if any(ln.startswith(k + '=') for k in ('startBtnLabel', 'ContinueBtnLabel',
                                                     'MenuTitleLanguageLabel', 'NormalFont',
                                                     'NormalFontBold', 'BoldFont', 'FontLib')):
                print('   ', ln)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'show'
    if mode == 'restore':
        restore()
    elif mode == 'text':
        restore(); print('ASAMU.int ->', apply_text(), 'B')
    elif mode == 'font':
        restore(); print('ASAMU.int ->', apply_text(), 'B'); print('GFxUI.int ->', apply_font(), 'B')
    show()
