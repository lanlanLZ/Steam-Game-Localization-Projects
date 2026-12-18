import os
import re

OUT = r"__PROJECT_ROOT__/03_素材与数据/ns_analysis"
LANGS = ["Local_Eng", "Local_Chi", "Local_Chi", "Local_Rus", "Local_Ger",
         "Local_Spa", "Local_Fre", "Local_Ita", "Local_Jap", "Local_Kor"]

blobs = {}
for name in sorted(set(LANGS)):
    with open(os.path.join(OUT, name + ".txt"), encoding="utf-8") as f:
        blobs[name] = f.read()

TAG = re.compile(r"<_([A-Za-z0-9_]+)\s*>")


def sections(text):
    # drop xml declaration / User_Data wrapper
    parts = []
    ms = list(TAG.finditer(text))
    for i, m in enumerate(ms):
        start = m.end()
        end = ms[i + 1].start() if i + 1 < len(ms) else len(text)
        parts.append((m.group(1), text[start:end]))
    return parts


stats = {}
for name, text in blobs.items():
    secs = sections(text)
    stats[name] = {t: (len(v.split("#")), len(v.split("\r\n"))) for t, v in secs}

print("section #-counts (blocks) per language:")
sec_names = [t for t, _ in sections(blobs["Local_Eng"])]
print("sections:", sec_names)
for t in sec_names:
    print(f"\n<_{t}>: " + ", ".join(
        f"{name.replace('Local_','')}={stats[name][t][0]}/{stats[name][t][1]}"
        for name in ["Local_Eng", "Local_Chi", "Local_Rus", "Local_Ger"]))

print("\n\n===== sample: <_Partner> EN vs CHI =====")
for name in ("Local_Eng", "Local_Chi"):
    secs = dict(sections(blobs[name]))
    body = secs["_Partner"]
    print(f"\n--- {name} (first 900 chars) ---")
    print(body[:900].replace("\r\n", "\\r\\n\n"))
