# -*- coding: utf-8 -*-
import sys, struct
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\UnityPy_pylibs")
sys.path.insert(0, r"__TOOLS_DIR__\01_Python\pylib")
import UnityPy
ROOT=r"__PROJECT_ROOT__"
env=UnityPy.load(ROOT+r"\00_勘察\_orig\level4.orig")
sf=list(env.files.values())[0]
raw=sf.objects[25147].get_raw_data()
def strings(raw,a,b):
    out=[];i=a
    while i<min(b,len(raw)-4):
        ln=struct.unpack_from("<i",raw,i)[0]
        if 2<=ln<=200 and i+4+ln<=len(raw):
            try:
                s=raw[i+4:i+4+ln].decode("utf-8")
                if all(32<=ord(c)<127 or c in "\n\t" or ord(c)>0x7f for c in s) and any(ch.isalpha() for ch in s):
                    out.append((i,s)); i+=4+ln+((-ln)%4); continue
            except UnicodeDecodeError: pass
        i+=1
    return out
for (a,b) in [(860,1240),(36900,37120),(37480,37680),(152100,152400)]:
    print(f"=== {a}-{b}")
    for off,s in strings(raw,a,b): print("   ",off,repr(s[:70]))
