"""Create 发帖文-v1.3.1.md from the v1.3 draft: bump version strings, add the
v1.3.1 changelog entry and a "loading hang" FAQ, point the download at the new zip."""
import os

BASE = r'__RELEASE_DIR__\ASAMU'
SRC = os.path.join(BASE, '发帖文-v1.3.md')
DST = os.path.join(BASE, '发帖文-v1.3.1.md')

REPLACES = [
    ('# 论坛发帖用 ·《A Story About My Uncle》简体中文完整汉化 v1.3\n',
     '# 论坛发帖用 ·《A Story About My Uncle》简体中文完整汉化 v1.3.1\n'),
    ('简体中文完整汉化 v1.3 —— 480 句字幕', '简体中文完整汉化 v1.3.1 —— 480 句字幕'),
    ('【汉化】A Story About My Uncle 简体中文完整汉化 v1.3（Steam 版 / 一键安装还原）',
     '【汉化】A Story About My Uncle 简体中文完整汉化 v1.3.1（Steam 版 / 一键安装还原）'),
    ('ASAMU 完整汉化 v1.3\n', 'ASAMU 完整汉化 v1.3.1\n'),
    ('- 补丁版本：**v1.3 简体中文完整汉化**', '- 补丁版本：**v1.3.1 简体中文完整汉化**'),
    ('如果出现，说明装的不是 v1.3，或者文件被杀软/网盘同步改坏了',
     '如果出现，说明装的不是 v1.3.1，或者文件被杀软/网盘同步改坏了'),
    ('- **v1.3**：**完整汉化**',
     '- **v1.3.1**：**修复 v1.3 的严重问题** —— 过了序章之后加载下一关会卡在加载画面。'
     '原因是关卡包重新排版让对象位置整体前移；这一版把 8 个关卡包全部改成「零位移」重做，'
     '每个对象在包内的位置与大小和原版完全一致，只在原英文字符串的字节空间内换成中文。'
     '**拿到过 v1.3 的请务必换用 v1.3.1。**\n- **v1.3**：**完整汉化**'),
    ('文件：`ASAMU_简体中文完整汉化_v1.3.zip`（65,996,029 字节）',
     '文件：`ASAMU_简体中文完整汉化_v1.3.1.zip`（65,993,909 字节）'),
]

FAQ_ANCHOR = ('**Q：为什么找不到制作人员名单？**')
FAQ_NEW = ('**Q：为什么过了序章之后一直卡在加载画面？**\n'
           '那是 **v1.3 的 bug**，v1.3.1 已修复。副作用的来源是我最初把关卡包"重新排版"'
           '（对象整体前移几十到几千字节），引擎读到错位数据就死等。v1.3.1 改成零位移重做，'
           '对象位置与长度和原版逐字节一致。装过 v1.3 的直接覆盖安装 v1.3.1 即可，存档不受影响。\n\n')

DOWNLOAD_NOTE_ANCHOR = '内含：`INSTALL.bat` / `UNINSTALL.bat`'
DOWNLOAD_NOTE = ('> 注意：**v1.3 会卡在序章之后的加载画面，请使用 v1.3.1**。'
                 '两个版本的翻译内容相同，只有关卡包的打包方式不同。\n\n')


def main():
    raw = open(SRC, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    txt = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
    nl_crlf = '\r\n' in txt
    txt = txt.replace('\r\n', '\n')
    for old, new in REPLACES:
        assert old in txt, 'missing: ' + old[:40]
        txt = txt.replace(old, new, 1)
    assert FAQ_ANCHOR in txt
    txt = txt.replace(FAQ_ANCHOR, FAQ_NEW + FAQ_ANCHOR, 1)
    assert DOWNLOAD_NOTE_ANCHOR in txt
    txt = txt.replace('文件：`ASAMU_简体中文完整汉化_v1.3.1.zip`',
                      DOWNLOAD_NOTE + '文件：`ASAMU_简体中文完整汉化_v1.3.1.zip`', 1)
    txt = txt.replace('（v1.3 起包名从"中文字幕"改为"简体中文完整汉化"，v1.3 是 v1.0–v1.2 的超集。）',
                      '（v1.3 起包名从"中文字幕"改为"简体中文完整汉化"，v1.3 是 v1.0–v1.2 的超集；'
                      'v1.3.1 是 v1.3 的修复版，内容相同、只改了关卡包打包方式。）', 1)
    out = txt.replace('\n', '\r\n') if nl_crlf else txt
    with open(DST, 'wb') as f:
        f.write((b'\xef\xbb\xbf' if bom else b'') + out.encode('utf-8'))
    print('written', DST, os.path.getsize(DST), 'bytes', txt.count('\n') + 1, 'lines')


if __name__ == '__main__':
    main()
