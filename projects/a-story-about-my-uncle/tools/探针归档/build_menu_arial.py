# -*- coding: utf-8 -*-
"""Replace the 'Arial' font inside asamu_mainmenu (ASAMUFrontEndFlash.upk
export 10) with a generated CJK font of the same name/id, then repack.

usage: python build_menu_arial.py <out.upk> [--cjk]
"""
import os, sys, struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r'__TOOLS_DIR__\01_Python\fonttools_pkg')

import ue3pkg2
import append_export
import append_export_raw
import swf_font
import gfx_insert as G

PKG = os.environ.get('PKG', r'__PROJECT_ROOT__\_backup_poc\ASAMUFrontEndFlash.upk')
EXPORT = int(os.environ.get('EXPORT', '10'))
TTF = os.path.join(HERE, 'work', 'SourceHanSansSC-Regular.ttf')
CN = ('开始游戏继续语言选项设置退出新游戏关卡选择额外内容帮助返回主菜单'
      '分辨率全屏窗口画质音量控制键盘鼠标手柄你我的他她它是在有不中了这那个')


def get_movie(p, idx):
    e = p.exports[idx]
    blob = p.logical[p.lo(e['ser_off']): p.lo(e['ser_off']) + e['ser_size']]
    gi = blob.find(b'GFX')
    flen = int.from_bytes(blob[gi + 4:gi + 8], 'little')
    return blob, gi, blob[gi:gi + flen]


def main(out_path):
    cjk = '--ascii-only' not in sys.argv
    p = ue3pkg2.Pkg(PKG)
    blob, gi, movie = get_movie(p, EXPORT)
    tags = G.walk(movie)
    start = None
    for s in range(8, 60):
        t = G.walk(movie, s)
        if t and t[-1][1] == 0 and t[-1][0] + 2 == len(movie):
            start = s
            break
    assert start is not None, 'no valid tag chain'
    tags = G.walk(movie, start)
    target = None
    for off, code, ln, hdr in tags:
        if code == 75:
            b = off + hdr
            nid = int.from_bytes(movie[b:b + 2], 'little')
            nl = movie[b + 4]
            name = movie[b + 5:b + 5 + nl - 1].decode('latin-1')
            if name == 'Arial':
                target = (off, hdr + ln, nid)
    assert target, 'Arial font tag not found'
    print('found Arial id=%d at %d len=%d (chain start %d)' %
          (target[2], target[0], target[1], start))

    chars = ''.join(chr(c) for c in range(0x20, 0x7F))
    if cjk:
        chars += CN
    new_tag = swf_font.define_font2(TTF, chars, 'Arial', font_id=target[2], em=20480)
    print('generated %d bytes for %d chars' % (len(new_tag), len(set(chars))))

    off, total, _ = target
    out = bytearray(movie[:off]) + new_tag + bytearray(movie[off + total:])
    out[4:8] = struct.pack('<I', len(out))
    nt = G.walk(bytes(out), start)
    print('movie %d -> %d, tags %d, end %d/%d' %
          (len(movie), len(out), len(nt), nt[-1][0], len(out)))

    new_blob = bytearray(blob)
    # swap movie bytes and fix the length fields around it
    pre = blob[:gi]
    new_blob = bytearray(pre) + out
    # trailing bytes after the original movie belong to the next property
    new_blob += blob[gi + len(movie):]
    ln_off = gi - 4
    size_off = ln_off - 8
    new_blob[size_off:size_off + 4] = (4 + len(out)).to_bytes(4, 'little')
    new_blob[ln_off:ln_off + 4] = len(out).to_bytes(4, 'little')
    if getattr(p, 'compression_flags', 0):
        append_export.build(PKG, bytes(new_blob), EXPORT, out_path)
    else:
        append_export_raw.build(p, bytes(new_blob), EXPORT, out_path)
    q = ue3pkg2.Pkg(out_path)
    print('export %d: %d -> %d' % (EXPORT, p.exports[EXPORT]['ser_size'],
                                   q.exports[EXPORT]['ser_size']))
    print('wrote', out_path, os.path.getsize(out_path))


if __name__ == '__main__':
    main(sys.argv[1])
