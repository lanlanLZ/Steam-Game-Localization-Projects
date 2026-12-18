# -*- coding: utf-8 -*-
"""Independent acceptance check for a_zh_done.json (plan A')."""
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

SRC = r"__WORKSPACE__\a_zh_todo.json"
OUT = r"__WORKSPACE__\a_zh_done.json"
CR = "\r\n"

src = json.load(open(SRC, encoding="utf-8"))
raw = open(OUT, "rb").read()
done = json.loads(raw.decode("utf-8"))

print("== 1. structure ==")
print("bom            :", raw.startswith(b"\xef\xbb\xbf"))
print("entries        :", len(done), "(expected 87)")
print("ids match input:", [d["id"] for d in done] == [s["id"] for s in src])
print("ids unique     :", len({d["id"] for d in done}) == len(done))
print("keys per item  :", {tuple(d) for d in done})
print("en unchanged   :", all(d["en"] == s["en"] for d, s in
                              zip(done, src)))
print("indent=1 check :", raw.startswith(b'[\n {\n  "id"')
      and max(len(ln) - len(ln.lstrip(b" ")) for ln in raw.split(b"\n")) == 2)
print("crlf in file   :", raw.count(b"\r\n"), "(must be 0; \\r\\n only inside JSON strings)")

print("\n== 2. byte budget ==")
over = [(d["id"], len(d["zh"].encode()), s["bytes"])
        for d, s in zip(done, src) if len(d["zh"].encode()) > s["bytes"]]
print("violations     :", over)
print("max byte usage : %d / %d" % max(
    (len(d["zh"].encode()), s["bytes"]) for d, s in zip(done, src)))

print("\n== 3. newline structure ==")
bad_nl = [(d["id"], d["zh"].count(CR), d["en"].count(CR))
          for d in done if d["zh"].count(CR) != d["en"].count(CR)]
print("violations     :", bad_nl)

print("\n== 4. latin letters / digits ==")
latin = [(d["id"], re.findall(r"[A-Za-z0-9]", d["zh"])) for d in done
         if re.search(r"[A-Za-z0-9]", d["zh"])]
translated = [d for d in done if d["zh"] != d["en"]]
latin_in_translated = [(i, f) for i, f in latin if i in {d["id"] for d in translated}]
print("translated     :", len(translated))
print("kept english   :", len(done) - len(translated))
print("violations in translated entries:", latin_in_translated)
print("entries kept as-is (contain latin by design):", sorted(i for i, _ in latin))

print("\n== 5. extra sanity ==")
badmark = [(d["id"], m) for d in done
           for m in ["<", ">", "*", "_", "[", "]", "{", "}", "\"", "\\n", "\\r"]
           if m in d["zh"] and m not in d["en"]]
print("foreign markup :", badmark)
print("lone \\r or \\n  :", [d["id"] for d in done
                             if d["zh"].count("\n") != d["zh"].count(CR)
                             or d["zh"].count("\r") != d["zh"].count(CR)])

lens = sorted((len(d["zh"]), d["id"]) for d in done)
print("\nlongest zh  : id=%d %d chars / %d bytes"
      % (lens[-1][1], lens[-1][0], len(next(d for d in done if d["id"] == lens[-1][1])["zh"].encode())))
print("shortest zh : id=%d %d chars" % (lens[0][1], lens[0][0]))
print("avg chars (translated): %.1f"
      % (sum(len(d["zh"]) for d in translated) / len(translated)))
print("total slack bytes     : %d"
      % sum(s["bytes"] - len(d["zh"].encode()) for d, s in zip(done, src)))

ok = (len(done) == 87 and not over and not bad_nl and not latin_in_translated
      and not badmark and not raw.startswith(b"\xef\xbb\xbf"))
print("\nRESULT:", "ALL CHECKS PASS" if ok else "FAILED")
sys.exit(0 if ok else 1)
