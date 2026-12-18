import json

base = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\snowbot_cn"
t = json.load(open(base + r"\locres_table.json", encoding="utf-8"))
rows = []
for i, s in enumerate(t):
    rows.append(f"{i}\t{s}")
open(base + r"\strings_en.txt", "w", encoding="utf-8").write("\n".join(rows))
print(len(t))
