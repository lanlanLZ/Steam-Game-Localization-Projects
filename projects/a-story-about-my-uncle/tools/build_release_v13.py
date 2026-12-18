# -*- coding: utf-8 -*-
"""Build the v1.3 release package (UI + subtitles fully Chinese).

Copies 发布/ASAMU_中文字幕_v1.2 -> ..._v1.3, swaps in the new ASAMU.int and
Startup.upk, regenerates manifest.json, rewrites README.txt and patches the
install.ps1 success message, then zips the folder.
"""
import hashlib
import json
import os
import shutil
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.join(HERE, '..', '..', '01_发布包', 'ASAMU')
OLD = os.path.join(REL, 'ASAMU_中文字幕_v1.2')
NEW = os.path.join(REL, 'ASAMU_中文字幕_v1.3')
ZIP = os.path.join(REL, 'ASAMU_中文字幕_v1.3.zip')

INT = os.path.join(HERE, '..', 'work', 'ASAMU_v13.int')
PAK = os.path.join(HERE, '..', 'work', 'Startup_v13.upk')

README = u"""A Story About My Uncle 简体中文补丁 v1.3
========================================

本版两件事都做完了：
  * 全部剧情字幕中文化（9 个场景包，480 句台词，思源黑体 24px）
  * 全部游戏界面中文化（335 条文本：主菜单 / 选项 / 选择关卡 / 额外内容 /
    HUD 提示 / 语言列表 / 制作人员名单）

内容
----
- 字幕：8 个剧情场景的旁白全部为简体中文（480 句去重）
- 界面：菜单按钮、悬停说明行、设置项、按键绑定、关卡名、解锁内容、
  暂停菜单、制作人员名单全部中文
- 字体：引擎 GFx 字体库里的 5 个字体（BoldFont / NormalFont /
  NormalFontBold / HeadlineFont / ScreenFont / SubtitleFont 指向的
  Splendid Plan 9、Florencesans SC、Headline One HPLHS、04b08、
  Hurufo Numero FC）全部换成思源黑体补位字体，界面中文不会出现方块
- 字库基于「思源黑体 / Noto Sans SC」（SIL OFL 1.1，可自由分发）
- 不修改 exe、不改存档；卸载可完全还原

安装
----
1. 退出游戏
2. 双击 INSTALL.bat（自动在 Steam 库中查找游戏）
   找不到时：把游戏文件夹拖到 INSTALL.bat 上，或
     INSTALL.bat "__STEAM_DIR__\\steamapps\\common\\A Story About My Uncle"
3. 启动游戏，菜单与字幕即为中文

卸载
----
双击 UNINSTALL.bat，从游戏根目录的 _ASAMU_CN_backup 还原全部原版文件。

已知限制
--------
- 制作人员名单只在通关（最后一关的结局）时滚动播放，主菜单里没有入口，
  找不到属正常现象；名单文字已全部汉化
- 游戏标题 logo 是美术图片资源，仍为英文
- 人名等专有名词保留原文
- 游戏内语言设置保持 English / INT，字幕与界面会自动显示中文
- 若 Steam 校验文件，会把补丁视为「已修改」，属正常现象

文件清单
--------
manifest.json 里记录了每个文件的路径、大小与 MD5，安装后逐文件校验。

致谢
----
- 字体：Noto Sans SC（SIL Open Font License 1.1）
- 工具链：自写 UE3 包解析 / 重打包器（见 03_项目/ASAMU）
"""


def md5_of(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    if os.path.isdir(NEW):
        shutil.rmtree(NEW)
    shutil.copytree(OLD, NEW)
    shutil.copy2(INT, os.path.join(NEW, 'files', 'ASAMU.int'))
    shutil.copy2(PAK, os.path.join(NEW, 'files', 'Startup.upk'))

    # manifest
    mpath = os.path.join(NEW, 'manifest.json')
    with open(mpath, encoding='utf-8-sig') as f:
        man = json.load(f)
    man['version'] = '1.3'
    man['name'] = u'A Story About My Uncle 中文字幕补丁'
    files = []
    total = 0
    for row in man['files']:
        p = os.path.join(NEW, 'files', row['path'].replace('/', os.sep))
        size = os.path.getsize(p)
        files.append({'path': row['path'], 'size': size, 'md5': md5_of(p)})
        total += size
    man['files'] = files
    with open(mpath, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('manifest: %d files, %d bytes' % (len(files), total))

    # README (UTF-8 with BOM, CRLF)
    with open(os.path.join(NEW, 'README.txt'), 'wb') as f:
        f.write(README.replace('\n', '\r\n').encode('utf-8-sig'))

    # install.ps1 success message
    p = os.path.join(NEW, 'install.ps1')
    txt = open(p, encoding='utf-8-sig').read()
    txt = txt.replace(u'安装完成：字幕与界面提示已中文化（菜单按钮暂为英文）。',
                      u'安装完成：字幕与游戏界面已全部中文化。')
    txt = txt.replace(u'进游戏直接玩即可（语言设置保持 English/INT）。',
                      u'进游戏直接玩即可，菜单与字幕都是中文（语言设置保持 English/INT）。')
    with open(p, 'wb') as f:
        f.write(txt.replace('\n', '\r\n').encode('utf-8-sig'))

    # zip
    if os.path.exists(ZIP):
        os.remove(ZIP)
    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for root, _dirs, fs in os.walk(NEW):
            for name in sorted(fs):
                full = os.path.join(root, name)
                arc = os.path.join('ASAMU_中文字幕_v1.3',
                                   os.path.relpath(full, NEW)).replace(os.sep, '/')
                z.write(full, arc)
    print('zip: %s (%d bytes)' % (ZIP, os.path.getsize(ZIP)))
    for row in files:
        print('  %-36s %10d  %s' % (row['path'], row['size'], row['md5']))


if __name__ == '__main__':
    main()
