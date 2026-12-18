import csv
rows=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig")))
zhs=[r["zh"] for r in rows]
for s in ("躲避","超载不透明度","福利","定制","地主","推","%s已绑定到%s","毒气掷弹手","鼠特林机枪鼠"):
    print(repr(s), sum(1 for z in zhs if z.strip()==s), "exact")
