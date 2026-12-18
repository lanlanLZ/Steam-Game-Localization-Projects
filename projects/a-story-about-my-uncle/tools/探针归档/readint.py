import sys,io,os,re
p=r"__STEAM_DIR__\steamapps\common\A Story About My Uncle\ASAMU\Localization\INT\ASAMU.int"
raw=open(p,'rb').read()
print('size',len(raw),'head',raw[:8].hex())
for enc in ('utf-16','utf-8-sig','cp1252'):
    try:
        t=raw.decode(enc); print('decoded with',enc,'chars',len(t)); break
    except Exception as e: print('fail',enc,e)
lines=t.replace('\r\n','\n').split('\n')
print('lines',len(lines))
print('--- first 40 ---')
for l in lines[:40]: print(repr(l))
print('--- sections ---')
for l in lines:
    if l.startswith('['): print(l)
