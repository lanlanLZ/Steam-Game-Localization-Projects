"""Sanity-check the generated Lua dictionary before it is packaged."""
import io
import re

P = r"__WORKSPACE__\_build\vt1full.lua"
ENTRY = re.compile(r'^\[".*"\] = ".*",$')


def main():
    s = io.open(P, encoding="utf-8").read()
    lines = s.splitlines()
    bad = [l for l in lines if l.startswith("[\"") and not ENTRY.match(l)]
    print("bytes  ", len(s.encode("utf-8")))
    print("lines  ", len(lines))
    print("bad entry lines:", len(bad))
    for b in bad[:5]:
        print("   ", b[:110])
    print("contains ]] :", "]]" in s)
    print("contains NUL:", "\x00" in s)
    # count entries
    print("entries:", sum(1 for l in lines if ENTRY.match(l)))
    # a few samples
    print("samples:")
    for l in lines[10:14]:
        print("   ", l[:110])


if __name__ == "__main__":
    main()
