# -*- coding: utf-8 -*-
"""Build fonts_en.gfx with an extra generated CJK font tag (id 20, name ASAMUCJK).

usage: python build_cjk_font_tag.py <out.gfx>
"""
import os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')

import swf_font
import font_name_probe as P
import gfx_header as H

TTF = os.path.join(HERE, 'work', 'SourceHanSansSC-Regular.ttf')
NAME = 'ASAMUCJK'
FONT_ID = 20


def charset():
    base = ''.join(chr(c) for c in range(0x20, 0x7F))
    cn = ('开始游戏继续语言选项设置退出新游戏关卡选择额外内容帮助返回主菜单'
          '存档读取音量显示控制键盘鼠标全屏窗口分辨率质量特效字幕音频')
    return base + cn


def main(out):
    src = os.path.join(HERE, 'work', 'fonts_en.gfx')
    d = open(src, 'rb').read()
    start, tags = P.tag_start(d)
    show = [t for t in tags if t[1] == 1][0][0]

    tag = swf_font.define_font2(TTF, charset(), NAME, font_id=FONT_ID, em=20480)
    print('generated tag', len(tag), 'chars', len(set(charset())))
    res = bytearray(d[:show]) + tag + bytearray(d[show:])
    res[4:8] = struct.pack('<I', len(res))
    tags2 = P.walk(bytes(res), start)
    print('movie', len(d), '->', len(res), 'tags', len(tags2),
          'end ok', tags2[-1][0] + 2 == len(res))
    open(out, 'wb').write(bytes(res))


if __name__ == '__main__':
    main(sys.argv[1])
