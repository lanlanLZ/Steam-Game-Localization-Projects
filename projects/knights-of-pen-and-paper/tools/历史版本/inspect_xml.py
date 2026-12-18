import UnityPy, re, os
D = r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data"
env = UnityPy.load(os.path.join(D,"resources.assets"))
for pid,obj in env.file.objects.items():
    if obj.type.name!="TextAsset": continue
    t = obj.read()
    name = t.m_Name
    if name != "EN_Interface": continue
    s = t.m_Script
    print("len", len(s))
    print(s[:600].replace("\r","\\r"))
    entries = re.findall(r'<entry ([^>]*)>(.*?)</entry>', s, re.S)
    print("entries:", len(entries))
    empty = [k for k,v in entries if not v.strip()]
    print("empty values:", len(empty), empty[:10])
    keys = [k for k,_ in entries]
    print("attr samples:", keys[:3])
    # count han
    han = sum(1 for _,v in entries if re.search(r'[\u4e00-\u9fff]', v))
    print("han entries:", han)
    for k,v in entries[:5]:
        print(repr(k), repr(v)[:60])
