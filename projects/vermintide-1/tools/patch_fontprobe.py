"""Patch vcn_fontprobe.c: print float bits as hex instead of formatting them.

TCC on a 64-bit host emits __fixsfdi for a float-to-int conversion, and -nostdlib
has no runtime to provide it.  Dumping the raw IEEE-754 bits sidesteps the whole
problem: the log stays plain ASCII and the decoding happens here in Python.
"""
import io
import re

P = r"__WORKSPACE__\vermintide_cn\payload\vcn_fontprobe.c"

REC = '''        p = ap(line, " cp=");
        p = app_dec(p, cp);
        p = ap(p, " u=");   p = put_hex(p, *(u32*)(unsigned long)(f + 0));
        p = ap(p, " v=");   p = put_hex(p, *(u32*)(unsigned long)(f + 1));
        p = ap(p, " w=");   p = put_hex(p, *(u32*)(unsigned long)(f + 2));
        p = ap(p, " h=");   p = put_hex(p, *(u32*)(unsigned long)(f + 3));
        p = ap(p, " ox=");  p = put_hex(p, *(u32*)(unsigned long)(f + 4));
        p = ap(p, " oy=");  p = put_hex(p, *(u32*)(unsigned long)(f + 5));
        p = ap(p, " adv="); p = put_hex(p, *(u32*)(unsigned long)(f + 6));
        ap(p, "\\r\\n");
'''


def main():
    s = io.open(P, encoding="utf-8").read()

    # replace the seven formatted fields with hex dumps
    old = re.search(r'        p = ap\(line, " cp="\);.*?ap\(p, "\\r\\n"\);\n',
                    s, re.S)
    if not old:
        raise SystemExit("record block not found")
    s = s[:old.start()] + REC + s[old.end():]

    # the two [size] lines
    s = s.replace('        p = ap(p, " f=");\n        p = app_f2(p, *(float*)(unsigned long)addr);\n',
                  '        p = ap(p, " f=");\n        p = put_hex(p, *(u32*)(unsigned long)addr);\n')

    # drop the now unused formatter
    s = re.sub(r'/\* fixed 2-decimal float printer.*?\n}\n\n', '', s, flags=re.S)

    io.open(P, "w", encoding="utf-8", newline="\n").write(s)
    print("app_f2 left:", s.count("app_f2"))


if __name__ == "__main__":
    main()
