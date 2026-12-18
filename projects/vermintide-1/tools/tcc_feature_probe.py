"""Check which ways of reading the caller address TCC accepts."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tcc_build as T

STUB = ('int __attribute__((stdcall)) _dllstart(void* a, unsigned long b, void* c)'
        '{ (void)a;(void)b;(void)c; return 1; }\n')

CASES = {
    'builtin_return_address': '''
__declspec(dllexport) int __attribute__((stdcall)) F(void) {
    void* ra = __builtin_return_address(0);
    return (int)(unsigned long)ra;
}
''',
    'builtin_frame_address': '''
__declspec(dllexport) int __attribute__((stdcall)) F(void) {
    void* fp = __builtin_frame_address(0);
    return (int)(unsigned long)fp;
}
''',
    'inline_asm_esp': '''
__declspec(dllexport) int __attribute__((stdcall)) F(void) {
    unsigned long sp = 0;
    __asm__ __volatile__("movl %%esp, %0" : "=r"(sp));
    return (int)sp;
}
''',
    'inline_asm_ebp': '''
__declspec(dllexport) int __attribute__((stdcall)) F(void) {
    unsigned long bp = 0;
    __asm__ __volatile__("movl %%ebp, %0" : "=r"(bp));
    return (int)bp;
}
''',
}

out = r'__WORKSPACE__\_build'
for name, src in CASES.items():
    comp = T.Compiler()
    path = os.path.join(out, 'feat_%s.dll' % name)
    try:
        comp.build(STUB + src, path)
        print('%-24s OK' % name)
    except T.TccError as ex:
        msg = str(ex).replace('\n', ' | ')
        print('%-24s FAIL %s' % (name, msg[:220]))
