import io, re
lines=[l.rstrip("\n") for l in io.open(r"__WORKSPACE__\cn_dump\missing.txt",encoding="utf-8") if l.strip()]
date=re.compile(r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\.\s*\d+\s*,\s*\d{4}$")
num=re.compile(r"^[\d\s\.,:\-]*$")
short=[s for s in lines if len(s)<=12]
dates=[s for s in lines if date.match(s)]
nums=[s for s in lines if num.match(s)]
rest=[s for s in lines if not date.match(s) and not num.match(s)]
print("total",len(lines),"dates",len(dates),"nums",len(nums),"rest",len(rest))
with io.open(r"__WORKSPACE__\cn_dump\missing_rest.txt","w",encoding="utf-8") as f:
    for s in rest: f.write(s+u"\n")
print("short<=12:",len(short))
for s in short[:20]: print("  ",repr(s))
