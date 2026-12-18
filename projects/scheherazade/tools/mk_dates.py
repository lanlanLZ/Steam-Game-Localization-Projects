# -*- coding: utf-8 -*-
# 生成日期字符串翻译（"Apr. 1 ,1931" -> "1931年4月1日"）
import io, re, json

M = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}

lines = [l.rstrip("\n") for l in io.open(r"__WORKSPACE__\cn_dump\missing.txt", encoding="utf-8") if l.strip()]
pat = re.compile(r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\.\s*(\d+)\s*,\s*(\d{4})$")

out = {}
for s in lines:
    m = pat.match(s)
    if not m:
        continue
    mon, day, year = m.group(1), int(m.group(2)), m.group(3)
    out[s] = u"%s年%d月%d日" % (year, M[mon], day)

with io.open(r"__WORKSPACE__\scheherazade_cn\data\strings\cn_dates_strings.json", "w", encoding="utf-8") as f:
    f.write(json.dumps(out, ensure_ascii=False, indent=1))

print(len(out))
