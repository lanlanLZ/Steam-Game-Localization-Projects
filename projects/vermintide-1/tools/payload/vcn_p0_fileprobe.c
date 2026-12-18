/* vcn_p0_fileprobe.c -- minimal d3d11 proxy whose only job is to log which
 * files the game opens (P0.1).
 *
 * Why a separate payload instead of vcn_proxy.c: that one also installs font,
 * texture and context hooks.  For "which bundle is loaded" we want zero side
 * effects, so this DLL only forwards D3D11CreateDevice and patches the main
 * module's CreateFileA/W IAT entries (via vcn_iat.c).
 *
 * Log: <dll path without .dll>.log, same convention as the other payloads.
 */
#include "win32_min.h"

__declspec(dllimport) int STD VirtualProtect(void*, unsigned long, unsigned long, unsigned long*);

#define PAGE_EXECUTE_READWRITE 0x40

static HINSTANCE g_inst;
static HMODULE   g_real;
static void*     g_create;
static HANDLE    g_log = INVALID_HANDLE_VALUE;

static HANDLE log_open(void) {
    char path[520];
    DWORD n;
    if (g_log != INVALID_HANDLE_VALUE) return g_log;
    n = GetModuleFileNameA((HMODULE)(unsigned long)g_inst, path, 500);
    if (n == 0 || n >= 500) return INVALID_HANDLE_VALUE;
    if (vcn_iends_with(path, ".dll")) vcn_str_truncate(path, vcn_strlen(path) - 4);
    vcn_strcat(path, ".log");
    g_log = CreateFileA(path, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE,
                        (void*)0, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, (void*)0);
    return g_log;
}

static void log_str(const char* s) {
    HANDLE h = log_open();
    DWORD w = 0;
    if (h == INVALID_HANDLE_VALUE) return;
    WriteFile(h, s, (DWORD)vcn_strlen(s), &w, (void*)0);
}

static char* app_dec(char* p, u32 v) {
    char tmp[12];
    int n = 0, i;
    if (v == 0) { *p++ = '0'; *p = 0; return p; }
    while (v > 0) { tmp[n++] = (char)('0' + (v % 10)); v /= 10; }
    for (i = n - 1; i >= 0; i--) *p++ = tmp[i];
    *p = 0;
    return p;
}

#include "vcn_iat.c"

typedef HRESULT (STD *PFN_CREATE_DEVICE)(void*, UINT, void*, UINT, const UINT*,
                                         UINT, UINT, void**, UINT*, void**);

static int load_real(void) {
    char dir[300];
    char path[340];
    UINT n;
    if (g_create) return 1;
    n = GetSystemDirectoryA(dir, 290);
    if (n == 0) { log_str("[p0] GetSystemDirectoryA failed\r\n"); return 0; }
    vcn_strcpy(path, dir);
    vcn_strcat(path, "\\d3d11.dll");
    g_real = LoadLibraryA(path);
    if (!g_real) { log_str("[p0] LoadLibraryA(d3d11) failed\r\n"); return 0; }
    g_create = GetProcAddress(g_real, "D3D11CreateDevice");
    if (!g_create) { log_str("[p0] no D3D11CreateDevice export\r\n"); return 0; }
    return 1;
}

/* Exported -> renamed to "D3D11CreateDevice" by build_payload.py */
__declspec(dllexport) HRESULT STD D3D11CreateDevice(
    void* adapter, UINT driver_type, void* software, UINT flags,
    const UINT* feature_levels, UINT num_levels, UINT sdk_version,
    void** device, UINT* feature_level, void** context)
{
    log_str("[p0] D3D11CreateDevice called\r\n");
    if (!load_real()) return (HRESULT)0x80004005L;
    return ((PFN_CREATE_DEVICE)g_create)(
        adapter, driver_type, software, flags, feature_levels, num_levels,
        sdk_version, device, feature_level, context);
}

int STD _dllstart(HINSTANCE inst, DWORD reason, void* reserved) {
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        g_inst = inst;
        log_str("[p0] file probe attached\r\n");
        vcn_iat_init();
    }
    return 1;
}

/* rundll32 smoke test: 32-bit host loads the DLL and calls this */
__declspec(dllexport) int STD vcn_probe(HWND hwnd, HINSTANCE inst, LPCSTR cmd, int show) {
    (void)hwnd; (void)inst; (void)cmd; (void)show;
    log_str("[p0] probe export ran\r\n");
    return 0;
}
