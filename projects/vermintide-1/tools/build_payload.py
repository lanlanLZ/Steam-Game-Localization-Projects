"""Build a proxy DLL with CE's TinyCC and give the exports their real names.

TCC decorates stdcall exports ("_D3D11CreateDevice@40"), but a proxy DLL must
export the exact undecorated name the game's import table asks for.  The
decoration is always longer than the plain name, so the fix is a byte-for-byte
overwrite of the name string where it already lives: the loader stops at the
first NUL, and the leftover "@40" tail is simply unreferenced.

Usage:
    python build_payload.py <source.c> <out.dll> Name:nargs [Name:nargs ...]
Example:
    python build_payload.py ..\\payload\\vcn_proxy.c __LOCAL_PATH__ D3D11CreateDevice:10 vcn_probe:4
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import tcc_build as T
import pe_scan


def rename_export(dll_bytes, target, nargs):
    decorated = ('_%s@%d' % (target, 4 * nargs)).encode('ascii')
    plain = target.encode('ascii')
    idx = dll_bytes.find(decorated + b'\0')
    if idx < 0:
        raise RuntimeError('export %r (decorated %r) not found in image'
                           % (target, decorated.decode()))
    if len(decorated) < len(plain):
        raise RuntimeError('decoration shorter than target for %r' % target)
    out = bytearray(dll_bytes)
    out[idx:idx + len(plain)] = plain
    out[idx + len(plain)] = 0
    return bytes(out)


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    src, out = argv[1], argv[2]
    exports = []
    for spec in argv[3:]:
        name, _, nargs = spec.partition(':')
        exports.append((name, int(nargs)))
    if not exports:
        print('need at least one Export:nargs spec')
        return 2

    outdir = os.path.dirname(out) or '.'
    os.makedirs(outdir, exist_ok=True)
    defdir = os.path.join(outdir, 'defs')
    os.makedirs(defdir, exist_ok=True)

    # import libs: every system DLL the payload pulls a function from
    needed = ['kernel32']
    defs = [T.gen_def(n, defdir) for n in needed]

    comp = T.Compiler()
    comp.build('', out, extra_files=[src] + defs)  # source compiled as a file, not a string

    data = open(out, 'rb').read()
    for name, nargs in exports:
        data = rename_export(data, name, nargs)
    open(out, 'wb').write(data)

    info = T.pe_info(out)
    got = pe_scan.PE(out).exports()
    want = [n for n, _ in exports]
    print('built %s  machine=0x%x  dll=%s  entry=0x%x  size=%d'
          % (os.path.basename(out), info['machine'], info['dll'], info['entry'], info['size']))
    print('exports: %s' % ', '.join(got))
    missing = [n for n in want if n not in got]
    if missing:
        print('MISSING EXPORTS: %s' % missing)
        return 1
    imps = pe_scan.PE(out).imports()
    print('imports: %s' % ', '.join('%s(%d)' % (d, len(f)) for d, f in imps))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
