import re, os, json
root=r"__USER_HOME__\Downloads\patch"
out=open("cjk_report.txt","w",encoding="utf-8")
def is_cjk(ch): return '\u4e00'<=ch<='\u9fff'
# UTF-8 runs
p8=re.compile(rb'(?:[\xe4-\xe9][\x80-\xbf][\x80-\xbf]){2,}')
# UTF-16LE runs: char in 4E00-9FFF -> low byte 00-FF, high byte 4E-9F; require >=3 consecutive and decoded all CJK
p16=re.compile(rb'(?:[\x00-\xff][\x4e-\x9f]){3,}')
# GBK: lead B0-F7, trail A1-FE
pgbk=re.compile(rb'(?:[\xb0-\xf7][\xa1-\xfe]){2,}')
for dp,dn,fn in os.walk(root):
    for f in fn:
        p=os.path.join(dp,f)
        try: d=open(p,'rb').read()
        except: continue
        rel=os.path.relpath(p,root)
        # utf8
        hits=[]
        for m in p8.finditer(d):
            try: s=m.group().decode('utf-8')
            except: continue
            if sum(is_cjk(c) for c in s)>=2: hits.append(s)
        if hits:
            out.write(f"\n### UTF8 {rel} hits={len(hits)}\n")
            for s in list(dict.fromkeys(hits))[:10]: out.write("  "+s[:60].replace("\n"," ")+"\n")
        # utf16
        hits=[]
        for m in p16.finditer(d):
            try: s=m.group().decode('utf-16le')
            except: continue
            if all(is_cjk(c) for c in s): hits.append(s)
        if hits:
            out.write(f"\n### UTF16 {rel} hits={len(hits)} total={sum(len(h) for h in hits)}\n")
            for s in list(dict.fromkeys(hits))[:10]: out.write("  "+s[:60].replace("\n"," ")+"\n")
        # gbk
        hits=[]
        for m in pgbk.finditer(d):
            try: s=m.group().decode('gbk')
            except: continue
            if sum(is_cjk(c) for c in s)>=2: hits.append(s)
        if hits:
            out.write(f"\n### GBK {rel} hits={len(hits)}\n")
            for s in list(dict.fromkeys(hits))[:10]: out.write("  "+s[:60].replace("\n"," ")+"\n")
out.close()
print("done")
