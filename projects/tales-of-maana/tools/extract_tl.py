# -*- coding: utf-8 -*-
"""Extract Ren'Py translation blocks (.rpy) into JSON records.

Usage:
  python extract_tl.py <game_dir> <lang> <out_json>
Record fields:
  type: "dialogue" | "string"
  source: relative source path from the `# game/...` comment (or renpy/common/...)
  line:   source line number from the comment (int or None)
  id:     translate id (dialogue only)
  speaker: speaker token, e.g. lucy, lucy_, "" for narrator
  fr:     original text (from comment for dialogue, old for string)
  zh:     translated text (body for dialogue, new for string)
"""
import io, json, os, re, sys

TRANSLATE_RE = re.compile(r"^translate ([A-Za-z0-9_]+) ([^:]+):\s*$")
POS_RE = re.compile(r"^# ((?:game|renpy)/[^\s:]+):(\d+)\s*$")
QUOTED_RE = re.compile(r'"(?:[^"\\]|\\.)*"')
OLD_RE = re.compile(r'^    old (".*")\s*$')
NEW_RE = re.compile(r'^    new (".*")\s*$')


def split_say(body_text):
    """Split a say line body into (who, text); text is the last quoted token."""
    toks = list(QUOTED_RE.finditer(body_text))
    if not toks:
        return "", None
    last = toks[-1]
    who = body_text[:last.start()].strip()
    return who, unquote(last.group(0))


def unquote(lit):
    """Parse a Ren'Py/python string literal on one line."""
    lit = lit.strip()
    if len(lit) >= 2 and lit[0] == lit[-1] and lit[0] in "\"'":
        body = lit[1:-1]
    else:
        return lit
    # minimal unescape of \\ and \" and \n we care about
    out = []
    i = 0
    while i < len(body):
        c = body[i]
        if c == "\\" and i + 1 < len(body):
            n = body[i + 1]
            if n == "n":
                out.append("\n"); i += 2; continue
            if n == "t":
                out.append("\t"); i += 2; continue
            if n in "\"'\\":
                out.append(n); i += 2; continue
            out.append(c); i += 1; continue
        out.append(c); i += 1
    return "".join(out)


def parse_file(path):
    txt = io.open(path, encoding="utf-8-sig").read().replace("\ufeff", "")
    lines = txt.split("\n")
    out = []
    cur_pos = None
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        m = POS_RE.match(line)
        if m:
            cur_pos = (m.group(1), int(m.group(2)))
            i += 1
            continue
        m = TRANSLATE_RE.match(line)
        if not m:
            i += 1
            continue
        lang, tid = m.group(1), m.group(2).strip()
        # gather block body: blank or 4-space indented lines
        j = i + 1
        body = []
        while j < n:
            ln = lines[j]
            if ln.strip() == "":
                body.append(ln); j += 1; continue
            if ln.startswith("    "):
                body.append(ln); j += 1; continue
            break
        if tid == "strings":
            # old/new pairs
            k = 0
            while k < len(body):
                lm = OLD_RE.match(body[k])
                if lm:
                    fr = unquote(lm.group(1))
                    new = None
                    for k2 in range(k + 1, min(k + 6, len(body))):
                        nm = NEW_RE.match(body[k2])
                        if nm:
                            new = unquote(nm.group(1)); break
                        if OLD_RE.match(body[k2]):
                            break
                    if new is not None:
                        src, ln_ = (cur_pos or ("", None))
                        out.append(dict(type="string", source=src, line=ln_,
                                        id=None, speaker="", fr=fr, zh=new))
                        k = k2 + 1
                        continue
                k += 1
        else:
            fr = None; speaker = ""; tr = None
            for ln in body:
                if fr is None and ln.startswith("    #"):
                    who, t = split_say(ln[4:].strip().lstrip("#").strip())
                    if t is not None:
                        speaker = who
                        fr = t
                    continue
                if tr is None and not ln.strip().startswith("#"):
                    who, t = split_say(ln.strip())
                    if t is not None:
                        tr = t
                        if not speaker:
                            speaker = who
                        break
            src, ln_ = (cur_pos or ("", None))
            out.append(dict(type="dialogue", source=src, line=ln_, id=tid,
                            speaker=speaker, fr=fr if fr is not None else "",
                            zh=tr if tr is not None else ""))
        i = j
        cur_pos = None
    return out


def main():
    game_dir, lang, out_json = sys.argv[1], sys.argv[2], sys.argv[3]
    tl_dir = os.path.join(game_dir, "tl", lang)
    recs = []
    for dp, dn, fn in os.walk(tl_dir):
        for f in sorted(fn):
            if not f.endswith(".rpy"):
                continue
            p = os.path.join(dp, f)
            rs = parse_file(p)
            for r in rs:
                r["file"] = os.path.relpath(p, tl_dir).replace("\\", "/")
            recs.extend(rs)
    with io.open(out_json, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(recs, ensure_ascii=False, indent=1))
    dia = [r for r in recs if r["type"] == "dialogue"]
    st = [r for r in recs if r["type"] == "string"]
    print("records: %d (dialogue %d, string %d)" % (len(recs), len(dia), len(st)))
    bad = [r for r in recs if not r["fr"] or not r["zh"]]
    print("missing fr/zh:", len(bad))
    for r in bad[:5]:
        print("  BAD", r)


if __name__ == "__main__":
    main()
