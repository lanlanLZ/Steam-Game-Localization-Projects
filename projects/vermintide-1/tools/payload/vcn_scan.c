/* vcn_scan.c - run inside the game process via the d3d11 proxy.
 *
 * The structural scanner found no 32-byte glyph tables in memory, so the
 * runtime must transform them.  Search instead for the exact 16-byte record
 * of a known glyph (codepoint + u + v + w as IEEE754 floats).  A hit gives
 * us the address of whatever the runtime really reads, and tells us whether
 * it kept the bundle values verbatim.
 *
 * Layout searched:  u32 codepoint, f32 u, f32 v, f32 w
 */
#include "win32_min.h"

__declspec(dllimport) int   STD VirtualQuery(const void*, void*, unsigned long);
__declspec(dllimport) void* STD VirtualAlloc(void*, unsigned long, unsigned long, unsigned long);
__declspec(dllimport) int   STD VirtualFree(void*, unsigned long, unsigned long);
__declspec(dllimport) void* STD CreateThread(void*, unsigned long,
                                             unsigned long (STD *)(void*), void*, unsigned long, unsigned long*);

#define MEM_COMMIT   0x1000
#define MEM_RESERVE  0x2000
#define MEM_RELEASE  0x8000
#define PAGE_NOACCESS 0x01
#define PAGE_GUARD    0x100

typedef struct {
    void* BaseAddress;
    void* AllocationBase;
    u32   AllocationProtect;
    u32   RegionSize;
    u32   State;
    u32   Protect;
    u32   Type;
} MBI;

static int page_ok(u32 protect) {    u32 p = protect & 0xFF;
    if (protect & PAGE_GUARD) return 0;
    if (p == PAGE_NOACCESS) return 0;
    return 1;
}

/* codepoint + u/v/w as floats; built from the values parsed out of the boot
 * and menu font resources */
typedef struct { const char* name; u32 cp; float u, v, w; } SIG;

static SIG g_sigs[] = {
    { "A_32px", 65, 420.0f, 143.0f, 27.0f },
    { "W_32px", 87,   0.0f, 111.0f, 36.0f },
    { "A_42px", 65,  49.0f, 253.0f, 32.0f },
    { "A_28px", 65, 376.0f, 130.0f, 25.0f },
    { "A_14px", 65, 112.0f, 144.0f, 17.0f },
    { "A_boot", 32,   0.0f,  12.0f, 27.0f },
};

static int sig_match(const u8* p, const SIG* s) {
    /* compare the 16 bytes immaterial of alignment: build once per call */
    u32 cp;
    float u, v, w;
    cp = *(const u32*)p;
    if (cp != s->cp) return 0;
    u = *(const float*)(p + 4);
    v = *(const float*)(p + 8);
    w = *(const float*)(p + 12);
    return (u == s->u && v == s->v && w == s->w);
}

static void scan_sigs(void) {
    char* line = (char*)VirtualAlloc((void*)0, 2048, MEM_COMMIT | MEM_RESERVE, 0x04);
    u32 addr = 0x10000;
    u32 nsig = sizeof(g_sigs) / sizeof(g_sigs[0]);
    u32 found[8];
    u32 i;
    if (!line) return;
    for (i = 0; i < nsig; i++) found[i] = 0;
    log_str("[sig] scanning for known glyph records\r\n");
    while (addr < 0x7FFF0000u) {
        MBI mbi;
        int ok = VirtualQuery((void*)(unsigned long)addr, &mbi, sizeof(mbi));
        u32 base, size, off;
        if (!ok) break;
        base = (u32)(unsigned long)mbi.BaseAddress;
        size = mbi.RegionSize;
        if (size == 0) break;
        if (mbi.State == MEM_COMMIT && page_ok(mbi.Protect)) {
            const u8* p = (const u8*)(unsigned long)base;
            for (off = 0; off + 16 <= size; off += 4) {
                u32 cp = *(const u32*)(p + off);
                if (cp != 65 && cp != 87 && cp != 32) continue;
                for (i = 0; i < nsig; i++) {
                    if (sig_match(p + off, &g_sigs[i]) && found[i] < 6) {
                        found[i]++;
                        vcn_strcpy(line, "[sig] ");
                        vcn_strcat(line, g_sigs[i].name);
                        vcn_strcat(line, " at ");
                        put_hex8(line + vcn_strlen(line), base + off);
                        vcn_strcat(line, " ctx=");
                        {
                            u32 back = off >= 8 ? off - 8 : 0;
                            u32 k;
                            for (k = 0; k < 4; k++) {
                                put_hex8(line + vcn_strlen(line), *(const u32*)(p + back + k * 4));
                                vcn_strcat(line, " ");
                            }
                        }
                        vcn_strcat(line, "\r\n");
                        log_str(line);
                    }
                }
            }
        }
        addr = base + size;
        if (addr <= base) break;
    }
    for (i = 0; i < nsig; i++) {
        vcn_strcpy(line, "[sig] hits ");
        vcn_strcat(line, g_sigs[i].name);
        vcn_strcat(line, " = ");
        app_dec(line + vcn_strlen(line), found[i]);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
    VirtualFree(line, 0, MEM_RELEASE);
}

/* ---- caller backtrace helpers (used by the CreateTexture2D hook) ---- */
__declspec(dllimport) void* STD GetModuleHandleA(const char*);

static u32 g_exe_base;

static void init_backtrace(void) {
    g_exe_base = (u32)(unsigned long)GetModuleHandleA((const char*)0);
}

/* frame 0 = the hook's own caller; the EBP chain is walked with validation */
static void log_backtrace(const char* tag, u32 w, u32 h, u32 fmt, u32 ra) {
    char line[320];
    u32 bp = 0, i, mbi[7];
    vcn_strcpy(line, "[call] ");
    vcn_strcat(line, tag);
    vcn_strcat(line, " ");
    app_dec(line + vcn_strlen(line), w);
    vcn_strcat(line, "x");
    app_dec(line + vcn_strlen(line), h);
    vcn_strcat(line, " f");
    app_dec(line + vcn_strlen(line), fmt);
    vcn_strcat(line, " ra=+");
    app_dec(line + vcn_strlen(line), ra - g_exe_base);
    vcn_strcat(line, " frames:");
    __asm__ __volatile__("movl %%ebp, %0" : "=r"(bp));
    for (i = 0; i < 7 && bp > 0x10000 && (bp & 3) == 0; i++) {
        u32 next_bp, ret;
        if (!VirtualQuery((void*)(unsigned long)bp, mbi, 28)) break;
        if (mbi[3] != 0x1000) break;                  /* MEM_COMMIT */
        next_bp = *(u32*)(unsigned long)bp;
        ret = *(u32*)(unsigned long)(bp + 4);
        vcn_strcat(line, " +");
        app_dec(line + vcn_strlen(line), ret - g_exe_base);
        if (next_bp <= bp) break;
        bp = next_bp;
    }
    vcn_strcat(line, "\r\n");
    log_str(line);
}

/* true only if the page at a is committed and readable (no guard) */
static int addr_ok(u32 a) {
    u32 mbi[7];
    if (!VirtualQuery((void*)(unsigned long)a, mbi, 28)) return 0;
    if (mbi[3] != 0x1000) return 0;              /* MEM_COMMIT */
    if (mbi[5] & 0x100) return 0;                /* PAGE_GUARD */
    if ((mbi[5] & 0xFF) == 0x01) return 0;       /* PAGE_NOACCESS */
    return 1;
}

/* copy a printable ASCII string from addr, stopping at any unreadable page */
static void safe_str(u32 addr, char* out, u32 max) {
    u32 k;
    out[0] = 0;
    for (k = 0; k + 1 < max; k++) {
        char c;
        if (!addr_ok(addr + k)) break;
        c = *(const char*)(unsigned long)(addr + k);
        if (c < 0x20 || c > 0x7E) break;
        out[k] = c;
        out[k + 1] = 0;
    }
}

/* Dump nearby code and any embedded string pointers, to identify the caller. */
static void log_code_context(const char* tag, u32 ra) {
    char line[512];
    u32 start, i;
    vcn_strcpy(line, "[code] ");
    vcn_strcat(line, tag);
    vcn_strcat(line, " ra=+");
    app_dec(line + vcn_strlen(line), ra - g_exe_base);
    vcn_strcat(line, "\r\n");
    log_str(line);
    if (ra < g_exe_base + 0x1000 || ra > g_exe_base + 0x2000000) return;
    if (!addr_ok(ra - 96) || !addr_ok(ra - 4)) return;
    start = ra - 96;
    for (i = 0; i < 96; i += 4) {
        u32 word, k;
        char cbuf[48];
        if (!addr_ok(start + i)) break;
        word = *(u32*)(unsigned long)(start + i);
        if (word < g_exe_base || word > g_exe_base + 0x2000000) continue;
        safe_str(word, cbuf, 40);
        if (vcn_strlen(cbuf) >= 5) {
            vcn_strcpy(line, "[code]   @+");
            app_dec(line + vcn_strlen(line), start + i - g_exe_base);
            vcn_strcat(line, " -> \"");
            vcn_strcat(line, cbuf);
            vcn_strcat(line, "\"\r\n");
            log_str(line);
        }
        /* also try reading the string one byte earlier (common off-by-one) */
        safe_str(word - 1, cbuf, 40);
        if (vcn_strlen(cbuf) >= 5) {
            vcn_strcpy(line, "[code]   @+");
            app_dec(line + vcn_strlen(line), start + i - g_exe_base);
            vcn_strcat(line, " -> \"");
            vcn_strcat(line, cbuf);
            vcn_strcat(line, "\"\r\n");
            log_str(line);
        }
        k = 0;
        (void)k;
    }
}

static u32 STD scan_thread(void* param) {
    (void)param;
    Sleep(9000);
    scan_sigs();
    return 0;
}

static void start_scan(void) {
    u32 tid = 0;
    CreateThread((void*)0, 0, scan_thread, (void*)0, 0, &tid);
}
