import csv
zh=[r["zh"] for r in csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\en_zh.csv",encoding="utf-8-sig"))]
pairs=[("战力","威力"),("踉跄","硬直"),("体力","耐力"),("穿透","劈砍"),("韧性","坚韧"),("恩惠","祝福"),("暴击","致命一击"),("过载","超载"),("格挡","招架"),("闪避","躲避")]
for a,b in pairs:
    ca=sum(s.count(a) for s in zh); cb=sum(s.count(b) for s in zh)
    print(f"{a}={ca}  {b}={cb}")
