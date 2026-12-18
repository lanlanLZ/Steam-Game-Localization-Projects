"""Build a `.mod` file (a zip: config.json + patch/*.lua) and install it.

Usage:
    python build_mod.py <mod-name> <patch-basename> [--install]

Example:
    python build_mod.py FontProbe6 fontprobe6 --install
"""
import os
import shutil
import sys
import zipfile

MODS_SRC = r"__WORKSPACE__\vermintide_cn\mod"
BUILD = r"__WORKSPACE__\_build"
GAME_MODS = r"__STEAM_LIBRARY__\steamapps\common\Warhammer End Times Vermintide\Mod\mods"

CONFIG = """{
\t"mod_name": "%(name)s",
\t"version": "1.0.0",
\t"author": "dsh",
\t"patch": [
\t\t"patch/%(patch)s"
\t]
}
"""


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    name, patch = argv[1], argv[2]
    install = '--install' in argv
    src = os.path.join(MODS_SRC, 'FontProbe', 'patch', patch + '.lua')
    if not os.path.exists(src):
        print('missing source:', src)
        return 1
    os.makedirs(BUILD, exist_ok=True)
    dst = os.path.join(BUILD, name + '.mod')
    if os.path.exists(dst):
        os.remove(dst)
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('config.json', CONFIG % dict(name=name, patch=patch))
        z.write(src, 'patch/%s.lua' % patch)
    print('built %s (%d bytes)' % (dst, os.path.getsize(dst)))
    if install:
        os.makedirs(GAME_MODS, exist_ok=True)
        for old in os.listdir(GAME_MODS):
            if old.startswith('FontProbe'):
                os.remove(os.path.join(GAME_MODS, old))
                print('removed old', old)
        shutil.copy(dst, GAME_MODS)
        print('installed to', GAME_MODS)
        log = os.path.join(os.path.dirname(GAME_MODS), '..', 'binaries', 'fontprobe.log')
        log = os.path.normpath(log)
        if os.path.exists(log):
            os.remove(log)
            print('cleared old log')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
