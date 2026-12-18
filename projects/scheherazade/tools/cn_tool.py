# -*- coding: utf-8 -*-
"""Inspect the Ren'Py translation dump (cn_dump/dump.json)."""
import io, json, sys, re

DUMP = u"__WORKSPACE__\\scheherazade_cn\\data\\cn_dump\\dump.json"


def load():
    f = io.open(DUMP, "r", encoding="utf-8")
    d = json.load(f)
    f.close()
    return d


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "files"
    d = load()

    if cmd == "files":
        for item in sorted(d["files"], key=lambda x: -len(x["blocks"])):
            print u"%6d  %s" % (len(item["blocks"]), item["file"])

    elif cmd == "show":
        name = sys.argv[2]
        start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        limit = int(sys.argv[4]) if len(sys.argv) > 4 else 20
        for item in d["files"]:
            if item["file"] == name:
                for b in item["blocks"][start:start + limit]:
                    print u"[%s] %s:%s  id=%s" % (b["label"], item["file"], b["line"], b["id"])
                    for c in b["codes"]:
                        print u"    " + c
                break

    elif cmd == "search":
        pat = sys.argv[2].lower()
        n = 0
        for item in d["files"]:
            for b in item["blocks"]:
                text = u"\n".join(b["codes"])
                if pat in text.lower():
                    print u"%s:%s %s" % (item["file"], b["line"], text.replace(u"\n", u" / ")[:200])
                    n += 1
                    if n > 40:
                        return
        print u"--- %d shown" % n

    elif cmd == "strings":
        start = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        limit = int(sys.argv[3]) if len(sys.argv) > 3 else 60
        for s in d["strings"][start:start + limit]:
            print u"%s:%s  %s" % (s["file"], s["line"], s["s"])

    elif cmd == "stats":
        print u"blocks=%d files=%d strings=%d" % (d["total_blocks"], len(d["files"]), len(d["strings"]))


main()
