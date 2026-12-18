# -*- coding: utf-8 -*-
import json, importlib.util, os

base = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn"
table = json.load(open(base + r"\locres_table.json", encoding="utf-8"))

spec = importlib.util.spec_from_file_location("build_zh", base + r"\tools\build_zh.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
ZH = mod.ZH

pairs = []
seen = set()
for i, en in enumerate(table):
    zh = ZH.get(i)
    if not zh:
        continue
    en_norm = " ".join(en.split())
    if not en_norm or en_norm in seen:
        continue
    seen.add(en_norm)
    pairs.append({"en": en_norm, "zh": zh.replace("\r\n", "\n")})

json.dump(pairs, open(base + r"\dict.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("pairs", len(pairs))
