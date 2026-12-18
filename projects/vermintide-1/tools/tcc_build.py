"""Build 32-bit Windows DLLs with Cheat Engine's bundled TinyCC (no install needed).

CE 7.5 ships tcc64-32.dll: a 64-bit host TCC that emits **PE32 (x86)** binaries,
which is exactly what this game needs.  We drive it through ctypes from the
bundled 64-bit Python.

Why "-nostdlib": CE's tcclib only carries libtcc1.c source, not libtcc1-32.a,
so the default DLL link fails on TCC's __dllstart stub.  With -nostdlib TCC
emits a DLL with no CRT entry point, which Windows loads fine; all work then
happens inside the exported functions (no DllMain, no C runtime, no static
initialisers -- keep the C code to plain Win32 API calls).

Usage (as a module):
    from tcc_build import build_dll
    build_dll(r''  ...C source...  '', r'__LOCAL_PATH__')

Usage (smoke test):
    python tcc_build.py
"""
import ctypes, os, struct, subprocess, sys, tempfile, time

CE = r'__LOCAL_PATH__ Files\Cheat Engine 7.5'
TCC_DLL = os.path.join(CE, 'tcc64-32.dll')
CE_INCLUDE = os.path.join(CE, 'include')

TCC_OUTPUT_DLL = 3
TCC_OUTPUT_EXE = 2


class TccError(RuntimeError):
    pass


def _bind(lib):
    vp, cp, ci = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int
    for name, res, args in [
        ('tcc_new', vp, []),
        ('tcc_delete', None, [vp]),
        ('tcc_set_output_type', ci, [vp, ci]),
        ('tcc_compile_string', ci, [vp, cp]),
        ('tcc_output_file', ci, [vp, cp]),
        ('tcc_add_include_path', ci, [vp, cp]),
        ('tcc_add_library_path', ci, [vp, cp]),
        ('tcc_add_file', ci, [vp, cp]),
        ('tcc_define_symbol', None, [vp, cp, cp]),
        ('tcc_undefine_symbol', None, [vp, cp]),
        ('tcc_set_lib_path', None, [vp, cp]),
        ('tcc_set_options', None, [vp, cp]),
        ('tcc_get_symbol', vp, [vp, cp]),
    ]:
        f = getattr(lib, name)
        f.restype = res
        f.argtypes = args
    lib.tcc_set_error_func.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p]
    return lib


_ERROR_CB = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_char_p)


class Compiler:
    def __init__(self, dll=TCC_DLL):
        self.lib = _bind(ctypes.WinDLL(dll))
        self.msgs = []

    def _on_error(self, opaque, msg):
        self.msgs.append(msg.decode('utf-8', 'replace'))

    def build(self, source, out_path, output_type=TCC_OUTPUT_DLL,
              options='-nostdlib', include_paths=(), extra_files=(), defines=()):
        self.msgs = []
        cb = _ERROR_CB(self._on_error)
        s = self.lib.tcc_new()
        if not s:
            raise TccError('tcc_new returned NULL')
        try:
            self.lib.tcc_set_error_func(s, None, ctypes.cast(cb, ctypes.c_void_p))
            self.lib.tcc_set_output_type(s, output_type)
            self.lib.tcc_set_lib_path(s, os.path.join(CE, 'tcclib', 'lib').encode())
            for p in (CE_INCLUDE,) + tuple(include_paths):
                self.lib.tcc_add_include_path(s, p.encode())
            for d in defines:
                if '=' in d:
                    k, v = d.split('=', 1)
                else:
                    k, v = d, '1'
                self.lib.tcc_define_symbol(s, k.encode(), v.encode())
            if options:
                self.lib.tcc_set_options(s, options.encode())
            for f in extra_files:
                if self.lib.tcc_add_file(s, f.encode()) < 0:
                    raise TccError('tcc_add_file failed for %s: %s' % (f, '; '.join(self.msgs)))
            if self.lib.tcc_compile_string(s, source.encode('utf-8')) < 0:
                raise TccError('compile failed:\n  ' + '\n  '.join(self.msgs))
            if os.path.exists(out_path):
                os.remove(out_path)
            if self.lib.tcc_output_file(s, out_path.encode()) < 0:
                raise TccError('link failed:\n  ' + '\n  '.join(self.msgs))
        finally:
            self.lib.tcc_delete(s)
        if not os.path.exists(out_path):
            raise TccError('no output produced')
        return out_path


def gen_def(dll_name, out_dir, dll_path=None, keep=None):
    """Write a TCC import library (.def) for a 32-bit system DLL.

    TCC has no lib*.a import libs on this machine, but it happily links against
    a .def that lists the exports.  Names are taken from the real DLL so they
    always match, and stdcall-decorated symbols (`_Name@12`) are emitted too --
    TCC strips the decoration when it writes the import descriptor.
    """
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pe_scan
    if dll_path is None:
        dll_path = os.path.join(r'__LOCAL_PATH__', dll_name + '.dll')
    pe = pe_scan.PE(dll_path)
    names = pe.exports()
    if keep is not None:
        want = set(keep)
        names = [n for n in names if n in want or n.split('@')[0].lstrip('_') in want]
    out = os.path.join(out_dir, dll_name + '.def')
    lines = ['LIBRARY %s.dll' % dll_name, 'EXPORTS']
    for n in names:
        lines.append(n)
    with open(out, 'w', encoding='ascii') as fh:
        fh.write('\n'.join(lines) + '\n')
    return out


def pe_info(path):
    d = open(path, 'rb').read()
    e = struct.unpack_from('<I', d, 0x3C)[0]
    machine, nsec, ts, symtab, nsym, optsize, chars = struct.unpack_from('<HHIIIHH', d, e + 4)
    opt = e + 24
    magic = struct.unpack_from('<H', d, opt)[0]
    entry = struct.unpack_from('<I', d, opt + 16)[0]
    imagebase = (struct.unpack_from('<I', d, opt + 28)[0] if magic == 0x10b
                 else struct.unpack_from('<Q', d, opt + 24)[0])
    ddoff = opt + (96 if magic == 0x10b else 112)
    exp_rva, exp_sz = struct.unpack_from('<II', d, ddoff)
    imp_rva, imp_sz = struct.unpack_from('<II', d, ddoff + 8)
    return dict(machine=machine, nsec=nsec, size=len(d), entry=entry,
                imagebase=imagebase, exp_rva=exp_rva, imp_rva=imp_rva,
                dll=bool(chars & 0x2000))


if __name__ == '__main__':
    outdir = r'__WORKSPACE__\_build'
    os.makedirs(outdir, exist_ok=True)
    src = r'''
    #include <windows.h>

    static void logline(const char* s) {
        HANDLE h = CreateFileA("__WORKSPACE__\\_build\\tcc_probe.log",
                               FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE,
                               NULL, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);
        if (h != INVALID_HANDLE_VALUE) {
            DWORD w;
            WriteFile(h, s, (DWORD)lstrlenA(s), &w, NULL);
            CloseHandle(h);
        }
    }

    __declspec(dllexport) int __stdcall Probe_Run(HWND hwnd, HINSTANCE inst,
                                                  const char* cmd, int show) {
        (void)hwnd; (void)inst; (void)cmd; (void)show;
        logline("[tcc] 32-bit DLL loaded, exported function executed\r\n");
        return 0;
    }
    '''
    dll = os.path.join(outdir, 'smoke32.dll')
    log = os.path.join(outdir, 'tcc_probe.log')
    if os.path.exists(log):
        os.remove(log)
    c = Compiler()
    try:
        c.build(src, dll)
    except TccError as ex:
        print('BUILD FAILED\n' + str(ex))
        sys.exit(1)
    info = pe_info(dll)
    print('built %s  machine=0x%x  dll=%s  entry=0x%x  imports_rva=0x%x  size=%d'
          % (os.path.basename(dll), info['machine'], info['dll'], info['entry'],
             info['imp_rva'], info['size']))
    # proves Windows can load and run it: rundll32 is a guaranteed 32-bit host
    rund = r'__LOCAL_PATH__'
    print('running', rund)
    subprocess.run([rund, dll + ',Probe_Run'], timeout=30,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.5)
    if os.path.exists(log):
        print('LOG:', open(log, encoding='utf-8', errors='replace').read().strip())
        print('RESULT: 32-bit DLL loads and its code runs.')
    else:
        print('RESULT: FAILED - no log written')
        sys.exit(2)
