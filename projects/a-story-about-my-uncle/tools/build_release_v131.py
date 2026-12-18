"""Build 发布/ASAMU_简体中文完整汉化_v1.3.1 from the v1.3 tree with the
zero-movement map packages (work/maps_v3) swapped in."""
import hashlib
import json
import os
import shutil
import zipfile

BASE = r'__PROJECT_ROOT__'
PUB = r'__RELEASE_DIR__\ASAMU'
OLD = os.path.join(PUB, 'ASAMU_简体中文完整汉化_v1.3')
NEW = os.path.join(PUB, 'ASAMU_简体中文完整汉化_v1.3.1')
MAPS = os.path.join(BASE, 'work', 'maps_v3')
ZIP = NEW + '.zip'
VERSION = '1.3.1'

FIX_NOTE = (
    'v1.3.1 修复\n'
    '----------\n'
    'v1.3 有一个严重问题：过了序章之后加载下一关会一直卡在加载画面。\n'
    '原因是关卡包重新排版后，包里每个对象的位置都整体前移了（缓冲区长度\n'
    '变化），引擎读到错位的数据就会卡死。\n'
    'v1.3.1 把关卡包全部改成「零位移」重做：每个对象在包内的位置与大小和\n'
    '原版逐字节一致，只在原英文字符串占用的字节空间内换成中文，因此不会\n'
    '再卡。安装在 v1.3 之上直接覆盖即可；请勿再使用 v1.3。\n'
)


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def read_text(p):
    with open(p, 'rb') as f:
        raw = f.read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    return raw[3:].decode('utf-8') if bom else raw.decode('utf-8'), bom


def write_text(p, txt, bom):
    data = (b'\xef\xbb\xbf' if bom else b'') + txt.replace('\r\n', '\n').replace('\n', '\r\n').encode('utf-8')
    with open(p, 'wb') as f:
        f.write(data)


def main():
    if os.path.isdir(NEW):
        shutil.rmtree(NEW)
    shutil.copytree(OLD, NEW)
    os.makedirs(os.path.join(NEW, 'files', 'Maps'), exist_ok=True)

    # 1. swap in the fixed map packages
    for name in sorted(os.listdir(MAPS)):
        if name.endswith('.upk'):
            shutil.copy2(os.path.join(MAPS, name), os.path.join(NEW, 'files', 'Maps', name))

    # 2. rewrite manifest
    mpath = os.path.join(NEW, 'manifest.json')
    man = json.load(open(mpath, encoding='utf-8'))
    man['name'] = 'A Story About My Uncle 简体中文完整汉化'
    man['version'] = VERSION
    files = []
    for rel in man['files']:
        p = os.path.join(NEW, 'files', rel['path'].replace('/', os.sep))
        files.append({'path': rel['path'], 'size': os.path.getsize(p), 'md5': md5(p)})
    man['files'] = files
    man['total_size'] = sum(f['size'] for f in files)
    with open(mpath, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(man, f, ensure_ascii=False, indent=1)
        f.write('\n')

    # 3. README: bump version line, list the fix first
    rpath = os.path.join(NEW, 'README.txt')
    txt, bom = read_text(rpath)
    txt = txt.replace('\r\n', '\n')
    txt = txt.replace('简体中文完整汉化 v1.3\n', '简体中文完整汉化 v1.3.1\n', 1)
    anchor = '  v1.0–v1.2 的「中文字幕」包仍然可用，v1.3 是它的超集。）\n'
    assert anchor in txt, 'README anchor missing'
    txt = txt.replace(anchor, anchor + '\n' + FIX_NOTE, 1)
    write_text(rpath, txt, bom)

    # 4. zip
    if os.path.exists(ZIP):
        os.remove(ZIP)
    with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for root, _dirs, names in os.walk(NEW):
            for n in sorted(names):
                full = os.path.join(root, n)
                rel = os.path.relpath(full, NEW).replace(os.sep, '/')
                zi = zipfile.ZipInfo(rel)
                zi.flag_bits |= 0x800
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o600 << 16
                with open(full, 'rb') as f:
                    z.writestr(zi, f.read(), compresslevel=6)

    print('zip', ZIP, os.path.getsize(ZIP))
    with zipfile.ZipFile(ZIP) as z:
        bad = z.testzip()
        print('testzip', 'ok' if bad is None else bad, 'entries', len(z.namelist()))
    print('total_size', man['total_size'], 'files', len(files))
    for f in files:
        print('   %-40s %11d %s' % (f['path'], f['size'], f['md5']))


if __name__ == '__main__':
    main()
