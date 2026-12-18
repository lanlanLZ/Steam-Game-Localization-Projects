# encoding: utf-8
import io, json, os, re

ROOT = r"__WORKSPACE__\scheherazade_cn"
CJK = re.compile(u'[\u4e00-\u9fff]')
for idx in ["000", "015", "017"]:
    src = json.load(io.open(os.path.join(ROOT, "data", "jchunks", "jchunk_%s.json" % idx), "rb"))
    part = json.load(io.open(os.path.join(ROOT, "data", "jparts", "jpart_%s.json" % idx), "rb"))
    print("== chunk", idx)
    for s in src:
        zh = part.get(s)
        reasons = []
        if not isinstance(zh, basestring) or not zh.strip():
            reasons.append("empty")
        else:
            if not CJK.search(zh):
                reasons.append("no-cjk")
            if '"' in zh:
                reasons.append("ascii-quote")
            if "\\" in zh:
                reasons.append("backslash")
            if s.count(u"\n\n") != zh.count(u"\n\n"):
                reasons.append("nl %d!=%d" % (s.count(u"\n\n"), zh.count(u"\n\n")))
        if reasons:
            print(" ", ",".join(reasons), repr(s[:60]), "=>", repr((zh or "")[:60]))
