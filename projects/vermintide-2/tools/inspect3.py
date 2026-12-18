import re
d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
probe = b"Why did I even get out of bed today"
i = d.find(probe)
print("en at", hex(i))
print(d[i-64:i+len(probe)+64].hex(' '))
print(repr(d[i-64:i+len(probe)+64]))
# nearest zh-looking run after
zh = re.compile(rb'(?:[\x81-\xfe][\x40-\xfe]){4,}')
m = zh.search(d, i)
print("zh candidate at", hex(m.start()) if m else None)
if m:
    raw = m.group(0)
    for enc in ('gbk','gb18030','big5','utf-8'):
        try: print(enc, '->', raw.decode(enc))
        except Exception as e: print(enc, 'fail')
