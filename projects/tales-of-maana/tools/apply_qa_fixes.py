# -*- coding: utf-8 -*-
"""Apply QA fix files (data/qa_fix/*.json) onto data/translations/*.json,
validate each fix against the canonical french source, then apply a small set
of global name/style replacements. Writes data/qa_apply_report.txt.
"""
import io, json, os, re

BASE = r"__WORKSPACE__/talesofmaana_cn"
TAG_RE = re.compile(r"\{[^{}]*\}")
INTERP_RE = re.compile(r"\[[^\[\]]*\]")
FMT_RE = re.compile(r"%(?:\([^)]*\))?[-+#0 .\d]*[diouxXeEfFgGcrsa%]")
CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
LETTER_RE = re.compile(r"[A-Za-zÀ-ÿ]")

# (old, new) applied to every translated entry after QA fixes, in order.
GLOBAL_REPLACEMENTS = [
    ("牢骚大棒的门槛", "牢骚棍酒馆的门槛"),
    ("牢骚大棒立在小巷里", "牢骚棍酒馆立在小巷里"),
    ("牢骚大棒", "牢骚棍"),
]


def load(p):
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def tags(s):
    return [t for t in TAG_RE.findall(s) if not t.startswith("{#")]


def interps(s):
    return INTERP_RE.findall(s)


def fmts(s):
    return sorted(FMT_RE.findall(s))


# fr strings that may stay identical in Chinese (branding / title)
ALLOW_IDENTICAL = {"Tales of Maana: Lucy"}


def check_fix(fr, zh, problems):
    zh2 = zh.strip(" \t")
    if not zh2:
        problems.append("empty")
    if "\n" in zh and zh.count("\n") > fr.count("\n"):
        problems.append("newline")
    if tags(fr) != tags(zh):
        problems.append("tags %r != %r" % (tags(zh), tags(fr)))
    if interps(fr) != interps(zh):
        problems.append("interp %r != %r" % (interps(zh), interps(fr)))
    if fmts(fr) != fmts(zh):
        problems.append("fmt %r != %r" % (fmts(zh), fmts(fr)))
    zh_hints = set(re.findall(r"\{#[^{}]*\}", zh))
    fr_hints = set(re.findall(r"\{#[^{}]*\}", fr))
    if zh_hints - fr_hints:
        problems.append("hint-tag-unknown %r" % sorted(zh_hints - fr_hints))
    fr_core = INTERP_RE.sub("", TAG_RE.sub("", fr))
    zh_core = INTERP_RE.sub("", TAG_RE.sub("", zh2))
    if fr_core.strip() in ALLOW_IDENTICAL:
        pass
    elif LETTER_RE.search(fr_core):
        if not CJK_RE.search(zh_core):
            problems.append("no-cjk")
        if zh2 == fr.strip():
            problems.append("identical-to-fr")
    if zh != zh.strip():
        problems.append("outer-space")


def main():
    manifest = load(os.path.join(BASE, "data", "batches", "manifest.json"))
    batches = manifest.get("batches") or []
    if batches and isinstance(batches[0], dict):
        batches = [b.get("batch") or b.get("name") for b in batches]
    report = []
    total_fixes = 0
    total_repl = 0
    for b in batches:
        tpath = os.path.join(BASE, "data", "translations", b + ".json")
        bpath = os.path.join(BASE, "data", "batches", b + ".json")
        if not (os.path.exists(tpath) and os.path.exists(bpath)):
            report.append("[skip] %s missing file" % b)
            continue
        tran = load(tpath)
        batch = load(bpath)
        fr_by_i = {int(e["i"]): e.get("fr", "") for e in batch["entries"]}
        zh_by_i = {int(e["i"]): e["zh"] for e in tran["entries"]}
        fixes = {}
        fpath = os.path.join(BASE, "data", "qa_fix", b + ".json")
        if os.path.exists(fpath):
            qa = load(fpath)
            raw = qa.get("fixes") or {}
            good = 0
            bad = []
            for k, v in raw.items():
                i = int(k)
                if i not in fr_by_i:
                    bad.append("%s:no-i" % k)
                    continue
                probs = []
                check_fix(fr_by_i[i], str(v), probs)
                if probs:
                    bad.append("%s:%s" % (k, "|".join(probs)))
                    continue
                fixes[i] = str(v)
                good += 1
            total_fixes += good
            report.append("[fix] %s accepted=%d rejected=%d %s" % (b, good, len(bad), ("; ".join(bad[:6]))))
        # apply fixes then global replacements
        n_repl = 0
        for i, zh in list(zh_by_i.items()):
            if i in fixes:
                zh = fixes[i]
            new = zh
            for old, rep in GLOBAL_REPLACEMENTS:
                if old in new:
                    new = new.replace(old, rep)
            if new != zh:
                n_repl += 1
                total_repl += 1
            zh_by_i[i] = new
        for e in tran["entries"]:
            i = int(e["i"])
            e["zh"] = zh_by_i[i]
        with io.open(tpath, "w", encoding="utf-8", newline="\n") as f:
            json.dump(tran, f, ensure_ascii=False, indent=1)
            f.write("\n")
        if n_repl:
            report.append("[name] %s replaced=%d" % (b, n_repl))
    report.append("total fixes applied=%d, name replacements=%d" % (total_fixes, total_repl))
    out = os.path.join(BASE, "data", "qa_apply_report.txt")
    with io.open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
