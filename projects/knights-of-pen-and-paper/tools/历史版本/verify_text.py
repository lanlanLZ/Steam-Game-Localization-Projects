import UnityPy, re
from xml.etree import ElementTree as ET
p=r"__WORKSPACE__\build\new\knightspp_Data\resources.assets"
env=UnityPy.load(p); sf=env.file
print("objects",len(sf.objects))
for pid,o in sf.objects.items():
    if o.type.name!='TextAsset': continue
    t=o.read_typetree(); nm=t['m_Name']
    if not nm.startswith('EN_'): continue
    txt=t['m_Script']
    try:
        root=ET.fromstring(txt)
        n=len(root)
    except Exception as e:
        print(nm,"XML ERROR",e); continue
    han=sum(1 for e in root if re.search(r'[\u4e00-\u9fff]', e.text or ''))
    print(nm, "entries",n,"han",han, "bytes",len(txt.encode()))
