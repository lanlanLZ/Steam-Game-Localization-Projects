import UnityPy, os, sys
out=open("ta_inventory.txt","w",encoding="utf-8")
def dump(p, tag):
    env=UnityPy.load(p)
    rows=[]
    for o in env.objects:
        if o.type.name=='TextAsset':
            try:
                d=o.read(); s=d.m_Script
                if isinstance(s,bytes):
                    try: s=s.decode('utf-8')
                    except: s=repr(s[:80])
                rows.append((d.m_Name,len(s),s[:70]))
            except Exception as e:
                rows.append(("ERR",0,str(e)[:60]))
    out.write(f"== {tag}: {len(rows)} TextAssets\n")
    for n,l,h in sorted(rows):
        out.write(f"  {n:48} len={l:>7} {h[:60]!r}\n")
files=[
 (r"__USER_HOME__\Downloads\patch\knightspp_Data\resources.assets","OLD resources.assets"),
 (r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets0.assets","OLD sharedassets0"),
 (r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets","OLD sharedassets1"),
 (r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets2.assets","OLD sharedassets2"),
 (r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets3.assets","OLD sharedassets3"),
 (r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\resources.assets","NEW resources.assets"),
 (r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets0.assets","NEW sharedassets0"),
 (r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets1.assets","NEW sharedassets1"),
 (r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets2.assets","NEW sharedassets2"),
]
for p,t in files:
    if os.path.exists(p):
        try: dump(p,t)
        except Exception as e: out.write(f"== {t} LOAD FAIL {e}\n")
out.close()
print("done")
