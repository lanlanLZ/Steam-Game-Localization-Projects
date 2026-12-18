import UnityPy,struct
p=r"__STEAM_DIR__\steamapps\common\Knights of Pen and Paper\knightspp_Data\sharedassets2.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.type.name=='MonoBehaviour' and o.path_id==89: raw=o.get_raw_data()
print("len",len(raw))
i=raw.find(b'font_currency'); print("font_currency at",i)
print(raw[i-40:i+40].hex(' '))
print("ints around:",[(off,struct.unpack_from('<i',raw,off)[0]) for off in range(i-40,i+4,4)])
print("first 100 bytes:",raw[:100].hex(' '))
