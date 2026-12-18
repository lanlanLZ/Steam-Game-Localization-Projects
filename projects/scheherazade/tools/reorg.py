# -*- coding: utf-8 -*-
"""一次性整理：把 Scheherazade 汉化的工作产物收进 scheherazade_cn 文件夹。"""
import io
import os
import shutil

ROOT = u"__WORKSPACE__"
DEST = os.path.join(ROOT, u"scheherazade_cn")

DIRS = [
    (u"cn_all", os.path.join(DEST, u"data", u"cn_all")),
    (u"cn_dump", os.path.join(DEST, u"data", u"cn_dump")),
    (u"cn_tl", os.path.join(DEST, u"data", u"cn_tl")),
    (u"tl", os.path.join(DEST, u"data", u"tl")),
    (u"shots", os.path.join(DEST, u"shots")),
]

PATCH_FILES = [u"zz_cn.rpy", u"zz_cn_patterns.rpy"]
PROBE_FILES = [u"zz_dsh_probe.rpy"]
DOC_FILES = [u"汉化说明-全量版.md", u"汉化说明-试点版.md"]
LOG_FILES = [u"compile_out.txt", u"run_out.txt", u"traceback.txt",
             u"_dups.txt", u"_prev.txt", u"_prev2.txt", u"_prev3.txt"]

SKIP_EXT = (u".md", u".html", u".txt", u".json")


def ensure(p):
    if not os.path.isdir(p):
        os.makedirs(p)


def move(src, dst):
    if not os.path.exists(src):
        return False
    ensure(os.path.dirname(dst))
    if os.path.exists(dst):
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        else:
            os.remove(dst)
    shutil.move(src, dst)
    return True


def main():
    ensure(DEST)
    ensure(os.path.join(DEST, u"tools"))
    ensure(os.path.join(DEST, u"patch", u"game"))
    ensure(os.path.join(DEST, u"docs"))
    ensure(os.path.join(DEST, u"data", u"logs"))

    moved = []

    for name, dst in DIRS:
        if move(os.path.join(ROOT, name), dst):
            moved.append(name)

    for name in PATCH_FILES:
        if move(os.path.join(ROOT, name), os.path.join(DEST, u"patch", u"game", name)):
            moved.append(name)

    for name in PROBE_FILES:
        if move(os.path.join(ROOT, name), os.path.join(DEST, u"tools", name)):
            moved.append(name)

    for name in DOC_FILES:
        if move(os.path.join(ROOT, name), os.path.join(DEST, u"docs", name)):
            moved.append(name)

    for name in LOG_FILES:
        if move(os.path.join(ROOT, name), os.path.join(DEST, u"data", u"logs", name)):
            moved.append(name)

    if move(os.path.join(ROOT, u"uninstall_cn.ps1"),
            os.path.join(DEST, u"patch", u"uninstall_cn.ps1")):
        moved.append(u"uninstall_cn.ps1")

    # 根目录剩下的一次性脚本全部进 tools。
    tools = os.path.join(DEST, u"tools")
    for name in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, name)
        if not os.path.isfile(p):
            continue
        ext = os.path.splitext(name)[1].lower()
        if ext in (u".py", u".ps1"):
            try:
                move(p, os.path.join(tools, name))
                moved.append(name)
            except Exception as e:
                print("skip %s: %s" % (name, e))

    # 修正脚本里的绝对路径。
    repl = [
        (u"__WORKSPACE__\\\\cn_all", u"__WORKSPACE__\\\\scheherazade_cn\\\\data\\\\cn_all"),
        (u"__WORKSPACE__\\\\cn_dump", u"__WORKSPACE__\\\\scheherazade_cn\\\\data\\\\cn_dump"),
        (u"__WORKSPACE__\\\\cn_tl", u"__WORKSPACE__\\\\scheherazade_cn\\\\data\\\\cn_tl"),
        (u"__WORKSPACE__\\\\shots", u"__WORKSPACE__\\\\scheherazade_cn\\\\shots"),
        (u"__WORKSPACE__\\\\tl\\\\", u"__WORKSPACE__\\\\scheherazade_cn\\\\data\\\\tl\\\\"),
        (u"__WORKSPACE__/scheherazade_cn/data/cn_all", u"__WORKSPACE__/scheherazade_cn/data/cn_all"),
        (u"__WORKSPACE__/scheherazade_cn/data/cn_dump", u"__WORKSPACE__/scheherazade_cn/data/cn_dump"),
        (u"__WORKSPACE__/scheherazade_cn/data/cn_tl", u"__WORKSPACE__/scheherazade_cn/data/cn_tl"),
        (u"__WORKSPACE__/scheherazade_cn/shots", u"__WORKSPACE__/scheherazade_cn/shots"),
        (u"__WORKSPACE__/scheherazade_cn/data/tl/", u"__WORKSPACE__/scheherazade_cn/data/tl/"),
    ]
    changed = 0
    for base, _, files in os.walk(DEST):
        for fn in files:
            if not fn.lower().endswith((u".py", u".ps1", u".rpy", u".md")):
                continue
            path = os.path.join(base, fn)
            try:
                raw = io.open(path, "r", encoding="utf-8").read()
            except Exception:
                continue
            new = raw
            for a, b in repl:
                new = new.replace(a, b)
            if new != raw:
                io.open(path, "w", encoding="utf-8").write(new)
                changed += 1

    print("moved=%d paths_updated=%d" % (len(moved), changed))
    for name in moved:
        print("  " + name)


if __name__ == "__main__":
    main()
