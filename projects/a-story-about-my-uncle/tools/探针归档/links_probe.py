import urllib.request, json, re
def get(u, t=12):
    r=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    with urllib.request.urlopen(r, timeout=t) as f:
        return f.status, f.read()
urls = [
 'https://archive.org/metadata/udkbeta-2011',
 'https://archive.org/metadata/udkbeta-2012',
 'https://archive.org/metadata/udk',
 'https://www.gildor.org/projects/umodel/compat',
]
for u in urls:
    try:
        s,b = get(u)
        print(u, '->', s, len(b), 'bytes')
        if 'archive.org/metadata' in u and s==200:
            d=json.loads(b)
            print('   title:', d.get('metadata',{}).get('title'))
            big=[(f['name'], int(f.get('size',0))) for f in d.get('files',[]) if f['name'].lower().endswith(('.exe','.zip','.7z','.rar','.iso'))]
            for n,sz in sorted(big, key=lambda x:-x[1])[:10]:
                print('   ', n, f'{sz/1e9:.2f} GB')
    except Exception as e:
        print(u, 'ERR', type(e).__name__, e)
