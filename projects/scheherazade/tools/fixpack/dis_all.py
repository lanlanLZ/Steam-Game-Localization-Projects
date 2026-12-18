# -*- coding: utf-8 -*-
"""Decompile every .rpyc in the game and grep for terms."""
import zlib, pickle, io, os, sys, re

GAME = r"__STEAM_DIR__/steamapps/common/Scheherazade/game"
OUT = r"__WORKSPACE__/_tmp/dis_all"

class PyExprStr(str):
    def __new__(cls, *a, **k):
        s = a[0] if a and isinstance(a[0], str) else ""
        return str.__new__(cls, s)

class Stub(object):
    def __init__(self, *a, **k):
        pass
    def __setstate__(self, st):
        if isinstance(st, dict):
            self.__dict__.update(st)
        elif isinstance(st, (tuple, list)) and len(st) == 2 and isinstance(st[1], dict):
            if isinstance(st[0], dict):
                self.__dict__.update(st[0])
            self.__dict__.update(st[1])
        else:
            self.__dict__["_state"] = st

_cache = {}
def mk(m, n):
    if n == "PyExpr":
        return PyExprStr
    k = (m, n)
    if k not in _cache:
        _cache[k] = type(str(n), (Stub,), {"__module__": str(m)})
    return _cache[k]

class U(pickle.Unpickler):
    def find_class(self, m, n):
        return mk(m, n)

def attr(o, name, default=None):
    d = getattr(o, "__dict__", None)
    if isinstance(d, dict):
        if name in d:
            return d[name]
        st = d.get("_state")
        if isinstance(st, (tuple, list)):
            for x in st:
                if isinstance(x, dict) and name in x:
                    return x[name]
    return default

def code_src(code_obj):
    st = attr(code_obj, "_state")
    if isinstance(st, (tuple, list)) and len(st) >= 2 and isinstance(st[1], str):
        return st[1]
    return None

def expr(o):
    if isinstance(o, str):
        return str(o)
    return code_src(o) or ""

def dump_stmt(n, out, ind=0):
    pad = "    " * ind
    t = type(n).__name__
    if t == "Label":
        out.write("\nlabel %__LOCAL_PATH__" % attr(n, "name"))
        for s in attr(n, "block", []) or []:
            dump_stmt(s, out, ind + 1)
        return
    if t == "Python":
        src = code_src(attr(n, "code")) or ""
        out.write("%s# py %s\n" % (pad, attr(n, "linenumber")))
        for line in src.split("\n"):
            out.write("%s%s\n" % (pad, line))
        return
    if t == "Init":
        out.write("%sinit %__LOCAL_PATH__" % (pad, attr(n, "priority")))
        for s in attr(n, "block", []) or []:
            dump_stmt(s, out, ind + 1)
        return
    if t == "If":
        first = True
        for pair in attr(n, "entries") or []:
            cond, blk = (pair[0], pair[1]) if isinstance(pair, (list, tuple)) else (None, [])
            out.write("%s%s %__LOCAL_PATH__" % (pad, "if" if first else "elif", expr(cond)))
            first = False
            for s in blk or []:
                dump_stmt(s, out, ind + 1)
        for s in attr(n, "else_block") or []:
            out.write("%selse:\n" % pad)
            dump_stmt(s, out, ind + 1)
        return
    if t == "Say":
        out.write("%s%s %r\n" % (pad, attr(n, "who"), attr(n, "what")))
        for s in attr(n, "block", []) or []:
            dump_stmt(s, out, ind + 1)
        return
    if t == "UserStatement":
        out.write("%s%s\n" % (pad, attr(n, "line")))
        for s in attr(n, "block", []) or []:
            dump_stmt(s, out, ind + 1)
        return
    if t in ("Jump", "Call"):
        out.write("%s%s %s\n" % (pad, t.lower(), expr(attr(n, "target"))))
        return
    if t == "Return":
        out.write("%sreturn %s\n" % (pad, expr(attr(n, "expression"))))
        return
    if t in ("Show", "Scene", "Hide", "Image"):
        out.write("%s%s\n" % (pad, t.lower()))
        return
    if t == "Menu":
        out.write("%smenu:\n" % pad)
        for item in attr(n, "items", []) or []:
            try:
                label = item[0]
                blk = item[2]
            except Exception:
                label, blk = repr(item)[:80], []
            out.write("%s  %__LOCAL_PATH__" % (pad, label))
            for s in blk or []:
                dump_stmt(s, out, ind + 2)
        return
    for s in attr(n, "block", []) or []:
        dump_stmt(s, out, ind)


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    n = 0
    for name in sorted(os.listdir(GAME)):
        if not name.endswith(".rpyc"):
            continue
        p = os.path.join(GAME, name)
        try:
            root = U(io.BytesIO(zlib.decompress(open(p, "rb").read()))).load()
            with io.open(os.path.join(OUT, name[:-5] + ".rpy.txt"), "w", encoding="utf-8", errors="replace") as out:
                for s in root[1]:
                    dump_stmt(s, out)
            n += 1
        except Exception as e:
            print("FAIL", name, e)
    print("decompiled", n)

main()
