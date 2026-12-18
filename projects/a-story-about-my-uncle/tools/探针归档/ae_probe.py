import json,urllib.request
def get(u):
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
    return urllib.request.urlopen(r,timeout=60).read()
for item in ['udkbeta-2011','udkbeta-2012','udk-2012-05','udkbetal-2012']:
    try:
        d=json.loads(get(f'https://archive.org/metadata/{item}'))
        fs=d.get('files',[])
        big=[(f['name'],int(f.get('size',0))) for f in fs if f['name'].lower().endswith(('.exe','.zip','.7z','.rar','.iso','.msi'))]
        print(item,'title=',d.get('metadata',{}).get('title'),'files=',len(fs),'big=',len(big))
        for n,s in sorted(big,key=lambda x:-x[1])[:12]: print('   ',n,f'{s/1e9:.2f} GB')
    except Exception as e:
        print(item,'ERR',type(e).__name__,e)
