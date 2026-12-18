# -*- coding: utf-8 -*-
"""Export every say block from dump.json into translation units.

Outputs (in __WORKSPACE__\\scheherazade_cn\\data\\cn_all):
  blocks.json   : [ {id, file, line, label, who, text} ]  (all 44,898)
  uniq.json     : [ {key, text, count} ] unique English texts
  stats.txt     : counts
"""
import io, json, os, re, hashlib
from collections import OrderedDict

BASE = r"__WORKSPACE__"
OUT = os.path.join(BASE, "cn_all")
if not os.path.isdir(OUT):
    os.makedirs(OUT)

dump = json.load(io.open(os.path.join(BASE, "cn_dump", "dump.json"), encoding="utf-8"))

# code looks like:  who "what"     where who may be empty, a name var, or 'Quoted Name'
SAY_RE = re.compile(r'^(?P<who>.*?)\s*(?P<what>"(?:\\.|[^"\\])*")\s*(?P<tail>.*)$', re.S)

def unquote(s):
    assert s.startswith('"') and s.endswith('"')
    body = s[1:-1]
    out = []
    i = 0
    while i < len(body):
        c = body[i]
        if c == "\\" and i + 1 < len(body):
            n = body[i + 1]
            if n == "n":
                out.append("\n")
            elif n == "t":
                out.append("\t")
            elif n == '"':
                out.append('"')
            elif n == "\\":
                out.append("\\")
            else:
                out.append(n)
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)

blocks = []
bad = []
for f in dump["files"]:
    fname = f["file"]
    for b in f["blocks"]:
        codes = b.get("codes") or []
        line = codes[0] if codes else ""
        m = SAY_RE.match(line)
        if not m:
            bad.append((fname, b.get("line"), b.get("id"), line))
            continue
        who = m.group("who").strip()
        text = unquote(m.group("what"))
        blocks.append({
            "id": b["id"],
            "file": fname,
            "line": b.get("line"),
            "label": b.get("label"),
            "who": who,
            "tail": m.group("tail").strip(),
            "text": text,
        })

uniq = OrderedDict()
for b in blocks:
    k = b["text"]
    if k in uniq:
        uniq[k]["count"] += 1
    else:
        uniq[k] = {"key": hashlib.md5(k.encode("utf-8")).hexdigest()[:12], "text": k, "count": 1}

open(os.path.join(OUT, "blocks.json"), "wb").write(json.dumps(blocks, ensure_ascii=False).encode("utf-8"))
open(os.path.join(OUT, "uniq.json"), "wb").write(json.dumps(list(uniq.values()), ensure_ascii=False).encode("utf-8"))

chars = sum(len(u["text"]) for u in uniq.values())
with io.open(os.path.join(OUT, "stats.txt"), "w", encoding="utf-8") as fh:
    fh.write(u"blocks=%d unique=%d chars_unique=%d bad=%d\n" % (len(blocks), len(uniq), chars, len(bad)))
    for item in bad[:20]:
        fh.write(u"BAD %r\n" % (item,))
print("blocks=%d unique=%d chars_unique=%d bad=%d" % (len(blocks), len(uniq), chars, len(bad)))
