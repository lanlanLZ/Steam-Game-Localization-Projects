import json
runs = json.load(open(r"__WORKSPACE__\vermintide2_cn\runs.json", encoding="utf-8"))
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin","rb").read()
out=[]
for i,r in enumerate(runs[:40]):
    s = d[r["start"]:r["end"]].split(b"\x00",1)[0].decode("utf-8","replace")
    out.append(f'{i:3d} {r["start"]:#010x} n={r["count"]:5d} ascii={r["ascii"]:.3f} cjk={r["cjk"]} | {s[:70]}')
open(r"__WORKSPACE__\vermintide2_cn\runs_preview.txt","w",encoding="utf-8").write("\n".join(out))
print("ok")
