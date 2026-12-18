# -*- coding: utf-8 -*-
import ast, json, re

base = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn"
src = open(base + r"\tools\build_zh.py", encoding="utf-8").read()
tree = ast.parse(src)
zh = None
for node in tree.body:
    if isinstance(node, ast.Assign) and any(getattr(t, 'id', '') == 'ZH' for t in node.targets):
        zh = ast.literal_eval(node.value)
        break
print('entries', len(zh))
json.dump({str(k): v for k, v in zh.items()}, open(base + r"\zh_map.json", 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
