import re, struct, UnityPy
from xml.etree import ElementTree as ET
OLD=r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets"
d=open(OLD,'rb').read()
def old_ta(name):
    nm=name.encode(); i=d.find(nm)
    ln=struct.unpack_from('<i',d,i-4)[0]; o=i+ln; o=(o+3)&~3
    sl=struct.unpack_from('<i',d,o)[0]
    return d[o+4:o+4+sl].decode('utf8')
def entries(txt):
    root=ET.fromstring(txt)
    return {e.get('name'):(e.text or '') for e in root}
names=['EN_Campaign_ArenaGladiators','EN_Campaign_WhereTheJourneyBegins','EN_Characters','EN_Chat','EN_DynamicDescriptions','EN_Generic','EN_Interface','EN_Items','EN_Places','EN_Skills']
old={}
for n in names:
    old.update(entries(old_ta(n)))
print("old entries",len(old))
env=UnityPy.load(r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets")
new={}
for pid,o in env.file.objects.items():
    if o.type.name!='TextAsset': continue
    t=o.read_typetree(); nm=t['m_Name']
    if not nm.startswith('EN_') or nm.startswith('EN_Sheet'): continue
    txt=t['m_Script']
    new[nm]=(txt,entries(txt))
for nm,(txt,e) in new.items():
    print(nm,len(e),"tail",repr(txt[-40:]))
print("new total",sum(len(e) for _,e in new.values()))
ph=re.compile(r'\{\d+\}')
mism=[]
for nm,(txt,e) in new.items():
    for k,v in e.items():
        ov=old.get(k)
        if ov is None: continue
        a=set(ph.findall(v)); b=set(ph.findall(ov))
        if a!=b: mism.append((k,sorted(a),sorted(b),v[:40],ov[:40]))
print("placeholder mismatches",len(mism))
for m in mism[:20]: print(m)
