import json, csv, struct

base = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn"
en = json.load(open(base + r"\locres_table.json", encoding="utf-8"))

# re-read translations from build script
import importlib.util
spec = importlib.util.spec_from_file_location("build_zh", base + r"\tools\build_zh.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
ZH = mod.ZH

rows = []
for i, e in enumerate(en):
    en_text = e.replace("\r\n", "\\n")
    zh_text = ZH.get(i, e).replace("\r\n", "\\n")
    rows.append([i, en_text, zh_text])

with open(base + r"\翻译对照表.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "英文原文", "中文翻译"])
    w.writerows(rows)
print("rows", len(rows))
