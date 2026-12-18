import json,re
rows=json.load(open("after_hours_allstrings.json",encoding="utf-8"))
vals=[r["s"] for r in rows]
for v in vals:
    if '#' in v and len(v)<200 and ' ' in v: print("HASH:",repr(v)[:180])
print("---- tagged/brace strings ----")
for v in vals:
    if ('{' in v or '[' in v) and ' ' in v and len(v)<200: print("TAG:",repr(v)[:160])
print("---- code-ish identifiers used ----")
for t in ('string_copy','draw_text_ext','text_length','string_delete','scribble','typewriter'):
    hits=[v for v in vals if t in v]
    print(t, len(hits), hits[:2])
