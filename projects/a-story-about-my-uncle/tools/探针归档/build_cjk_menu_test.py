# -*- coding: utf-8 -*-
"""Insert a generated CJK DefineFont3 ('ASAMUCJK') into fonts_en.gfx and repack.

usage: python build_cjk_menu_test.py <out.upk>
"""
import os, sys, struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')

import swf_font
import gfx_insert as G
import gfx_wrap as W

TTF = os.path.join(HERE, 'work', 'SourceHanSansSC-Regular.ttf')
NAME = 'ASAMUCJK'
FONT_ID = 20
CHARS = ''.join(chr(c) for c in range(0x20, 0x7F)) + \
        '开始游戏继续语言选项设置退出新游戏关卡选择额外内容帮助返回主菜单'


def main(out_upk):
    movie = open(os.path.join(HERE, 'work', 'fonts_en.gfx'), 'rb').read()
    tag = swf_font.define_font2(TTF, CHARS, NAME, font_id=FONT_ID, em=20480)
    print('generated tag %d bytes, %d chars' % (len(tag), len(set(CHARS))))

    tags = G.walk(movie)
    show = [t for t in tags if t[1] == G.TAG_SHOWFRAME][0][0]
    # validate our tag first (it must parse as code 75 with a sane length)
    code = (tag[0] | (tag[1] << 8)) >> 6
    ln = (tag[0] | (tag[1] << 8)) & 0x3F
    assert code == 75, 'unexpected tag code %d' % code
    print('tag header ok: code', code, 'len field', ln)

    new_movie = G.insert_before(movie, show, tag)
    tags2 = G.walk(new_movie)
    print('movie %d -> %d bytes, tags %d, last %s' %
          (len(movie), len(new_movie), len(tags2), tags2[-1]))
    W.wrap(new_movie, 35837, out_path=out_upk)


if __name__ == '__main__':
    main(sys.argv[1])
