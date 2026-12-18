import urllib.request, re
r=urllib.request.Request('https://www.gildor.org/projects/umodel/compat', headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(r, timeout=20).read().decode('utf-8', 'replace')
open('_compat.html','w',encoding='utf-8').write(html)
txt=re.sub(r'<[^>]+>','\n',html)
lines=[l.strip() for l in txt.split('\n') if l.strip()]
for i,l in enumerate(lines):
    if 'Uncle' in l:
        print('---', i, l)
        print('\n'.join(lines[max(0,i-2):i+6]))
print('=== UDK mentions ===')
for i,l in enumerate(lines):
    if re.search(r'UDK|Unreal Development Kit', l):
        print(i, l[:200])
