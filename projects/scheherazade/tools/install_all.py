# -*- coding: utf-8 -*-
"""Install generated tl files into the game, then compile.

Usage: python -O install_all.py [--dry]
"""
import io, os, glob, shutil, sys

BASE = r"__WORKSPACE__"
SRC = os.path.join(BASE, "cn_all", "tl")
GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
DST = os.path.join(GAME, "tl", "chinese")

dry = "--dry" in sys.argv
files = sorted(glob.glob(os.path.join(SRC, "*.rpy")))
if not os.path.isdir(DST):
    os.makedirs(DST)

installed = 0
for p in files:
    name = os.path.basename(p)
    dp = os.path.join(DST, name)
    if dry:
        print("DRY copy %s" % name)
        continue
    shutil.copyfile(p, dp)
    c = dp + "c"
    if os.path.exists(c):
        os.remove(c)
    installed += 1

print("installed=%d (dry=%s)" % (installed, dry))
