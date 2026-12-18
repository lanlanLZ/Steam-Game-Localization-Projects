"""Probe CE's bundled TinyCC libraries via ctypes.

Goal: find out whether any of CE 7.5's tcc DLLs can be driven from this
64-bit Python to emit a *32-bit* PE DLL on disk.  If yes, we own a full
DLL toolchain without installing anything.
"""
import ctypes, os, struct, sys, tempfile

CE = r'__LOCAL_PATH__ Files\Cheat Engine 7.5'
OUT = r'__WORKSPACE__\_build'
os.makedirs(OUT, exist_ok=True)

TCC_OUTPUT_DLL = 3

SRC = r'''
__declspec(dllexport) int Probe_AddOne(int x) { return x + 1; }
__declspec(dllexport) int Probe_Mul(int a, int b) { return a * b; }
'''


def machine_of(path):
    d = open(path, 'rb').read()
    e = struct.unpack_from('<I', d, 0x3C)[0]
    m = struct.unpack_from('<H', d, e + 4)[0]
    chars = struct.unpack_from('<H', d, e + 22)[0]
    return m, chars, len(d)


def try_lib(name):
    path = os.path.join(CE, name)
    print('=' * 70)
    print('TRY', name, os.path.getsize(path))
    try:
        lib = ctypes.WinDLL(path)
    except OSError as ex:
        print('  load FAILED:', ex)
        return None
    lib.tcc_new.restype = ctypes.c_void_p
    lib.tcc_new.argtypes = []
    lib.tcc_delete.argtypes = [ctypes.c_void_p]
    lib.tcc_set_output_type.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.tcc_compile_string.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.tcc_output_file.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.tcc_add_include_path.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.tcc_add_library_path.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.tcc_add_file.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.tcc_define_symbol.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
    lib.tcc_set_lib_path.argtypes = [ctypes.c_void_p, ctypes.c_char_p]

    s = lib.tcc_new()
    if not s:
        print('  tcc_new returned NULL')
        return None
    lib.tcc_set_output_type(s, TCC_OUTPUT_DLL)
    inc = os.path.join(CE, 'include')
    lib.tcc_add_include_path(s, inc.encode())
    lib.tcc_set_lib_path(s, os.path.join(CE, 'tcclib', 'lib').encode())
    rc = lib.tcc_compile_string(s, SRC.encode())
    if rc < 0:
        print('  compile FAILED:', lib.tcc_error(s))
        lib.tcc_delete(s)
        return None
    out = os.path.join(OUT, 'probe_%s.dll' % name.replace('.dll', ''))
    if os.path.exists(out):
        os.remove(out)
    rc = lib.tcc_output_file(s, out.encode())
    lib.tcc_delete(s)
    if rc < 0:
        print('  output FAILED, rc=%d' % rc)
        return None
    if not os.path.exists(out):
        print('  no output file produced')
        return None
    m, ch, ln = machine_of(out)
    print('  OK -> %s  machine=0x%x (%s)  characteristics=0x%x  size=%d'
          % (os.path.basename(out), m,
             {0x14c: 'x86', 0x8664: 'x64'}.get(m, '?'), ch, ln))
    return out


for n in ('tcc64-32.dll', 'tcc64-64.dll', 'tcc32-32.dll'):
    try_lib(n)
