import UnityPy,sys
p=sys.argv[1]
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==int(sys.argv[2]):
        raw=o.get_raw_data()
        print("len",len(raw))
        print(raw[:160].hex())
        # ascii strings
        import re
        print([s.decode() for s in re.findall(rb'[\x20-\x7e]{4,}',raw)][:30])
