# -*- coding: utf-8 -*-
"""Rename the v1.3 package from "中文字幕" to "简体中文完整汉化".

- renames 发布/ASAMU_中文字幕_v1.3  ->  发布/ASAMU_简体中文完整汉化_v1.3
- updates manifest.json "name" and the README title / a short note
- drops the old zip and rebuilds it with the new folder name inside
"""
import io
import json
import os
import shutil
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REL = os.path.join(HERE, '..', '..', '01_发布包', 'ASAMU')
OLD_NAME = 'ASAMU_中文字幕_v1.3'
NEW_NAME = 'ASAMU_简体中文完整汉化_v1.3'
OLD_DIR = os.path.join(REL, OLD_NAME)
NEW_DIR = os.path.join(REL, NEW_NAME)
OLD_ZIP = os.path.join(REL, OLD_NAME + '.zip')
NEW_ZIP = os.path.join(REL, NEW_NAME + '.zip')

OLD_TITLE = 'A Story About My Uncle 简体中文补丁 v1.3'
NEW_TITLE = 'A Story About My Uncle 简体中文完整汉化 v1.3'


def main():
    # 1. folder rename
    if os.path.isdir(OLD_DIR):
        if os.path.isdir(NEW_DIR):
            shutil.rmtree(NEW_DIR)
        os.rename(OLD_DIR, NEW_DIR)
        print('dir renamed ->', NEW_NAME)
    elif not os.path.isdir(NEW_DIR):
        raise SystemExit('neither %s nor %s exists' % (OLD_DIR, NEW_DIR))

    # 2. manifest name
    mpath = os.path.join(NEW_DIR, 'manifest.json')
    with io.open(mpath, encoding='utf-8-sig') as f:
        man = json.load(f)
    man['name'] = u'A Story About My Uncle 简体中文完整汉化'
    with io.open(mpath, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('manifest name ->', man['name'], '| version', man['version'])

    # 3. README title + note
    rpath = os.path.join(NEW_DIR, 'README.txt')
    txt = io.open(rpath, encoding='utf-8-sig').read().replace('\r\n', '\n')
    if not txt.startswith(OLD_TITLE):
        raise SystemExit('README title mismatch: %r' % txt[:60])
    txt = NEW_TITLE + txt[len(OLD_TITLE):]
    note = (u'（v1.3 起不再只是字幕包：界面、菜单、设置、关卡名、HUD 提示、\n'
            u'  制作人员名单一并中文化，所以更名为「简体中文完整汉化」。\n'
            u'  v1.0–v1.2 的「中文字幕」包仍然可用，v1.3 是它的超集。）\n')
    lines = txt.split('\n')
    # lines[0] = title, lines[1] = '=====' underline
    lines.insert(2, note)
    txt = '\n'.join(lines)
    with open(rpath, 'wb') as f:
        f.write(txt.replace('\n', '\r\n').encode('utf-8-sig'))
    print('README title ->', NEW_TITLE)

    # 4. zip
    for z in (OLD_ZIP, NEW_ZIP):
        if os.path.exists(z):
            os.remove(z)
    with zipfile.ZipFile(NEW_ZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for root, _dirs, fs in os.walk(NEW_DIR):
            for name in sorted(fs):
                full = os.path.join(root, name)
                arc = os.path.join(NEW_NAME, os.path.relpath(full, NEW_DIR)).replace(os.sep, '/')
                z.write(full, arc)
    total = sum(os.path.getsize(os.path.join(r, f)) for r, _d, fs in os.walk(NEW_DIR) for f in fs)
    print('zip: %s' % NEW_ZIP)
    print('  entries %d, folder bytes %d, zip bytes %d'
          % (len(zipfile.ZipFile(NEW_ZIP).namelist()), total, os.path.getsize(NEW_ZIP)))


if __name__ == '__main__':
    main()
