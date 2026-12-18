"""Merge cn_*.json translations into res/cn.txt (embedded resource for ACChinese.dll).

Also validates that rich-text tags / printf placeholders survived translation.
Usage: python gen_strings.py
"""
import io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # 02_构建
PROJ = os.path.dirname(ROOT)                                            # AlchemistsCastle
TRANS = os.path.join(PROJ, "00_分析", "翻译")
OUT = os.path.join(ROOT, "res", "cn.txt")

def load_json(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)

def main():
    en = load_json(os.path.join(TRANS, "en_source.json"))
    order = [e["key"] for e in en]
    enmap = {e["key"]: e["en"] for e in en}

    cn = {}
    for fn in sorted(os.listdir(TRANS)):
        if fn.startswith("cn_") and fn.endswith(".json"):
            part = load_json(os.path.join(TRANS, fn))
            dup = set(part) & set(cn)
            if dup:
                print("WARN duplicate keys in %s: %s" % (fn, sorted(dup)))
            cn.update(part)

    missing = [k for k in order if k not in cn]
    extra = [k for k in cn if k not in enmap]

    tokens = [
        ("sprite", re.compile(r"<sprite=\{\d+\}>")),
        ("color",  re.compile(r"<color=#[0-9a-fA-F]+>")),
        ("colorEnd", re.compile(r"</color>")),
        ("bold",   re.compile(r"<b>")),
        ("boldEnd", re.compile(r"</b>")),
        ("num",    re.compile(r"\{\d+\}")),
        ("percent", re.compile(r"%")),
    ]
    bad = []
    for k in order:
        if k not in cn:
            continue
        for name, rx in tokens:
            a = len(rx.findall(enmap[k]))
            b = len(rx.findall(cn[k]))
            if a != b:
                bad.append((k, name, a, b))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    n = 0
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        for k in order:
            if k not in cn:
                continue
            v = cn[k].replace("\r\n", "\n").replace("\r", "\n")
            v = v.replace("\n", "\\n")
            f.write(k + "\t" + v + "\n")
            n += 1

    print("keys written=%d / %d" % (n, len(order)))
    if missing: print("MISSING (%d): %s" % (len(missing), ", ".join(missing)))
    if extra:   print("EXTRA   (%d): %s" % (len(extra), ", ".join(extra)))
    if bad:
        print("PLACEHOLDER MISMATCH (%d):" % len(bad))
        for k, name, a, b in bad:
            print("  %-12s %-9s en=%d cn=%d" % (k, name, a, b))
    else:
        print("placeholders ok")
    print("cn.txt = %d bytes" % os.path.getsize(OUT))
    return 0 if not missing and not bad else 1

if __name__ == "__main__":
    sys.exit(main())
