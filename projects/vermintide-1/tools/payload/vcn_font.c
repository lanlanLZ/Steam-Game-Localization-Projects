/* vcn_font.c -- inline hook on stingray::Font::place
 *
 * Target: vermintide.exe+0x244500 (VA 0x644500).  Prologue is
 *
 *     55            push ebp
 *     8B EC         mov  ebp, esp
 *     83 EC 14      sub  esp, 14h
 *
 * six bytes, no relative operands, so the trampoline is trivial: overwrite six
 * bytes with `jmp stub`; the stub saves ECX (Font*) and ESP, calls a C
 * observer, replays the six original bytes and jumps back to +6.
 *
 * Turn 1 (done): patched ONE Font instance's 'A' record with 'B''s rect and the
 * highlighted menu entry changed from "Audio Settings" to "Budio Settings".
 * That proved the runtime glyph table is what the renderer samples.
 *
 * Turn 2 (this build):
 *   - patch EVERY distinct Font instance exactly once (the UI keeps several:
 *     one per size/style), so the whole screen is covered;
 *   - log the first calls' stack arguments and probe them for text, which is
 *     what the transcoding step needs.
 */

#define FONT_PLACE_RVA   0x244500u
#define FONT_PLACE_LEN   6
#define FONT_REC_BYTES   36
#define FONT_MAX_SEEN    64
#define FONT_LOG_CALLS   8
#define FONT_LOG_ARGS    6

/* Chinese slot table, filled from cn_slots.txt next to the DLL. */
#define CN_MAX 128
#define CN_STRIP_ROWS 128

typedef struct {
    u32 cp, slot, u, v, w, h, adv;
} CN_SLOT;

static CN_SLOT g_cn[CN_MAX];
static u32 g_cn_n;
static u8* g_strip;          /* 512 x 26 RGBA stamp, blitted into every font atlas */
static u32 g_strip_ok;

static u32 cn_lookup_slot(u32 cp);

static u32  g_font_target;
static u32  g_font_this;
static u32  g_font_esp;
static u32  g_font_calls;
static u32  g_font_seen[FONT_MAX_SEEN];
static u32  g_font_seen_n;
static u8   g_font_orig[FONT_PLACE_LEN];
static u8*  g_font_stub;

__declspec(dllimport) void* STD VirtualAlloc(void*, unsigned long, unsigned long, unsigned long);
__declspec(dllimport) int   STD IsBadReadPtr(const void*, unsigned long);
__declspec(dllimport) int   STD FlushInstructionCache(HANDLE, const void*, unsigned long);

static void font_log_hex(const char* tag, u32 addr, u32 bytes);
static void font_apply_to(u32 obj, u32 index);

static void font_line(const char* a, u32 v, const char* b, u32 w) {
    char line[200];
    char* p = line;
    vcn_strcpy(p, a);
    p = put_hex8(line + vcn_strlen(line), v);
    vcn_strcat(p, b);
    p = put_hex8(line + vcn_strlen(line), w);
    vcn_strcat(p, "\r\n");
    log_str(line);
}

static void font_log_hex(const char* tag, u32 addr, u32 bytes) {
    char line[220];
    u32 i, j;
    u8* p = (u8*)(unsigned long)addr;
    if (!addr || IsBadReadPtr(p, bytes)) {
        vcn_strcpy(line, "[font] cannot read ");
        vcn_strcat(line, tag);
        vcn_strcat(line, "\r\n");
        log_str(line);
        return;
    }
    for (i = 0; i < bytes; i += 16) {
        char* q = line;
        vcn_strcpy(q, "[font] ");
        q = put_hex8(q + 7, addr + i);
        *q++ = ' ';
        *q = 0;
        for (j = 0; j < 16 && i + j < bytes; j++) {
            const char* dg = "0123456789ABCDEF";
            u8 b = p[i + j];
            *q++ = dg[b >> 4];
            *q++ = dg[b & 15];
            *q++ = ' ';
        }
        *q++ = '\r';
        *q++ = '\n';
        *q = 0;
        log_str(line);
    }
}

/* find the glyph array: u32 32, then 33 and 34 at 36-byte stride */
static u32 font_find_array(u32 obj) {
    u32 off;
    if (!obj || IsBadReadPtr((void*)(unsigned long)obj, 8)) return 0;
    obj = *(u32*)(unsigned long)obj;              /* [Font*] */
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

/* dump the arguments of a call, looking for a pointer to printable text */
static void font_probe_args(void) {
    u32 i;
    char line[200];
    u32 esp = g_font_esp;
    if (!esp || IsBadReadPtr((void*)(unsigned long)esp, 4 * (FONT_LOG_ARGS + 2))) return;

    vcn_strcpy(line, "[font] args:");
    for (i = 1; i <= FONT_LOG_ARGS; i++) {
        u32 v = *(u32*)(unsigned long)(esp + 4 * i);
        vcn_strcat(line, " ");
        put_hex8(line + vcn_strlen(line), v);
    }
    vcn_strcat(line, "\r\n");
    log_str(line);

    for (i = 1; i <= FONT_LOG_ARGS; i++) {
        u32 v = *(u32*)(unsigned long)(esp + 4 * i);
        if (v < 0x10000 || v > 0x7FFF0000) continue;
        if (IsBadReadPtr((void*)(unsigned long)v, 48)) continue;
        font_log_hex("arg", v, 48);
    }
}

#if 0   /* superseded by vcn_cn.c (dynamic slots) */
static void font_patch_instance(u32 arr, u32 index) {
    u32 k, i, done = 0;
    char line[200];

    for (k = 0; k < 400; k++) {
        u32 rec = arr + k * FONT_REC_BYTES;
        u32 cp;
        if (IsBadReadPtr((void*)(unsigned long)rec, FONT_REC_BYTES)) break;
        cp = *(u32*)(unsigned long)rec;
        if ((i32)cp < 0) continue;
        for (i = 0; i < g_cn_n; i++) {
            if (g_cn[i].slot != cp) continue;
            {
                float* f = (float*)(unsigned long)(rec + 4);
                f[0] = (float)g_cn[i].u;
                f[1] = (float)g_cn[i].v;
                f[2] = (float)g_cn[i].w;
                f[3] = (float)g_cn[i].h;
                f[4] = 0.0f;                 /* x offset */
                f[5] = 0.0f;                 /* y offset */
                f[6] = (float)g_cn[i].adv;   /* advance */
                f[7] = 0.0f;
                done++;
            }
        }
    }
    vcn_strcpy(line, "[font] instance ");
    app_dec(line + vcn_strlen(line), index);
    vcn_strcat(line, " slots written=");
    app_dec(line + vcn_strlen(line), done);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

static void font_apply_to(u32 obj, u32 index) {
    u32 arr = font_find_array(obj);
    if (!arr) return;
    font_patch_instance(arr, index);
}

/* called from the stub, all registers already pushed */
/* ---- codepoint substitution ---------------------------------------------
 *
 * The call is `Font::place(prev_cp, cur_cp, ...)` -- one call per glyph, the
 * two integers are the previous and current codepoint (kerning pair).  Calls
 * 1..4 in the log read (0,'W') ('W','A') ('A','R') ('R','H'): the game was
 * drawing "WARH...".
 *
 * So a Chinese codepoint can be swapped for an ASCII one *in the argument
 * slot*, and the engine will draw that ASCII glyph at the current pen and
 * advance by its width.  That is the whole "slot" mechanism, and this build
 * proves it by drawing 中文测试 as ABCD.
 */
static u32 font_map_cp(u32 cp) {
    if (cp == 0x4E2D) return 'A';   /* 中 */
    if (cp == 0x6587) return 'B';   /* 文 */
    if (cp == 0x6D4B) return 'C';   /* 测 */
    if (cp == 0x8BD5) return 'D';   /* 试 */
    if (cp == 0x6218) return 'E';   /* 战 */
    if (cp == 0x9F20) return 'F';   /* 鼠 */
    if (cp == 0x75AB) return 'G';   /* 疫 */
    if (cp == 0x4E16) return 'H';   /* 世 */
    if (cp == 0x754C) return 'I';   /* 界 */
    return 'Z';
}

static u32 g_font_subs;

static void font_substitute(void) {
    u32 esp = g_font_esp;
    u32 cur, slot;
    char line[200];

    if (!esp || IsBadReadPtr((void*)(unsigned long)esp, 12)) return;
    cur = *(u32*)(unsigned long)(esp + 8);          /* arg2 = current codepoint */
    if (cur < 0x2E80) return;                       /* not CJK */

    slot = cn_lookup_slot(cur);
    if (!slot) return;                              /* no glyph for this char yet */
    *(u32*)(unsigned long)(esp + 8) = slot;
    g_font_subs++;

    if (g_font_subs <= 24) {
        vcn_strcpy(line, "[font] sub U+");
        put_hex8(line + vcn_strlen(line), cur);
        vcn_strcat(line, " -> U+");
        put_hex8(line + vcn_strlen(line), slot);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
}

/* Scan the caller's stack for pointers to printable strings.
 *
 * Font::place only receives (prev_cp, cur_cp, ...), so the *whole string* is
 * still up the stack, in the frame of whoever is iterating the text.  Walking
 * [esp, esp+4K) and dereferencing every dword that could be a pointer is the
 * cheapest way to find it: the engine's own text buffer will be one of them,
 * and it will contain the characters we are being asked to draw.
 */
#endif  /* old static CN implementation */

static int font_is_text(u32 addr, u32* out_len) {
    u32 i, n = 0;
    u8* p = (u8*)(unsigned long)addr;
    if (addr < 0x10000 || addr > 0x7FFF0000) return 0;
    if (IsBadReadPtr(p, 4)) return 0;
    for (i = 0; i < 64; i++) {
        u8 c = p[i];
        if (c == 0) break;
        if (c == '\r' || c == '\n' || c == '\t') { n++; continue; }
        if (c < 0x20 || c > 0x7E) return 0;
        n++;
    }
    if (n < 4) return 0;
    *out_len = n;
    return 1;
}

static void font_scan_stack(void) {
    u32 esp = g_font_esp;
    u32 i, found = 0;
    char line[240];

    if (!esp) return;
    for (i = 0; i < 0x1000 && found < 24; i += 4) {
        u32 v = *(u32*)(unsigned long)(esp + i);
        u32 len;
        if (!font_is_text(v, &len)) continue;
        if (v >= esp && v < esp + 0x1000) continue;      /* pointer into the stack itself */
        vcn_strcpy(line, "[font] stack+");
        put_hex8(line + vcn_strlen(line), i);
        vcn_strcat(line, " -> ");
        put_hex8(line + vcn_strlen(line), v);
        vcn_strcat(line, " '");
        {
            u32 k;
            char* q = line + vcn_strlen(line);
            for (k = 0; k < 40; k++) {
                char c = *(char*)(unsigned long)(v + k);
                if (!c) break;
                *q++ = (c >= 0x20 && c <= 0x7E) ? c : '.';
            }
            *q = 0;
        }
        vcn_strcat(line, "'\r\n");
        log_str(line);
        found++;
    }
}

/* ---------------------------------------------------------------- second hook
 *
 * Font::place is called per glyph from 0x588A00 (return address 0x588BD0 in the
 * log).  That function has a 0x898-byte frame and is very likely the text
 * layout entry, i.e. the place where the *whole string* lives.  Hooking its
 * prologue gives us the arguments directly:
 *
 *     55                push ebp
 *     8B EC             mov  ebp, esp
 *     81 EC 98 08 00 00 sub  esp, 898h
 *
 * nine bytes, no relative operands (55 | 8B EC | 81 EC imm32 = 1+2+6).
 */
#define LAYOUT_RVA   0x188A00u
#define LAYOUT_LEN   9

static u32 g_lyt_target;
static u32 g_lyt_esp;
static u32 g_lyt_calls;
static u8* g_lyt_stub;

static int font_is_text(u32 addr, u32* out_len);

static void lyt_dump_arg(const char* tag, u32 v) {
    char line[240];
    u32 len;
    if (font_is_text(v, &len)) {
        u32 k;
        char* q;
        vcn_strcpy(line, "[lyt] ");
        vcn_strcat(line, tag);
        vcn_strcat(line, " TEXT '");
        q = line + vcn_strlen(line);
        for (k = 0; k < 60 && k < len; k++) *q++ = *(char*)(unsigned long)(v + k);
        *q = 0;
        vcn_strcat(line, "'\r\n");
        log_str(line);
        return;
    }
    vcn_strcpy(line, "[lyt] ");
    vcn_strcat(line, tag);
    vcn_strcat(line, " = ");
    put_hex8(line + vcn_strlen(line), v);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

static void lyt_c_hook(void) {
    u32 esp = g_lyt_esp;
    u32 i;
    char line[200];

    /* Only the very first call is interesting, and several threads can reach
     * this function at once -- dumping from more than one of them interleaves
     * half-written lines into the log. */
    if (g_lyt_calls != 0) return;
    g_lyt_calls = 1;
    vcn_strcpy(line, "[lyt] hit\r\n");
    log_str(line);
    if (!esp || IsBadReadPtr((void*)(unsigned long)esp, 40)) return;

    for (i = 1; i <= 8; i++) {
        char tag[12];
        u32 v = *(u32*)(unsigned long)(esp + 4 * i);
        u32 tlen = 0;
        vcn_strcpy(tag, "arg");
        app_dec(tag + 3, i);
        lyt_dump_arg(tag, v);
        if (!font_is_text(v, &tlen) && v > 0x10000 && v < 0x7FFF0000 &&
            !IsBadReadPtr((void*)(unsigned long)v, 32)) {
            u32 j;
            for (j = 0; j < 8; j++) {
                char tag2[16];
                u32 w = *(u32*)(unsigned long)(v + 4 * j);
                vcn_strcpy(tag2, "  [+");
                app_dec(tag2 + 4, j * 4);
                vcn_strcat(tag2, "]");
                lyt_dump_arg(tag2, w);
            }
        }
    }

    /* arg4 is an array of pointers, each entry 0x41 bytes apart -- the engine's
     * per-character layout records.  Look inside the first few: if one of them
     * still holds a pointer to the source string, we can swap the text there. */
    {
        u32 arr = *(u32*)(unsigned long)(esp + 4 * 4);
        u32 k;
        if (arr > 0x10000 && arr < 0x7FFF0000 && !IsBadReadPtr((void*)(unsigned long)arr, 16)) {
            for (k = 0; k < 3; k++) {
                u32 rec = *(u32*)(unsigned long)(arr + 4 * k);
                char tag[16];
                vcn_strcpy(tag, "rec");
                app_dec(tag + 3, k);
                lyt_dump_arg(tag, rec);
                if (rec > 0x10000 && rec < 0x7FFF0000 &&
                    !IsBadReadPtr((void*)(unsigned long)rec, 0x41)) {
                    char line2[240];
                    u32 j2;
                    vcn_strcpy(line2, "[lyt]   ");
                    vcn_strcat(line2, tag);
                    vcn_strcat(line2, " bytes:");
                    for (j2 = 0; j2 < 16; j2++) {
                        const char* dg = "0123456789ABCDEF";
                        u8 b = *(u8*)(unsigned long)(rec + j2);
                        line2[vcn_strlen(line2)] = ' ';
                        line2[vcn_strlen(line2)] = dg[b >> 4];
                        line2[vcn_strlen(line2)] = dg[b & 15];
                    }
                    vcn_strcat(line2, "\r\n");
                    log_str(line2);
                    for (j2 = 0; j2 < 8; j2++) {
                        u32 w = *(u32*)(unsigned long)(rec + 8 * j2);
                        char tag2[20];
                        vcn_strcpy(tag2, tag);
                        vcn_strcat(tag2, "+");
                        app_dec(tag2 + vcn_strlen(tag2), j2 * 8);
                        lyt_dump_arg(tag2, w);
                    }
                }
            }
        }
    }
}

static u32 lyt_build_stub(u32 back) {
    u8* s = (u8*)VirtualAlloc((void*)0, 0x1000, 0x3000, 0x40);
    u32 self, rel;
    if (!s) return 0;
    self = (u32)(unsigned long)s;

    s[0] = 0x89; s[1] = 0x25;
    *(u32*)(s + 2) = (u32)(unsigned long)&g_lyt_esp;
    s[6] = 0x60;
    s[7] = 0xE8;
    rel = (u32)(unsigned long)&lyt_c_hook - (self + 7 + 5);
    *(u32*)(s + 8) = rel;
    s[12] = 0x61;
    s[13] = 0x55;
    s[14] = 0x8B; s[15] = 0xEC;
    s[16] = 0x81; s[17] = 0xEC; s[18] = 0x98; s[19] = 0x08; s[20] = 0x00; s[21] = 0x00;
    s[22] = 0xE9;
    rel = back - (self + 22 + 5);
    *(u32*)(s + 23) = rel;

    FlushInstructionCache(GetCurrentProcess(), s, 64);
    return self;
}

static void vcn_layout_init(void) {
    u32 base = (u32)(unsigned long)GetModuleHandleA((LPCSTR)0);
    u8* p;
    u32 old, i;
    char line[200];

    if (!base) return;
    g_lyt_target = base + LAYOUT_RVA;
    p = (u8*)(unsigned long)g_lyt_target;
    if (IsBadReadPtr(p, 8)) { log_str("[lyt] target unreadable\r\n"); return; }
    if (!(p[0] == 0x55 && p[1] == 0x8B && p[2] == 0xEC && p[3] == 0x81)) {
        vcn_strcpy(line, "[lyt] unexpected prologue ");
        for (i = 0; i < 8; i++) {
            const char* dg = "0123456789ABCDEF";
            line[vcn_strlen(line)] = dg[p[i] >> 4];
            line[vcn_strlen(line)] = dg[p[i] & 15];
            line[vcn_strlen(line)] = ' ';
        }
        vcn_strcat(line, "\r\n");
        log_str(line);
        return;
    }
    g_lyt_stub = (u8*)(unsigned long)lyt_build_stub(g_lyt_target + LAYOUT_LEN);    if (!g_lyt_stub) { log_str("[lyt] alloc failed\r\n"); return; }
    if (!VirtualProtect(p, LAYOUT_LEN, 0x40, &old)) { log_str("[lyt] protect failed\r\n"); return; }
    p[0] = 0xE9;
    *(u32*)(p + 1) = (u32)(unsigned long)g_lyt_stub - (g_lyt_target + 5);
    p[5] = 0x90; p[6] = 0x90; p[7] = 0x90; p[8] = 0x90;
    VirtualProtect(p, LAYOUT_LEN, old, &old);
    FlushInstructionCache(GetCurrentProcess(), p, LAYOUT_LEN);
    vcn_strcpy(line, "[lyt] hooked layout at ");
    put_hex8(line + vcn_strlen(line), g_lyt_target);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

#if 0   /* superseded by vcn_cn.c (dynamic slots) */
/* ---- Chinese slot table -------------------------------------------------
 *
 * The atlas has 141 free rows at the bottom.  build_cn_atlas.py paints CJK
 * glyphs into 26x26 cells there and writes cn_slots.txt (cp slot u v w h adv)
 * plus atlas_cn.bin / atlas_ref.bin next to the DLL.
 *
 * At runtime we
 *   1. swap the uploaded 512x512 atlas for ours (vcn_proxy.c calls us),
 *   2. repoint the slot codepoints' glyph records at the cells,
 *   3. rewrite CJK codepoints to slots in Font::place.
 */
__declspec(dllimport) int   STD ReadFile(HANDLE, void*, DWORD, DWORD*, void*);
__declspec(dllimport) DWORD STD GetFileSize(HANDLE, DWORD*);
__declspec(dllimport) DWORD STD GetFileSize(HANDLE, DWORD*);

static int cn_open(const char* name, HANDLE* out) {
    char path[520];
    DWORD n = GetModuleFileNameA(g_inst, path, 500);
    if (!n || n >= 500) return 0;
    while (n > 0 && path[n - 1] != '\\') n--;
    path[n] = 0;
    if (vcn_strlen(path) + vcn_strlen(name) + 1 >= 500) return 0;
    vcn_strcat(path, name);
    *out = CreateFileA(path, (DWORD)0x80000000, FILE_SHARE_READ | FILE_SHARE_WRITE,
                       (void*)0, 3 /* OPEN_EXISTING */, FILE_ATTRIBUTE_NORMAL, (void*)0);
    return *out != INVALID_HANDLE_VALUE;
}

static u32 cn_read(const char* name, u8* buf, u32 max) {
    HANDLE h;
    DWORD got = 0;
    if (!cn_open(name, &h)) return 0;
    ReadFile(h, buf, max, &got, (void*)0);
    CloseHandle(h);
    return got;
}

static u32 cn_atoi(const char** p) {
    u32 v = 0;
    while (**p == ' ' || **p == '\t') (*p)++;
    while (**p >= '0' && **p <= '9') { v = v * 10 + (u32)(**p - '0'); (*p)++; }
    return v;
}

static void cn_load(void) {
    static char buf[4096];
    u32 n, i;
    const char* p;
    char line[200];

    n = cn_read("cn_slots.txt", (u8*)buf, sizeof(buf) - 1);
    if (!n) { log_str("[cn] cn_slots.txt missing\r\n"); return; }
    buf[n] = 0;

    p = buf;
    while (*p && g_cn_n < CN_MAX) {
        CN_SLOT s;
        s.cp = cn_atoi(&p);   while (*p == ' ') p++;
        s.slot = cn_atoi(&p); while (*p == ' ') p++;
        s.u = cn_atoi(&p);    while (*p == ' ') p++;
        s.v = cn_atoi(&p);    while (*p == ' ') p++;
        s.w = cn_atoi(&p);    while (*p == ' ') p++;
        s.h = cn_atoi(&p);    while (*p == ' ') p++;
        s.adv = cn_atoi(&p);
        while (*p == '\r' || *p == '\n') p++;
        if (s.cp && s.slot) {
            g_cn[g_cn_n].cp = s.cp;
            g_cn[g_cn_n].slot = s.slot;
            g_cn[g_cn_n].u = s.u;
            g_cn[g_cn_n].v = s.v;
            g_cn[g_cn_n].w = s.w;
            g_cn[g_cn_n].h = s.h;
            g_cn[g_cn_n].adv = s.adv;
            g_cn_n++;
        }
    }

    g_strip = (u8*)VirtualAlloc((void*)0, 512 * CN_STRIP_ROWS * 4, 0x3000, 0x04 /* PAGE_READWRITE */);
    if (!g_strip) { log_str("[cn] strip alloc failed\r\n"); return; }
    if (cn_read("cjk_strip.bin", g_strip, 512 * CN_STRIP_ROWS * 4) != 512 * CN_STRIP_ROWS * 4) {
        log_str("[cn] cjk_strip.bin bad size\r\n");
        g_strip = (u8*)0;
        return;
    }
    g_strip_ok = 1;

    vcn_strcpy(line, "[cn] slots=");
    app_dec(line + vcn_strlen(line), g_cn_n);
    vcn_strcat(line, " strip=ok\r\n");
    log_str(line);
    for (i = 0; i < g_cn_n && i < 4; i++) {
        vcn_strcpy(line, "[cn]   U+");
        put_hex8(line + vcn_strlen(line), g_cn[i].cp);
        vcn_strcat(line, " -> slot ");
        app_dec(line + vcn_strlen(line), g_cn[i].slot);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
}

static int cn_atlas_ready(void) { return g_strip_ok; }

/* Font atlases are pure white RGB with the glyph shapes in alpha: most texels
 * are fully transparent and a minority are fully opaque.  A blank white
 * texture ("blank_offscreen" and friends) is white everywhere *including*
 * alpha, and matching that one breaks the quest menu -- which is exactly the
 * crash this check exists to prevent. */
static int cn_atlas_matches(const u8* data) {
    u32 i, white = 0, clear = 0, solid = 0, total = 0;
    if (!g_strip_ok || !data) return 0;
    for (i = 0; i < 512 * 512 * 4; i += 4 * 97) {
        total++;
        if (data[i] == 255 && data[i + 1] == 255 && data[i + 2] == 255) white++;
        if (data[i + 3] < 32) clear++;
        else if (data[i + 3] > 200) solid++;
    }
    if (total < 100) return 0;
    if (white * 100 < total * 95) return 0;
    if (clear * 100 < total * 30) return 0;      /* glyph atlases are mostly empty */
    if (solid * 100 < total * 3) return 0;       /* but do contain ink */
    return 1;
}

/* blit the CJK stamp into the atlas at y=372 (rows 372..397 are free in every
 * font atlas we dumped) */
static void cn_atlas_blit(u8* dst) {
    u32 i;
    u8* p = dst + 372 * 512 * 4;
    for (i = 0; i < 512 * CN_STRIP_ROWS * 4; i++) p[i] = g_strip[i];
}

static u32 cn_lookup_slot(u32 cp) {
    u32 i;
    for (i = 0; i < g_cn_n; i++)
        if (g_cn[i].cp == cp) return g_cn[i].slot;
    return 0;
}

static u32 g_patched_arr[64];
static u32 g_patched_n;

static void font_c_hook(void) {
    u32 obj = g_font_this;
    u32 arr, i;

    g_font_calls++;
    font_substitute();
    if (!obj) return;

    arr = font_find_array(obj);
    if (!arr) return;
    for (i = 0; i < g_patched_n; i++)
        if (g_patched_arr[i] == arr) return;        /* already done */
    if (g_patched_n >= 64) return;
    g_patched_arr[g_patched_n] = arr;
    font_apply_to(obj, g_patched_n);
    g_patched_n++;
}

#endif  /* old static CN implementation */

/* dynamic slot implementation: glyph library + LRU slots + texture updates */
#include "vcn_cn.c"

static u32 font_build_stub(u32 back) {
    u8* s;
    u32 self;
    u32 rel;

    s = (u8*)VirtualAlloc((void*)0, 0x1000, 0x3000, 0x40);
    if (!s) return 0;
    self = (u32)(unsigned long)s;

    /* mov dword ptr [g_font_this], ecx */
    s[0] = 0x89; s[1] = 0x0D;
    *(u32*)(s + 2) = (u32)(unsigned long)&g_font_this;
    /* mov dword ptr [g_font_esp], esp */
    s[6] = 0x89; s[7] = 0x25;
    *(u32*)(s + 8) = (u32)(unsigned long)&g_font_esp;
    /* pushad */
    s[12] = 0x60;
    /* call font_c_hook */
    s[13] = 0xE8;
    rel = (u32)(unsigned long)&font_c_hook - (self + 13 + 5);
    *(u32*)(s + 14) = rel;
    /* popad */
    s[18] = 0x61;
    /* push ebp; mov ebp,esp; sub esp,14h */
    s[19] = 0x55;
    s[20] = 0x8B; s[21] = 0xEC;
    s[22] = 0x83; s[23] = 0xEC; s[24] = 0x14;
    /* jmp back */
    s[25] = 0xE9;
    rel = back - (self + 25 + 5);
    *(u32*)(s + 26) = rel;

    FlushInstructionCache(GetCurrentProcess(), s, 64);
    return self;
}

static void vcn_font_init(void) {
    u32 base, old, i;
    char line[200];
    u8* p;

    base = (u32)(unsigned long)GetModuleHandleA((LPCSTR)0);
    if (!base) { log_str("[font] no module base\r\n"); return; }
    cn_load();
    g_font_target = base + FONT_PLACE_RVA;

    p = (u8*)(unsigned long)g_font_target;
    if (IsBadReadPtr(p, 8)) { log_str("[font] target unreadable\r\n"); return; }
    if (!(p[0] == 0x55 && p[1] == 0x8B && p[2] == 0xEC && p[3] == 0x83 && p[4] == 0xEC)) {
        vcn_strcpy(line, "[font] unexpected prologue ");
        for (i = 0; i < 6; i++) {
            const char* dg = "0123456789ABCDEF";
            line[vcn_strlen(line)] = dg[p[i] >> 4];
            line[vcn_strlen(line)] = dg[p[i] & 15];
            line[vcn_strlen(line)] = ' ';
        }
        vcn_strcat(line, "\r\n");
        log_str(line);
        return;
    }

    for (i = 0; i < FONT_PLACE_LEN; i++) g_font_orig[i] = p[i];
    g_font_stub = (u8*)(unsigned long)font_build_stub(g_font_target + FONT_PLACE_LEN);
    if (!g_font_stub) { log_str("[font] VirtualAlloc failed\r\n"); return; }

    if (!VirtualProtect(p, FONT_PLACE_LEN, 0x40, &old)) {
        log_str("[font] VirtualProtect failed\r\n");
        return;
    }
    p[0] = 0xE9;
    *(u32*)(p + 1) = (u32)(unsigned long)g_font_stub - (g_font_target + 5);
    p[5] = 0x90;
    VirtualProtect(p, FONT_PLACE_LEN, old, &old);
    FlushInstructionCache(GetCurrentProcess(), p, FONT_PLACE_LEN);

    font_line("[font] hooked Font::place at ", g_font_target, " stub=",
              (u32)(unsigned long)g_font_stub);
}
