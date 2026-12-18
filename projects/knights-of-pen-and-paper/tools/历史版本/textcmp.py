import UnityPy,struct,re,json,os
def load_tas(path):
    env=UnityPy.load(path); out={}
    for o in env.objects:
        if o.type.name!='TextAsset': continue
        raw=o.get_raw_data()
        nl=struct.unpack_from('<i',raw,0)[0]; name=raw[4:4+nl].decode('utf8','replace')
        off=(4+nl+3)&~3; sl=struct.unpack_from('<i',raw,off)[0]
        out[name]=raw[off+4:off+4+sl]
    return out
old=load_tas(r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets")
new=load_tas(r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets")
ent=re.compile(r'<entry name="([^"]+)">(.*?)</entry>',re.S)
def entries(b):
    return dict(ent.findall(b.decode('utf8','replace')))
print("OLD textassets",len(old),"NEW",len(new))
print("OLD EN:",sorted(k for k in old if k.startswith('EN_')))
print("NEW EN:",sorted(k for k in new if k.startswith('EN_')))
print("NEW ZH:",sorted(k for k in new if k.startswith('ZH')), {k:new[k][:80] for k in new if k.startswith('ZH')})
tot_old=tot_both=0; onlynew=0; chars=set()
for name,b in old.items():
    if not name.startswith('EN_'): continue
    eo=entries(b); en=entries(new.get(name,b'<entries></entries>'))
    tot_old+=len(eo); both=set(eo)&set(en); tot_both+=len(both); onlynew+=len(set(en)-set(eo))
    for k in both:
        s=eo[k].replace(' ','')
        chars|=set(s)
    print(f"  {name}: old={len(eo)} new={len(en)} both={len(both)} onlyNew={len(set(en)-set(eo))} onlyOld={len(set(eo)-set(en))}")
print("total old",tot_old,"both",tot_both,"onlyNew",onlynew,"chars",len(chars))
cjk=[c for c in chars if '\u4e00'<=c<='\u9fff']
print("cjk chars",len(cjk),"non-cjk",sorted(c for c in chars if not('\u4e00'<=c<='\u9fff'))[:40])
json.dump(sorted(chars),open('needed_chars.json','w'),ensure_ascii=False)
