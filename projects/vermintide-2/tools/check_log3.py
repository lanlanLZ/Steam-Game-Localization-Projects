p=r"__USER_HOME__\AppData\Roaming\fatshark\Vermintide 2\console_logs\console-2026-10-24-05.46.24-8c40069d-341f-492c-aaa4-e0579845fcfb.log"
import io
d=open(p,encoding="utf-8",errors="replace").read()
print("bytes",len(d))
print("VCNKEY",d.count("[VCNKEY]"))
for kw in ("skip_intro","Script Error","Lua] Error","hook installed"):
    print(kw, d.count(kw))
# print last 15 lines
print("\n".join(d.splitlines()[-12:]))
