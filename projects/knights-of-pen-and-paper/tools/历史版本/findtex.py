import UnityPy,os
base=r"__USER_HOME__\Downloads\patch\knightspp_Data"
for root,dirs,files in os.walk(base):
    for f in files:
        if f.endswith('.assets') or f.endswith('.resource') or f in ('level0','level1','level2','mainData'):
            p=os.path.join(root,f)
            try: env=UnityPy.load(p)
            except Exception: continue
            for o in env.objects:
                if o.type.name!='Texture2D': continue
                try: d=o.read()
                except Exception: continue
                w=getattr(d,'m_Width',None); h=getattr(d,'m_Height',None)
                if w and (int(w)==1024 or int(h)==4096 or (int(w)==2048 and int(h)==4096)):
                    print(os.path.basename(p),o.path_id,getattr(d,'m_Name',None),w,h,getattr(d,'m_TextureFormat',None))
