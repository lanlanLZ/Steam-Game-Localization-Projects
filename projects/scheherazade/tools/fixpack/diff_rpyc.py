import zlib, re, sys, os, difflib, io

GAME = r"__STEAM_DIR__/steamapps/common/Scheherazade/game"

def raw(path):
    return zlib.decompress(open(path, "rb").read())

def strs(raw):
    return [s.decode("latin-1") for s in re.findall(rb"[\x20-\x7e]{6,}", raw)]

def cmp(newp, oldp, label, out):
    a = strs(raw(oldp))
    b = strs(raw(newp))
    out.write("=" * 90 + "\n" + label + "\n")
    out.write("orig size %d (%d strings), new size %d (%d strings)\n" % (
        os.path.getsize(oldp), len(a), os.path.getsize(newp), len(b)))
    # version markers
    vers = set(re.findall(r"renpy-[0-9.]+-sdk", " ".join(b)))
    out.write("new co_filename versions: %s\n" % vers)
    diff = list(difflib.unified_diff(a, b, lineterm="", n=1))
    out.write("diff lines: %d\n" % len(diff))
    for line in diff[:200]:
        out.write(line[:300] + "\n")

with io.open("diff_report.txt", "w", encoding="utf-8") as out:
    cmp(r"__WORKSPACE__/_tmp/stats.rpyc", os.path.join(GAME, "stats.rpyc"), "stats.rpyc (Less Grinding)", out)
    cmp(r"__WORKSPACE__/_tmp/inspirations.rpyc", os.path.join(GAME, "inspirations.rpyc"), "inspirations.rpyc (Less Grinding)", out)
    cmp(r"__WORKSPACE__/_tmp/end_interview.rpyc", os.path.join(GAME, "end_interview.rpyc"), "end_interview.rpyc (BONDED fix)", out)
print("ok")
