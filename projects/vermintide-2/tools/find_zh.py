import re
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
terms = ["驱役亡灵","西耶那","伤害降低","战力","天赋","鼠疫","巴丁","凯瑞莲"]
for t in terms:
    for enc in ("utf-8","gbk"):
        try:
            b = t.encode(enc)
        except Exception:
            continue
        idx = d.find(b)
        print(f"{t} {enc}: {'found at '+hex(idx) if idx>=0 else 'none'}")
        if idx>=0:
            print("   ctx:", d[max(0,idx-40):idx+60].decode(enc,'replace')[:100])
