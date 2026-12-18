import re

p = r"__USER_HOME__\AppData\Local\SnowBot\Saved\SaveGames\Settings.sav"
d = open(p, "rb").read()
print("size", len(d))
print("head", d[:24].hex())
for m in re.finditer(rb"[\x20-\x7e]{4,}", d):
    print(m.start(), m.group()[:70].decode("ascii", "replace"))
