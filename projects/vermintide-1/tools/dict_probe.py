import sys, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
p = r"__USER_HOME__\OneDrive\文档\deepseek-harness\default-workspace\vermintide_cn\atlas\ali213.d12"
d = open(p,'rb').read()
print("size", len(d))
print("--- first 1500 bytes as gbk ---")
print(d[:1500].decode('gbk','replace'))
print("--- count of markers ---")
for m in [b'xfhsm_res_No.', b'xfhsm_res_ENG_Start', b'xfhsm_res_CHI_Start', b'.dat:', b'LocalGames']:
    print(m, d.count(m))
print("--- unique .dat:offset patterns sample ---")
offs = re.findall(rb'([0-9a-fA-F]{8})h\.dat:([0-9A-Fa-f]{8})h', d)
print(len(offs), offs[:5])
