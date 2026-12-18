import json, re, collections
rows=json.load(open("after_hours_texts.json",encoding="utf-8"))
txt="\n".join(r["en"] for r in rows)
caps=collections.Counter(re.findall(r'\b[A-Z][A-Z0-9]{2,}\b', txt))
mixed=collections.Counter(re.findall(r'\b[a-zA-Z]*\d[a-zA-Z0-9]*\b', txt))
mails=set(re.findall(r'\S+@\S+\.\w+', txt))
print("全大写词/代码:", dict(caps))
print("\n含数字的单词:", dict(mixed))
print("\n邮箱:", mails)
# 出现频次最高的专名
prop=collections.Counter(re.findall(r'\b[A-Z][a-z]{2,}\b', txt))
print("\n专名 top20:", prop.most_common(20))
