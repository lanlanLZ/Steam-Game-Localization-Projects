# encoding: utf-8
import glob, os, re, zlib

G = r"__STEAM_DIR__\steamapps\common\Scheherazade\game"
jre = re.compile('gameCalendar[.]journal[(]\\s*("(?:[^"\\\\]|\\\\.)*")')
relre = re.compile('relDescr\\[\\s*"([^"]+)"\\s*\\]\\s*=\\s*\\(')

total_j = 0
files_j = 0
total_r = 0
for fn in sorted(glob.glob(os.path.join(G, "*.rpyc"))):
    raw = open(fn, "rb").read()
    try:
        data = zlib.decompress(raw)
    except Exception:
        continue
    t = data.decode("latin-1")
    j = jre.findall(t)
    r = relre.findall(t)
    if j:
        files_j += 1
        total_j += len(j)
    if r:
        total_r += len(r)

print("journal_calls=%d in %d files; relDescr=%d" % (total_j, files_j, total_r))
