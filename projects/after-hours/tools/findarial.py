import re
p = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"
f=open(p,'rb')
hits=['Arial','Verdana','Tahoma','Calibri','Times','Georgia','Courier']
for i in range(0, 4700000, 1048576):
    pass
data=open(p,'rb').read(4700000)
for h in hits:
    idx=[m.start() for m in re.finditer(h.encode(), data)]
    print(h, idx[:10])
