"""Build a replacement SwfMovie blob for fonts_en and splice it into Startup.upk."""
import struct
import sys
import swf_font
import append_export
import ue3pkg2 as U

ORIG = r'__PROJECT_ROOT__\_backup_poc\Startup.upk'
import os
EXPORT = int(os.environ.get('EXPORT', '35837'))
TAIL = 8
HDR = 246

CJK = '开始游戏继续设置选项语言退出字幕测试你好世界叔叔传说'


FONT_NAMES = [os.environ.get('FONT_NAME', 'Florencesans SC')]


def build_gfx(font_name, chars, cjk_chars, ttf=r'__LOCAL_PATH__'):
    import os as _os
    maxc = int(_os.environ.get('MAX_CODE', '127'))
    if _os.environ.get('IDENTITY'):
        tags = [swf_font.define_font_identity(ttf, chars, n, font_id=i + 1,
                                              max_code=maxc, em=20480)
                for i, n in enumerate(FONT_NAMES)]
    else:
        tags = [swf_font.define_font2(ttf, chars, n, font_id=i + 1, em=20480)
                for i, n in enumerate(FONT_NAMES)]
    return swf_font.build_movie(tags)


def main(out_path):
    p = U.Pkg(ORIG)
    e = p.exports[EXPORT]
    blob = p.logical[p.lo(e['ser_off']): p.lo(e['ser_off']) + e['ser_size']]
    ascii_chars = ''.join(chr(c) for c in range(32, 127))
    import os
    chars = CJK if os.environ.get('ONLY_CJK') else ascii_chars + CJK
    gfx = build_gfx('Florencesans SC', chars, CJK)
    g = blob.find(b'GFX')
    cnt_off = g - 4
    print('gfx size', len(gfx), 'old', struct.unpack_from('<I', blob, cnt_off)[0], 'hdr', cnt_off)
    new_blob = blob[:cnt_off] + struct.pack('<I', len(gfx)) + gfx + blob[-TAIL:]
    append_export.build(ORIG, new_blob, EXPORT, out_path)
    q = U.Pkg(out_path)
    e2 = q.exports[EXPORT]
    print('new export size', e2['ser_size'])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'work/Startup_swffont.upk')
