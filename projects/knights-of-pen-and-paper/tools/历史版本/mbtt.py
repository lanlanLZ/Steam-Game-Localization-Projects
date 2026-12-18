import UnityPy
p=r"__USER_HOME__\Downloads\patch\knightspp_Data\sharedassets1.assets"
env=UnityPy.load(p)
for o in env.objects:
    if o.path_id==2274:
        print("type",o.type.name,"byte_size",o.byte_size)
        st=o.serialized_type
        print("st nodes",len(st.nodes) if st.nodes else None)
        if st.nodes:
            for n in st.nodes[:80]:
                print("  ",n.level,n.type,n.name,n.byte_size,n.index)
