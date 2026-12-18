d=open(r"__WORKSPACE__\vermintide2_cn\boot.bin","rb").read()
for k in (b"career_active_name_wh_2", b"markus_mercenary", b"Localize(", b"career_active_name_"):
    print(k, d.count(k))
# sample script paths
import re
paths=re.findall(rb"scripts/[\w/\.]+\.lua", d)
print("paths",len(paths))
for p in paths[:10]: print(" ",p)
