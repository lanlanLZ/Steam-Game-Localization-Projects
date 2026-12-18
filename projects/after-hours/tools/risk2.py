import json, re
rows=json.load(open("after_hours_texts.json",encoding="utf-8"))
print("### 含数字 ###")
for r in rows:
    if re.search(r'\d', r["en"]):
        print(f"[{r['id']}]", r["en"][:230].replace("\r\n"," | "))
print("\n### 含 password/code/login ###")
for r in rows:
    if re.search(r'password|passcode|code\b|log ?in|encrypt|decrypt', r["en"], re.I):
        print(f"[{r['id']}]", r["en"][:230].replace("\r\n"," | "))
