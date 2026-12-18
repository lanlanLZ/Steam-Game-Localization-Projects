import json
rows=[r["s"] for r in json.load(open("after_hours_allstrings.json",encoding="utf-8"))]
tests=["You have entered an old password","Internet connection required","Spreadsheet","Shut down","Settings","Inbox","Sent","Drafts","Email","Turn off","Restart","Password","Swinesweep","Chatlog"]
for t in tests:
    hits=[s for s in rows if t.lower() in s.lower()]
    print(f"{t!r}: {len(hits)} e.g. {hits[:2]}")
shorts=[s for s in rows if 0<len(s)<=20]
print("short strings total:", len(shorts))
print([s for s in shorts][:60])
