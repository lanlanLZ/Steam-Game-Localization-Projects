# encoding: utf-8
import io, json

p = r"__WORKSPACE__\scheherazade_cn\data\cn_dump\journal_missing.json"
d = json.load(io.open(p, "rb"))
print("count=%d max=%d tiny=%d" % (len(d), max(len(x) for x in d), sum(1 for x in d if len(x) < 40)))
for x in d[:3]:
    print("---")
    print(x[:160].encode("utf-8"))
