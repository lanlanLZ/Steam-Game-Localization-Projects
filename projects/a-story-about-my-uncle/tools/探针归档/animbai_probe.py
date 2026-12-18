import urllib.request, re
u='https://animbai.com/zh/2021/04/03/all-udk-unreal-engine-3-download-link/'
r=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
html=urllib.request.urlopen(r, timeout=25).read().decode('utf-8','replace')
print('len', len(html))
open('_animbai.html','w',encoding='utf-8').write(html)
txt=re.sub(r'<script.*?</script>','',html,flags=re.S)
txt=re.sub(r'<[^>]+>','\n',txt)
lines=[l.strip() for l in txt.split('\n') if l.strip()]
idx=[i for i,l in enumerate(lines) if re.search(r'UDKInstall|2011-09|2012|下载', l)]
for i in idx[:40]: print(i, lines[i][:160])
