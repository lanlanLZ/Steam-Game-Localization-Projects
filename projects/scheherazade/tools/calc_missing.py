import io, re, glob, json
seen = [l.rstrip("\n") for l in io.open(r"__WORKSPACE__\cn_dump\text_seen.txt", encoding="utf-8") if l.strip()]
olds = set()
for fn in glob.glob(r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese\*.rpy"):
    src = io.open(fn, encoding="utf-8").read()
    for m in re.finditer(r'^\s*old\s+"((?:[^"\\]|\\.)*)"', src, re.M):
        olds.add(m.group(1))
missing = [s for s in seen if s not in olds]
print("seen", len(seen), "olds", len(olds), "missing", len(missing))
with io.open(r"__WORKSPACE__\cn_dump\missing.txt", "w", encoding="utf-8") as f:
    for s in missing:
        f.write(s + u"\n")
