# -*- coding: utf-8 -*-
import io, json
d = json.load(io.open(r"__WORKSPACE__\cn_all\chunks\chunk_000.json", encoding="utf-8"))
print("count", len(d), "chars", sum(len(x["text"]) for x in d))
for x in d[:6]:
    print(x["n"], x["who"], repr(x["text"])[:120])
