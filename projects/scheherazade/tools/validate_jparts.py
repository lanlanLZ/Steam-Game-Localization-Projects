# encoding: utf-8
"""Validate journal translation parts against their chunks."""
import glob, io, json, os, re

ROOT = r"__WORKSPACE__\scheherazade_cn"
CH = os.path.join(ROOT, "data", "jchunks")
PA = os.path.join(ROOT, "data", "jparts")
CJK = re.compile(u'[\u4e00-\u9fff]')

report = []
fails = 0
for cf in sorted(glob.glob(os.path.join(CH, "jchunk_*.json"))):
    name = os.path.basename(cf)
    idx = name[7:10]
    pf = os.path.join(PA, "jpart_%s.json" % idx)
    if not os.path.exists(pf):
        report.append("%s MISSING PART" % name)
        fails += 1
        continue
    src = json.load(io.open(cf, "rb"))
    try:
        part = json.load(io.open(pf, "rb"))
    except Exception as e:
        report.append("%s BAD JSON %s" % (name, e))
        fails += 1
        continue
    if not isinstance(part, dict):
        report.append("%s NOT DICT" % name)
        fails += 1
        continue
    missing = [s for s in src if s not in part]
    extra = [k for k in part if k not in src]
    bad = []
    for s in src:
        zh = part.get(s)
        if not isinstance(zh, basestring) or not zh.strip():
            bad.append("empty")
            continue
        if not CJK.search(zh):
            bad.append("no-cjk")
        if '"' in zh:
            bad.append("ascii-quote")
        if "\\" in zh:
            # literal backslash is only acceptable as part of the same number of
            # literal "\n" escapes the source uses (Ren'Py keeps them as breaks)
            if zh.replace("\\n", "").find("\\") >= 0:
                bad.append("stray-backslash")
            elif zh.count("\\n") != s.count("\\n"):
                bad.append("lit-nl %d!=%d" % (s.count("\\n"), zh.count("\\n")))
        if s.count(u"\n\n") != zh.count(u"\n\n"):
            bad.append("nl-mismatch")
    flags = []
    if missing:
        flags.append("missing=%d" % len(missing))
    if extra:
        flags.append("extra=%d" % len(extra))
    if bad:
        flags.append("bad=%d" % len(bad))
    if flags:
        fails += 1
        report.append("%s FAIL %s" % (name, " ".join(flags)))
        if missing:
            report.append("   first missing: %r" % missing[0][:100])
    else:
        report.append("%s ok (%d)" % (name, len(src)))

report.append("TOTAL chunks=%d fails=%d" % (len(glob.glob(os.path.join(CH, "jchunk_*.json"))), fails))
io.open(os.path.join(ROOT, "data", "cn_dump", "jvalidate.txt"), "wb").write(
    "\n".join(report).encode("utf-8"))
print("\n".join(report[-6:]))
