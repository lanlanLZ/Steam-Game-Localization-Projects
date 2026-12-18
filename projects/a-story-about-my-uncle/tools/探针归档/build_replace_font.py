# -*- coding: utf-8 -*-
"""Replace the DefineFont3 tag named 'Florencesans SC' inside fonts_en.gfx
with a generated font that keeps the same name/id but carries CJK glyphs.

usage: python build_replace_font.py <out.upk>
"""
import os, sys, struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')

import swf_font
import gfx_insert as G
import gfx_wrap as W

TTF = os.path.join(HERE, 'work', 'SourceHanSansSC-Regular.ttf')
TARGET_NAME = 'Florencesans SC'
TARGET_ID = 3
CHARS = ''.join(chr(c) for c in range(0x20, 0x7F)) + \
        '开始游戏继续语言选项设置退出新游戏关卡选择额外内容帮助返回主菜单' \
        '分辨率全屏窗口画质音量控制键盘鼠标手柄' \
        '你我的他她它是在有不中了这那个么什时候可以会'


def main(out_upk):
    src = os.environ.get('MOVIE', os.path.join(HERE, 'work', 'fonts_en.gfx'))
    export = int(os.environ.get('EXPORT', '35837'))
    movie = bytearray(open(src, 'rb').read())
    tags = G.walk(movie, int(os.environ.get('START', '15')))
    target = None
    for off, code, ln, hdr in tags:
        if code == 75:
            body = off + hdr
            nid = int.from_bytes(movie[body:body + 2], 'little')
            nlen = movie[body + 4]
            name = bytes(movie[body + 5:body + 5 + nlen - 1]).decode('latin-1')
            if name == TARGET_NAME and nid == TARGET_ID:
                target = (off, hdr + ln)
                break
    assert target, 'target font tag not found'
    print('replacing tag at %d, total %d bytes' % target)

    new_tag = swf_font.define_font2(TTF, CHARS, TARGET_NAME, font_id=TARGET_ID, em=20480)
    print('generated %d bytes for %d chars' % (len(new_tag), len(set(CHARS))))

    off, total = target
    out = bytearray(movie[:off]) + new_tag + bytearray(movie[off + total:])
    out[4:8] = struct.pack('<I', len(out))
    tags2 = G.walk(out, int(os.environ.get('START', '15')))
    print('movie %d -> %d bytes, tags %d, end offset %d' %
          (len(movie), len(out), len(tags2), tags2[-1][0]))
    W.wrap(bytes(out), export, out_path=out_upk)


if __name__ == '__main__':
    main(sys.argv[1])
