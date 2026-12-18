import UnityPy, sys, os
p, name, out = sys.argv[1], sys.argv[2], sys.argv[3]
env=UnityPy.load(p)
for o in env.objects:
    if o.type.name=='Texture2D':
        d=o.read()
        if d.m_Name==name:
            img=d.image
            img.save(out)
            print("saved", out, img.size, img.mode)
