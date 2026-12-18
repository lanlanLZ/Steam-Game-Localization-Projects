"""Build glossary.json: the tokens / proper names that must survive translation."""
import json
import re

TEXTS = r"__WORKSPACE__\after_hours_texts.json"
OUT = r"__WORKSPACE__\glossary.json"

NAMES = ["Henry Rearden", "Yan Nard", "Ragnar Dustshield", "Ekks Karyykh", "Mos"]
# words that are all-caps but not puzzle tokens
STOPWORDS = set("""A I OK TV PC KGB FBI CIA UFO USA UK DVD CD VHS FBI NASA AT&T IBM
THE AND FOR YOU NOT ARE WAS HAS BUT ALL CAN ONE TWO NEW NOW OUT""".split())

texts = json.load(open(TEXTS, encoding="utf-8"))
tokens = {}
for item in texts:
    s = item["en"]
    for name in NAMES:
        if name in s:
            tokens.setdefault(name, {"kind": "proper_name", "ids": []})["ids"].append(item["id"])
    for m in re.finditer(r"\b[A-Z][A-Z0-9]{2,}\b", s):
        w = m.group(0)
        if w in STOPWORDS:
            continue
        tokens.setdefault(w, {"kind": "code", "ids": []})["ids"].append(item["id"])
    for m in re.finditer(r"\b[A-Za-z]+\d{2,}\b|\b\d{2,}[A-Za-z]+\b", s):
        tokens.setdefault(m.group(0), {"kind": "code", "ids": []})["ids"].append(item["id"])
    for m in re.finditer(r"\b[a-z]+\d+\b", s):
        tokens.setdefault(m.group(0), {"kind": "code", "ids": []})["ids"].append(item["id"])
    for m in re.finditer(r'"([^"]{2,40})"', s):
        tokens.setdefault(m.group(1), {"kind": "quoted", "ids": []})["ids"].append(item["id"])

glossary = {
    "note": "A′ 试点锁定的 token：任何译文都必须原样保留这些 ASCII 片段，否则校验器拒绝写入。",
    "proper_names": {n: {"zh": None, "ids": tokens.get(n, {}).get("ids", [])} for n in NAMES},
    "locked_tokens": {k: v for k, v in sorted(tokens.items()) if v["kind"] in ("code", "quoted")},
    "ui_baked_strings": [
        "You have entered an old password, is this one of the passwords that you used before?",
        "Internet connection required.", "Shut down", "Drafts", "Turn off",
    ],
}
json.dump(glossary, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("wrote", OUT, "tokens:", len(glossary["locked_tokens"]))
for k, v in list(glossary["locked_tokens"].items())[:20]:
    print("  %-16s %s ids=%s" % (k, v["kind"], v["ids"][:6]))
