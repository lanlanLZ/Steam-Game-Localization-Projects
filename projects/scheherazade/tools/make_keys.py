# -*- coding: utf-8 -*-
import io
s = u"Something awful happened today... though it led to something amazing and mysterious. It all started during Aunt Evelyn's latest party... I wanted some peace and quiet so I went into my dad's old study, only to find it had been ransacked! The man who did it was still there too; I didn't see his face, but he asked for the library research before taking off. "
lines = [s, s.rstrip(), s.strip(), s.replace(u"...", u"\u2026"), s.rstrip() + u" "]
open(r"__WORKSPACE__\cn_dump\keys.txt", "wb").write(u"\n".join(lines).encode("utf-8"))
print(len(lines))
