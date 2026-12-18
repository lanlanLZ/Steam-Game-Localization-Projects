# -*- coding: utf-8 -*-
import json, re, os, importlib.util

BASE = r"__WORKSPACE__"
src = json.load(open(os.path.join(BASE, "dlc_keys.json"), encoding="utf-8"))


def load(name):
    p = os.path.join(BASE, name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.D


D = {}
for i in range(1, 5):
    for k, v in load("zh_batch%02d" % i).items():
        if k in D:
            raise SystemExit("DUPLICATE across batches: %s" % k)
        D[k] = v

fixes = load("zh_fixes")
for k, v in fixes.items():
    if k not in src:
        raise SystemExit("fix key not in source: %s" % k)
    D[k] = v

missing = [k for k in src if k not in D]
extra = [k for k in D if k not in src]
print("src:", len(src), "translated:", len(D), "fixes applied:", len(fixes))
print("missing:", len(missing), missing[:20])
print("extra:", len(extra), extra[:20])

per_file = {}
for k, (f, en) in src.items():
    per_file[f] = per_file.get(f, 0) + 1
print("per-file:", json.dumps(per_file, ensure_ascii=False))

ph = re.compile(r"\[[A-Za-z:]+\]")
bad_ph = [(k, src[k][1], D[k]) for k in src if sorted(ph.findall(src[k][1])) != sorted(ph.findall(D[k]))]
print("placeholder mismatches:", len(bad_ph), bad_ph)

bad_empty = [k for k, (f, en) in src.items() if (en == "") != (D[k] == "")]
print("empty mismatches:", bad_empty)

bad_nl = [(k, repr(src[k][1]), repr(D[k])) for k in src if src[k][1].endswith("\n") != D[k].endswith("\n")]
print("newline mismatches:", bad_nl)

json.dump(D, open(os.path.join(BASE, "dlc_zh.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("written:", os.path.join(BASE, "dlc_zh.json"))
