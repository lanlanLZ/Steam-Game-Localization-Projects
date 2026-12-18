import urllib.request
fid='0BwdaIX9MOKKQeGtyektJcVg2MHc'
urls=[f'https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t',
      f'https://drive.google.com/uc?export=download&id={fid}&confirm=t']
for u in urls:
    try:
        r=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'}, method='HEAD')
        with urllib.request.urlopen(r, timeout=20) as f:
            print(u[:60],'->',f.status, f.headers.get('Content-Length'), f.headers.get('Content-Type'))
    except Exception as e:
        print(u[:60],'ERR',type(e).__name__,e)
