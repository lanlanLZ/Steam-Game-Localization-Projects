# -*- coding: utf-8 -*-
import io, json
chunk = json.load(io.open(r"__WORKSPACE__\cn_all\chunks\chunk_006.json", encoding="utf-8"))
part = json.load(io.open(r"__WORKSPACE__\cn_all\parts\part_006.json", encoding="utf-8"))
n = 0
for c in chunk:
    if "{" in c["text"] and n < 5:
        print(c["text"][:110])
        print("  ->", part[c["key"]][:110])
        n += 1
