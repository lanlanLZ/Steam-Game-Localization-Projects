import io, json
d=json.load(io.open(r"__WORKSPACE__\cn_dump\dump.json",encoding="utf-8"))
n=0
for f in d["files"]:
    if not f["file"].endswith("tutorial.rpy"): continue
    for b in f["blocks"]:
        codes="\n".join(b.get("codes") or [])
        if "menu:" in codes or "$" in codes and "menu" in codes:
            print("LINE", b["line"], "ID", b["id"])
            print(codes[:600])
            print("---")
            n+=1
            if n>=6: raise SystemExit
print("total", len(d["files"]))
