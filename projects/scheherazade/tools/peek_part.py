# -*- coding: utf-8 -*-
import io, json
chunk = json.load(io.open(r"__WORKSPACE__\cn_all\chunks\chunk_000.json", encoding="utf-8"))
part = json.load(io.open(r"__WORKSPACE__\cn_all\parts\part_000.json", encoding="utf-8"))
for c in chunk[:8]:
    print(c["n"], "|", c["text"][:70].replace("\n","\\n"))
    print("  ->", part[c["key"]][:70].replace("\n","\\n"))
