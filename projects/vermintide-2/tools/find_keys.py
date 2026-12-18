d = open(r"__WORKSPACE__\vermintide2_cn\strings_bundle.bin",'rb').read()
for k in [b"markus_mercenary_passive_power_level_on_proc_desc", b"career_active_name_bw_4", b"victor_priest_6_3_desc", b"properties_block_cost"]:
    i = d.find(k)
    print(k.decode(), hex(i) if i>=0 else None)
    if i>=0:
        print("  ctx", d[max(0,i-32):i+len(k)+32].hex(' '))
