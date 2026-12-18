# -*- coding: utf-8 -*-
# 生成菜单/界面字符串翻译文件（translate <lang> strings: 块）
import io, json, re, glob, sys

GAME = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
LANG = "chinese"
OUT = r"__WORKSPACE__\tl\chinese\strings_extra.rpy"

def esc(s):
    return s.replace(u"\\", u"\\\\").replace(u'"', u'\\"').replace(u"\n", u"\\n")

# 收集游戏里已有 tl 文件的 old 字符串，避免重复定义（Ren'Py 会直接报错）
existing = set()
for p in glob.glob(GAME + r"\tl\chinese\*.rpy"):
    if p.lower().endswith("strings_extra.rpy"):
        continue  # 本脚本生成的文件，重新生成时忽略自身
    _raw = io.open(p, "rb").read()
    if _raw.startswith("\xef\xbb\xbf"):
        _raw = _raw[3:]
    txt = _raw.decode("utf-8")
    for m in re.finditer(u'^\\s*old\\s+"((?:[^"\\\\]|\\\\.)*)"', txt, re.M):
        existing.add(m.group(1).replace(u'\\"', u'"').replace(u"\\\\", u"\\"))

data = {}
import os
for _src in (r"__WORKSPACE__\scheherazade_cn\data\strings\cn_menu_strings.json", r"__WORKSPACE__\scheherazade_cn\data\strings\cn_stats_strings.json", r"__WORKSPACE__\scheherazade_cn\data\strings\cn_names_strings.json", r"__WORKSPACE__\scheherazade_cn\data\strings\cn_seen_strings.json", r"__WORKSPACE__\scheherazade_cn\data\strings\cn_seen_strings2.json", r"__WORKSPACE__\scheherazade_cn\data\strings\cn_dates_strings.json"):
    if os.path.exists(_src):
        data.update(json.load(io.open(_src, encoding="utf-8")))
todo, skipped = [], []
for k, v in data.items():
    if not isinstance(k, unicode):
        k = k.decode("utf-8")
    if not isinstance(v, unicode):
        v = v.decode("utf-8")
    if k in existing:
        skipped.append(k)
    else:
        todo.append((k, v))

lines = [u"# 菜单/界面字符串翻译（由 DSH 生成）", u"", u"translate %s strings:" % LANG, u""]
for k, v in todo:
    lines.append(u'    old "%s"' % esc(k))
    lines.append(u'    new "%s"' % esc(v))
    lines.append(u"")

io.open(OUT, "w", encoding="utf-8").write(u"\n".join(lines))
print("entries", len(todo), "skipped(existing)", len(skipped))
for s in skipped:
    print("  SKIP", s[:60])
print("wrote", OUT)

