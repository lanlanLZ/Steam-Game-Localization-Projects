# encoding: utf-8
import io, json

p = r"__WORKSPACE__\scheherazade_cn\data\jparts\jpart_000.json"
raw = io.open(p, "rb").read()
print(repr(raw[:160]))
d = json.loads(raw.decode("utf-8"))
for k, v in d.items():
    if u"\\u" in v:
        print("FOUND", repr(v[:100]))
        break
else:
    print("no literal backslash-u found")
