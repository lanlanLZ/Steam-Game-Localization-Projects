# encoding: utf-8
import io, json

p = r"__WORKSPACE__\scheherazade_cn\data\jparts\jpart_000.json"
d = json.load(io.open(p, "rb"))
n = 0
for k, v in d.items():
    i = v.find(u"\\")
    if i >= 0:
        n += 1
        print("idx", i, "len", len(v), "cp", [hex(ord(c)) for c in v[i:i + 6]])
        print(v[max(0, i - 30):i + 30].encode("utf-8"))
        if n >= 3:
            break
print("count_with_backslash", n)
