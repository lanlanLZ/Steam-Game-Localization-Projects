/* vcn_fontprobe.c -- measure the font layout, change nothing.
 *
 * The atlas-resize experiments showed the renderer's UV mapping is tied to the
 * texture dimensions, but not how.  Two questions must be answered before a real
 * implementation can be written:
 *
 *   1. Do glyph records store texel coordinates (0..512) or UVs (0..1)?
 *   2. Does the Font object carry the atlas size, so a taller atlas only needs
 *      those fields updated?
 *
 * This DLL touches no textures at all, so the game looks completely normal.  It
 * hooks stingray::Font::place (exe+0x244500) and, for the first few font
 * instances, dumps the glyph table and every dword in the object that matches a
 * size-like constant (512.0f, 511.0f, 1024.0f, 1/512, 1/1024, 512, 256.0f).
 *
 * Log: binaries\d3d11.log
 */
#include "win32_min.h"

__declspec(dllimport) int   STD VirtualProtect(void*, unsigned long, unsigned long, unsigned long*);
__declspec(dllimport) void* STD VirtualAlloc(void*, unsigned long, unsigned long, unsigned long);
__declspec(dllimport) int   STD IsBadReadPtr(const void*, unsigned int);
__declspec(dllimport) int   STD FlushInstructionCache(HANDLE, const void*, unsigned long);

#define FONT_PLACE_RVA 0x244500u
#define FONT_PLACE_LEN 6            /* push ebp; mov ebp,esp; sub esp,14h */
#define FONT_REC_BYTES 36

static u32    g_inst;
static HANDLE g_log = INVALID_HANDLE_VALUE;
static u32    g_font_this;
static u32    g_font_esp;
static u32    g_calls;
static u32    g_dumped;

/* ---------- tiny text helpers ---------- */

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

static char* ap(char* p, const char* s) { while (*s) *p++ = *s++; *p = 0; return p; }

static char* app_dec(char* p, u32 v) {
    char tmp[12];
    int n = 0, i;
    if (v == 0) { *p++ = '0'; *p = 0; return p; }
    while (v > 0) { tmp[n++] = (char)('0' + (v % 10)); v /= 10; }
    for (i = n - 1; i >= 0; i--) *p++ = tmp[i];
    *p = 0;
    return p;
}

static char* put_hex(char* p, u32 v) {
    const char* dg = "0123456789ABCDEF";
    int i;
    for (i = 0; i < 8; i++) p[i] = dg[(v >> ((7 - i) * 4)) & 0xF];
    p[8] = 0;
    return p + 8;
}

/* Floating-point values are logged as raw IEEE-754 hex and decoded offline:
 * TCC on a 64-bit host emits __fixsfdi for any float-to-integer conversion,
 * and a -nostdlib build has no runtime to supply it. */

/* ---------- font structure ---------- */

static u32 find_array(u32 obj) {
    u32 off;
    if (!obj || IsBadReadPtr((void*)(unsigned long)obj, 8)) return 0;
    obj = *(u32*)(unsigned long)obj;
    if (!obj || IsBadReadPtr((void*)(unsigned long)obj, 0x90)) return 0;
    for (off = 0; off < 0x90; off++) {
        u32 p = obj + off;
        if (IsBadReadPtr((void*)(unsigned long)p, 80)) return 0;
        if (*(u32*)(unsigned long)p == 32 &&
            *(u32*)(unsigned long)(p + FONT_REC_BYTES) == 33 &&
            *(u32*)(unsigned long)(p + 2 * FONT_REC_BYTES) == 34)
            return p;
    }
    return 0;
}

static int size_constant(u32 v) {
    return v == 0x44000000u     /* 512.0f  */
        || v == 0x43FF0000u     /* 511.0f  */
        || v == 0x44800000u     /* 1024.0f */
        || v == 0x3B000000u     /* 1/512   */
        || v == 0x3A800000u     /* 1/1024  */
        || v == 0x43800000u     /* 256.0f  */
        || v == 0x00000200u     /* 512 int */
        || v == 0x00000400u;    /* 1024 int*/
}

static void dump_instance(u32 obj, u32 arr, u32 index) {
    char line[400];
    char* p;
    u32 i;
    u32 base = *(u32*)(unsigned long)obj;

    p = ap(line, "\r\n=== instance ");
    p = app_dec(p, index);
    p = ap(p, " obj=");
    p = put_hex(p, obj);
    p = ap(p, " [obj]=");
    p = put_hex(p, base);
    p = ap(p, " arr=");
    p = put_hex(p, arr);
    ap(p, "\r\n");
    log_str(line);

    for (i = 0; i < 40; i++) {
        u32 rec = arr + i * FONT_REC_BYTES;
        u32 cp;
        float* f;
        if (IsBadReadPtr((void*)(unsigned long)rec, FONT_REC_BYTES)) break;
        cp = *(u32*)(unsigned long)rec;
        f = (float*)(unsigned long)(rec + 4);
        p = ap(line, "[rec] ");
        p = app_dec(p, i);
        p = ap(p, " cp=");
        p = app_dec(p, cp);
        p = ap(p, " u=");   p = put_hex(p, *(u32*)(unsigned long)(rec + 4));
        p = ap(p, " v=");   p = put_hex(p, *(u32*)(unsigned long)(rec + 8));
        p = ap(p, " w=");   p = put_hex(p, *(u32*)(unsigned long)(rec + 12));
        p = ap(p, " h=");   p = put_hex(p, *(u32*)(unsigned long)(rec + 16));
        p = ap(p, " ox=");  p = put_hex(p, *(u32*)(unsigned long)(rec + 20));
        p = ap(p, " oy=");  p = put_hex(p, *(u32*)(unsigned long)(rec + 24));
        p = ap(p, " adv="); p = put_hex(p, *(u32*)(unsigned long)(rec + 28));
        ap(p, "\r\n");
        log_str(line);
    }

    for (i = 0; i < 0x300; i += 4) {
        u32 addr = base + i;
        u32 v;
        if (IsBadReadPtr((void*)(unsigned long)addr, 4)) break;
        v = *(u32*)(unsigned long)addr;
        if (!size_constant(v)) continue;
        p = ap(line, "[size] [obj]+");
        p = app_dec(p, i);
        p = ap(p, " = ");
        p = put_hex(p, v);
        p = ap(p, " f=");
        p = put_hex(p, *(u32*)(unsigned long)addr);
        ap(p, "\r\n");
        log_str(line);
    }
    for (i = 0; i < 0x100; i += 4) {
        u32 addr = obj + i;
        u32 v;
        if (IsBadReadPtr((void*)(unsigned long)addr, 4)) break;
        v = *(u32*)(unsigned long)addr;
        if (!size_constant(v)) continue;
        p = ap(line, "[size] obj+");
        p = app_dec(p, i);
        p = ap(p, " = ");
        p = put_hex(p, v);
        p = ap(p, " f=");
        p = put_hex(p, *(u32*)(unsigned long)addr);
        ap(p, "\r\n");
        log_str(line);
    }
}

static void font_hook(void) {
    u32 obj = g_font_this;
    u32 arr;
    char line[220];
    char* p;

    g_calls++;
    if (g_calls <= 6 && g_font_esp && !IsBadReadPtr((void*)(unsigned long)g_font_esp, 16)) {
        p = ap(line, "[call] prev=");
        p = app_dec(p, *(u32*)(unsigned long)(g_font_esp + 4));
        p = ap(p, " cur=");
        p = app_dec(p, *(u32*)(unsigned long)(g_font_esp + 8));
        ap(p, "\r\n");
        log_str(line);
    }
    if (!obj || g_dumped >= 4) return;
    arr = find_array(obj);
    if (!arr) return;
    g_dumped++;
    dump_instance(obj, arr, g_dumped);
}

static u32 build_stub(u32 back) {
    u8* s;
    u32 self, rel;

    s = (u8*)VirtualAlloc((void*)0, 0x1000, 0x3000, 0x40);
    if (!s) return 0;
    self = (u32)(unsigned long)s;
    s[0] = 0x89; s[1] = 0x0D;                 /* mov [g_font_this], ecx */
    *(u32*)(s + 2) = (u32)(unsigned long)&g_font_this;
    s[6] = 0x89; s[7] = 0x25;                 /* mov [g_font_esp], esp  */
    *(u32*)(s + 8) = (u32)(unsigned long)&g_font_esp;
    s[12] = 0x60;                             /* pushad                 */
    s[13] = 0xE8;                             /* call font_hook         */
    rel = (u32)(unsigned long)&font_hook - (self + 13 + 5);
    *(u32*)(s + 14) = rel;
    s[18] = 0x61;                             /* popad                  */
    s[19] = 0x55;                             /* push ebp               */
    s[20] = 0x8B; s[21] = 0xEC;               /* mov ebp,esp            */
    s[22] = 0x83; s[23] = 0xEC; s[24] = 0x14; /* sub esp,14h            */
    s[25] = 0xE9;                             /* jmp back               */
    rel = back - (self + 25 + 5);
    *(u32*)(s + 26) = rel;

    FlushInstructionCache(GetCurrentProcess(), s, 64);
    return self;
}

static void install(void) {
    u32 base, old, i;
    u8* p;
    char line[220];
    u32 stub;

    base = (u32)(unsigned long)GetModuleHandleA((LPCSTR)0);
    if (!base) { log_str("[fp] no module base\r\n"); return; }
    p = (u8*)(unsigned long)(base + FONT_PLACE_RVA);
    if (IsBadReadPtr(p, 8)) { log_str("[fp] target unreadable\r\n"); return; }
    if (!(p[0] == 0x55 && p[1] == 0x8B && p[2] == 0xEC && p[3] == 0x83 && p[4] == 0xEC)) {
        char* q = ap(line, "[fp] unexpected prologue ");
        for (i = 0; i < 6; i++) {
            const char* dg = "0123456789ABCDEF";
            *q++ = dg[p[i] >> 4];
            *q++ = dg[p[i] & 15];
            *q++ = ' ';
        }
        *q = 0;
        ap(q, "\r\n");
        log_str(line);
        return;
    }
    stub = build_stub(base + FONT_PLACE_RVA + FONT_PLACE_LEN);
    if (!stub) { log_str("[fp] stub alloc failed\r\n"); return; }
    if (!VirtualProtect(p, FONT_PLACE_LEN, 0x40, &old)) {
        log_str("[fp] protect failed\r\n");
        return;
    }
    p[0] = 0xE9;
    *(u32*)(p + 1) = stub - (base + FONT_PLACE_RVA + 5);
    p[5] = 0x90;
    VirtualProtect(p, FONT_PLACE_LEN, old, &old);
    FlushInstructionCache(GetCurrentProcess(), p, FONT_PLACE_LEN);
    {
        char* q = ap(line, "[fp] Font::place hooked at ");
        q = put_hex(q, base + FONT_PLACE_RVA);
        ap(q, "\r\n");
        log_str(line);
    }
}

/* ---------- d3d11 entry ---------- */

static void* g_real;
static void* g_pfn_create_device;

typedef long (STD* PFN_CD)(void*, UINT, void*, UINT, const UINT*, UINT, UINT,
                           void**, UINT*, void**);

static int load_real(void) {
    char dir[300];
    char path[340];
    UINT n;
    if (g_pfn_create_device) return 1;
    n = GetSystemDirectoryA(dir, 290);
    if (n == 0) return 0;
    vcn_strcpy(path, dir);
    vcn_strcat(path, "\\d3d11.dll");
    g_real = LoadLibraryA(path);
    if (!g_real) return 0;
    g_pfn_create_device = GetProcAddress((HMODULE)g_real, "D3D11CreateDevice");
    return g_pfn_create_device != 0;
}

__declspec(dllexport) HRESULT STD D3D11CreateDevice(
    void* adapter, UINT driver_type, void* software, UINT flags,
    const UINT* feature_levels, UINT num_levels, UINT sdk_version,
    void** device, UINT* feature_level, void** context)
{
    log_str("[fp] D3D11CreateDevice\r\n");
    if (!load_real()) return (HRESULT)0x80004005L;
    return ((PFN_CD)g_pfn_create_device)(adapter, driver_type, software, flags,
                                         feature_levels, num_levels, sdk_version,
                                         device, feature_level, context);
}

int STD _dllstart(HINSTANCE inst, DWORD reason, void* reserved) {
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        g_inst = (u32)(unsigned long)inst;
        log_str("\r\n[fp] attached\r\n");
        install();
    }
    return 1;
}
