import re
d=open(r"__STEAM_DIR__\steamapps\common\Vermintide 2 SDK\ugc_uploader\ugc_tool.exe","rb").read()
ss=set(re.findall(rb"[\x20-\x7e]{4,}", d))
for s in sorted(ss):
    t=s.decode("ascii","ignore")
    if any(k in t.lower() for k in ("mod_bundle","bundle",".mod","content","upload","rename")):
        print(t[:100])
