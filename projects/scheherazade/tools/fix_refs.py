# -*- coding: utf-8 -*-
"""修正工具脚本里指向根目录字符串 JSON 的绝对路径（兼容单/双反斜杠写法）。"""
import io
import os

BASE = u"__WORKSPACE__\\scheherazade_cn\\tools"
NAMES = [u"cn_dates_strings.json", u"cn_menu_strings.json", u"cn_names_strings.json",
         u"cn_seen_strings.json", u"cn_seen_strings2.json", u"cn_stats_strings.json"]

changed = 0
for base, _, files in os.walk(BASE):
    for fn in files:
        if not fn.lower().endswith((u".py", u".ps1", u".rpy")):
            continue
        path = os.path.join(base, fn)
        try:
            raw = io.open(path, "r", encoding="utf-8").read()
        except Exception:
            continue
        new = raw
        for name in NAMES:
            new = new.replace(u"__WORKSPACE__\\\\" + name,
                              u"__WORKSPACE__\\\\scheherazade_cn\\\\data\\\\strings\\\\" + name)
            new = new.replace(u"__WORKSPACE__\\" + name,
                              u"__WORKSPACE__\\scheherazade_cn\\data\\strings\\" + name)
            new = new.replace(u"__WORKSPACE__/" + name,
                              u"__WORKSPACE__/scheherazade_cn/data/strings/" + name)
        if new != raw:
            io.open(path, "w", encoding="utf-8").write(new)
            changed += 1
            print("updated " + fn)
print("files=%d" % changed)
