# encoding: utf-8
"""Extract long-form journal entries (gameCalendar.journal) and relationship
descriptions (relDescr) from compiled .rpyc files, then diff against the
existing translation keys under game/tl/chinese."""
import glob, io, json, os, re, zlib

G = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
TL = r"__STEAM_DIR__\steamapps\common\Scheherazade\game\tl\chinese"
OUT = r"__WORKSPACE__\scheherazade_cn\data\cn_dump"

JRE = re.compile(r'gameCalendar[.]journal[(]\s*("(?:[^"\\]|\\.)*")')
REL = re.compile(r'relDescr\[\s*"([^"]+)"\s*\]\s*=\s*\(')
OLDS = re.compile(r'old\s+"((?:[^"\\]|\\.)*)"')


def to_u(s):
    """Return a unicode string, repairing latin-1 decoded UTF-8 bytes."""
    if not isinstance(s, unicode):
        try:
            return s.decode("utf-8")
        except Exception:
            s = s.decode("latin-1")
    try:
        return s.encode("latin-1").decode("utf-8")
    except Exception:
        return s


def unesc(q):
    inner = q[1:-1]
    if "\\" in inner:
        try:
            inner = inner.decode("string_escape")
        except Exception:
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
    return to_u(inner)


def extract_rel(t):
    out = []
    pos = 0
    while True:
        m = REL.search(t, pos)
        if not m:
            break
        key = m.group(1)
        i = m.end()
        depth = 1
        in_str = False
        esc = False
        quote = None
        while i < len(t) and depth:
            c = t[i]
            if in_str:
                if esc:
                    esc = False
                elif c == "\\":
                    esc = True
                elif c == quote:
                    in_str = False
            else:
                if c in "\"'":
                    in_str = True
                    quote = c
                elif c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
            i += 1
        expr = "(" + t[m.end():i - 1] + ")"
        try:
            val = eval(expr, {"__builtins__": {}}, {})
        except Exception:
            val = None
        if isinstance(val, basestring):
            out.append((key, to_u(val)))
        pos = i
    return out


journal = []
rel = []
for fn in sorted(glob.glob(os.path.join(G, "*.rpyc"))):
    try:
        raw = open(fn, "rb").read()
        t = zlib.decompress(raw).decode("utf-8", "replace")
    except Exception:
        continue
    for m in JRE.findall(t):
        try:
            journal.append(unesc(m))
        except Exception:
            pass
    rel.extend(extract_rel(t))

olds = set()
for fn in glob.glob(os.path.join(TL, "*.rpy")):
    raw = io.open(fn, "rb").read()
    if raw.startswith("\xef\xbb\xbf"):
        raw = raw[3:]
    for m in OLDS.findall(raw.decode("utf-8")):
        olds.add(unesc(m))

uniq_j = sorted(set(journal))
uniq_r = sorted(set(v for k, v in rel))
missing = [s for s in uniq_j + uniq_r if s not in olds]

data = {"journal": uniq_j, "relDescr": dict(rel)}
io.open(os.path.join(OUT, "journal_strings.json"), "wb").write(
    json.dumps(data, ensure_ascii=False).encode("utf-8"))
io.open(os.path.join(OUT, "journal_missing.json"), "wb").write(
    json.dumps(missing, ensure_ascii=False).encode("utf-8"))

print("journal_calls=%d uniq_journal=%d relDescr=%d uniq_rel=%d missing=%d chars=%d" % (
    len(journal), len(uniq_j), len(rel), len(uniq_r), len(missing), sum(len(s) for s in missing)))
