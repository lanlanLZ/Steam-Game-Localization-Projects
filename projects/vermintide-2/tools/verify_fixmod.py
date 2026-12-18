import csv, io
p=r"__WORKSPACE__\vermintide2_cn\fixmod\VCNFix.mod"
raw=open(p,'rb').read()
print("bytes",len(raw),"bom",raw[:3]==b'\xef\xbb\xbf')
txt=raw.decode("utf-8")
print("first line:",txt.splitlines()[0])
fixes=list(csv.DictReader(open(r"__WORKSPACE__\vermintide2_cn\review\placeholder_order_fixes.csv",encoding="utf-8-sig")))
k=fixes[9]["zh_current"]; v=fixes[9]["zh_fixed"]
print("key in file:", k in txt, "value in file:", v in txt)
print("dictionary entries:", txt.count('"] = "'))
# crude syntax sanity
print("braces", txt.count("{"), txt.count("}"))
