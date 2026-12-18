/* vcn_cn.c -- dynamic CJK slots for the font atlas.
 *
 * The atlas is 512x512 with ~141 free rows at the bottom, far fewer cells than
 * the 1,706 characters the translation uses, so the slots are a cache:
 *
 *   1. glyphs.bin holds every character as a 24x24 alpha bitmap;
 *   2. the first time a character is drawn it takes the least recently used
 *      slot, its bitmap becomes a small 24x24 RGBA texture (created with
 *      CreateTexture2D, whose real pointer we already have) and that tile is
 *      copied into the atlas with CopySubresourceRegion (context vtable slot
 *      34: 8 arguments, ret 0x20 -- identified from a CE disassembly dump);
 *   3. Font::place then draws the slot codepoint instead of the CJK one.
 *
 * Slot codepoints are 0xC0..0xFF: defined in Latin-1, so every font resource has
 * a record for them, and never used by the English UI.
 */
#define CN_CELL      32
#define CN_COLS      (512 / CN_CELL)      /* 16 */
#define CN_ROWS      4
#define CN_SLOTS     (CN_COLS * CN_ROWS)
#define CN_MAXCP     64                   /* 0xC0..0xFF */
#define CN_Y0        372
#define CN_HASH      4096

typedef struct {
    u32 cp;
    u32 off;
} CN_GLYPH;

static u8*  g_gl;
static u32  g_gl_n;
static u32  g_gl_cell = CN_CELL;
static CN_GLYPH g_gl_index[CN_HASH];
static u8   g_gl_used[CN_HASH];

static u8*  g_atlas_cpu;
static u32  g_atlas_cpu_ok;
static void* g_cn_tex[8];
static u32  g_cn_tex_n;

static u32  g_slot_cp[CN_MAXCP];
static u32  g_slot_tick[CN_MAXCP];
static u32  g_tick;
static u32  g_font_subs;
static u32  g_cn_pushes;

static void font_apply_to(u32 obj, u32 index);

__declspec(dllimport) int STD ReadFile(HANDLE, void*, DWORD, DWORD*, void*);

static void cn_note_atlas(void* tex) {
    u32 i;
    if (!tex) return;
    for (i = 0; i < g_cn_tex_n; i++) if (g_cn_tex[i] == tex) return;
    if (g_cn_tex_n < 8) g_cn_tex[g_cn_tex_n++] = tex;
}

static u32 cn_hash(u32 cp) { return (cp * 2654435761u) & (CN_HASH - 1); }

static void cn_index_glyphs(void) {
    u32 i;
    for (i = 0; i < g_gl_n; i++) {
        /* g_gl starts at the first record: the 12-byte header was read into a
         * separate buffer, so there is no +12 here. */
        u32 cp = *(u32*)(unsigned long)(g_gl + i * (4 + CN_CELL * CN_CELL));
        u32 h = cn_hash(cp);
        while (g_gl_used[h]) h = (h + 1) & (CN_HASH - 1);
        g_gl_used[h] = 1;
        g_gl_index[h].cp = cp;
        g_gl_index[h].off = i * (4 + CN_CELL * CN_CELL) + 4;
    }
}

static u32 cn_glyph_off(u32 cp) {
    u32 h = cn_hash(cp);
    while (g_gl_used[h]) {
        if (g_gl_index[h].cp == cp) return g_gl_index[h].off;
        h = (h + 1) & (CN_HASH - 1);
    }
    return 0;
}

/* ---------- texture upload ---------- */

typedef struct {
    u32 Width, Height, MipLevels, ArraySize, Format;
    u32 SampleCount, SampleQuality;
    u32 Usage, BindFlags, CPUAccessFlags, MiscFlags;
} CN_TEXDESC;

typedef struct { const void* pSysMem; u32 SysMemPitch; u32 SysMemSlicePitch; } CN_SUBRES;

typedef long (STD* PFN_CTD2)(void*, const CN_TEXDESC*, const CN_SUBRES*, void**);
typedef void (STD* PFN_COPYREG)(void*, void*, u32, u32, u32, u32, void*, const void*);
typedef u32  (STD* PFN_RELEASE)(void*);

#define CN_CTX_COPYREGION 34
#define CN_FMT_RGBA8      28
#define CN_USAGE_DEFAULT  0
#define CN_BIND_SRV       0x08

static void cn_push_rect(u32 u, u32 v, const u8* tile) {
    /* disabled for the isolation test: the atlas is baked at creation time */
    (void)u; (void)v; (void)tile;
    return;
}

static void cn_push_rect_unused(u32 u, u32 v, const u8* tile) {
    CN_TEXDESC desc;
    CN_SUBRES init;
    void* tex = (void*)0;
    void** cvt;
    PFN_CTD2 ctd;
    u32 i;

    if (!g_context || !g_orig_ctd || !g_cn_tex_n) return;
    ctd = (PFN_CTD2)g_orig_ctd;

    desc.Width = CN_CELL;
    desc.Height = CN_CELL;
    desc.MipLevels = 1;
    desc.ArraySize = 1;
    desc.Format = CN_FMT_RGBA8;
    desc.SampleCount = 1;
    desc.SampleQuality = 0;
    desc.Usage = CN_USAGE_DEFAULT;
    desc.BindFlags = CN_BIND_SRV;
    desc.CPUAccessFlags = 0;
    desc.MiscFlags = 0;

    init.pSysMem = tile;
    init.SysMemPitch = CN_CELL * 4;
    init.SysMemSlicePitch = 0;

    if (ctd(g_device, &desc, &init, &tex) != 0 || !tex) {
        if (g_cn_pushes < 3) log_str("[cn] tile texture failed\r\n");
        return;
    }

    cvt = *(void***)g_context;
    if (cvt && cvt[CN_CTX_COPYREGION]) {
        PFN_COPYREG fn = (PFN_COPYREG)cvt[CN_CTX_COPYREGION];
        for (i = 0; i < g_cn_tex_n; i++) {
            if (!g_cn_tex[i]) continue;
            fn(g_context, g_cn_tex[i], 0, u, v, 0, tex, (const void*)0);
        }
        g_cn_pushes++;
        if (g_cn_pushes <= 5) {
            char line[160];
            vcn_strcpy(line, "[cn] tile -> atlas at ");
            app_dec(line + vcn_strlen(line), u);
            vcn_strcat(line, ",");
            app_dec(line + vcn_strlen(line), v);
            vcn_strcat(line, "\r\n");
            log_str(line);
        }
    } else if (g_cn_pushes < 3) {
        log_str("[cn] no copyregion entry\r\n");
    }

    ((PFN_RELEASE)(*(void***)tex)[2])(tex);
}

/* ---------- glyph library ---------- */

static void cn_load(void) {
    char path[520];
    HANDLE h;
    DWORD n, got = 0;
    u32 bytes;

    n = GetModuleFileNameA(g_inst, path, 500);
    if (!n) return;
    while (n > 0 && path[n - 1] != '\\') n--;
    path[n] = 0;
    vcn_strcat(path, "glyphs.bin");
    h = CreateFileA(path, (DWORD)0x80000000, FILE_SHARE_READ | FILE_SHARE_WRITE,
                    (void*)0, 3, FILE_ATTRIBUTE_NORMAL, (void*)0);
    if (h == INVALID_HANDLE_VALUE) { log_str("[cn] glyphs.bin missing\r\n"); return; }

    {
        u8 hdr[12];
        ReadFile(h, hdr, 12, &got, (void*)0);
        if (got != 12 || hdr[0] != 'V' || hdr[1] != 'C' || hdr[2] != 'N' || hdr[3] != 'G') {
            log_str("[cn] glyphs.bin bad magic\r\n");
            CloseHandle(h);
            return;
        }
        g_gl_cell = *(u32*)(hdr + 4);
        g_gl_n = *(u32*)(hdr + 8);
        if (g_gl_cell != CN_CELL || g_gl_n == 0 || g_gl_n > 8000) {
            log_str("[cn] glyphs.bin bad header\r\n");
            CloseHandle(h);
            return;
        }
        bytes = g_gl_n * (4 + CN_CELL * CN_CELL);
    }
    g_gl = (u8*)VirtualAlloc((void*)0, bytes, 0x3000, 0x04);
    if (!g_gl) { CloseHandle(h); return; }
    ReadFile(h, g_gl, bytes, &got, (void*)0);
    CloseHandle(h);
    if (got != bytes) { log_str("[cn] glyphs.bin short read\r\n"); g_gl = 0; return; }

    cn_index_glyphs();
    g_atlas_cpu = (u8*)VirtualAlloc((void*)0, 512 * 512 * 4, 0x3000, 0x04);
    if (g_atlas_cpu) g_atlas_cpu_ok = 1;

    {
        char line[160];
        vcn_strcpy(line, "[cn] glyphs=");
        app_dec(line + vcn_strlen(line), g_gl_n);
        vcn_strcat(line, " cell=");
        app_dec(line + vcn_strlen(line), g_gl_cell);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
}

static int cn_atlas_ready(void) { return g_gl != 0; }

/* Exact signature of the real font atlas, sampled from a runtime dump:
 * pixel index -> alpha.  Heuristics ("white RGB with alpha") also match white
 * smoke/light textures and writing glyphs into one of those crashed the engine. */
static const u32 g_sig_idx[8] = { 3525, 19016, 53646, 77246, 98046, 126373, 147734, 186381 };
static const u8  g_sig_a[8]   = { 214, 239, 240, 255, 255, 255, 255, 235 };

static int cn_atlas_matches(const u8* data) {
    u32 i;
    if (!g_gl || !data) return 0;
    for (i = 0; i < 8; i++) {
        const u8* p = data + g_sig_idx[i] * 4;
        if (p[0] != 255 || p[1] != 255 || p[2] != 255) return 0;
        if (p[3] != g_sig_a[i]) return 0;
    }
    return 1;
}

static void cn_atlas_capture(const u8* data) {
    u32 i;
    if (!g_atlas_cpu_ok || !data) return;
    for (i = 0; i < 512 * 512 * 4; i++) g_atlas_cpu[i] = data[i];
}

/* Test path: bake the 64 most frequent glyphs straight into the atlas init data,
 * before the engine creates the texture.  No d3d11 call is made at runtime, so
 * this cannot crash -- it only proves that the substitution and the slot
 * geometry are right. */
#include "cn_top64.h"

static void cn_atlas_fill(u8* data) {
    u32 i, r, c;
    if (!data || !g_gl) return;
    cn_atlas_capture(data);
    /* slots 0..62 carry the most frequent characters; slot 63 stays blank and
     * is used for every character we cannot draw yet, so missing text is simply
     * invisible instead of showing a wrong glyph or a tofu box. */
    for (i = 0; i < CN_MAXCP; i++) {
        u32 x = (i % CN_COLS) * CN_CELL;
        u32 y = CN_Y0 + (i / CN_COLS) * CN_CELL;
        u32 off = (i < CN_MAXCP - 1) ? cn_glyph_off(CN_TOP64[i]) : 0;
        const u8* src = off ? (g_gl + off) : (const u8*)0;
        for (r = 0; r < CN_CELL; r++) {
            for (c = 0; c < CN_CELL; c++) {
                u8* px = data + (((y + r) * 512) + (x + c)) * 4;
                px[0] = 255; px[1] = 255; px[2] = 255;
                px[3] = src ? src[r * CN_CELL + c] : 0;
            }
        }
        g_slot_cp[i] = (i < CN_MAXCP - 1) ? CN_TOP64[i] : 0;
    }
    {
        char line[120];
        vcn_strcpy(line, "[cn] atlas baked with ");
        app_dec(line + vcn_strlen(line), CN_MAXCP - 1);
        vcn_strcat(line, " glyphs\r\n");
        log_str(line);
    }
}

/* ---------- slot allocator ---------- */

static u32 cn_slot_for(u32 cp) {
    u32 i;

    /* only the baked set is drawable right now; anything else goes to the blank
     * slot so the text does not turn into tofu boxes or wrong glyphs */
    for (i = 0; i < CN_MAXCP; i++)
        if (g_slot_cp[i] == cp && cp != 0) return 0xC0 + i;
    return 0xC0 + (CN_MAXCP - 1);
}

static void font_patch_instance(u32 arr, u32 index) {
    u32 k, i, done = 0, skipped = 0;
    char line[200];

    for (k = 0; k + 1 < 256; k++) {
        u32 rec = arr + k * FONT_REC_BYTES;
        u32 cp, nextcp;
        float* f;
        if (IsBadReadPtr((void*)(unsigned long)rec, FONT_REC_BYTES * 2)) break;
        cp = *(u32*)(unsigned long)rec;
        nextcp = *(u32*)(unsigned long)(rec + FONT_REC_BYTES);
        if (cp < 0xC0 || cp > 0xFF) continue;
        if (nextcp <= cp) { skipped++; continue; }
        f = (float*)(unsigned long)(rec + 4);
        if (IsBadReadPtr(f, 32)) { skipped++; continue; }
        if (!(f[2] > 0.0f && f[2] <= 128.0f) || !(f[3] > 0.0f && f[3] <= 128.0f)) {
            skipped++;
            continue;
        }
        i = cp - 0xC0;
        f[0] = (float)((i % CN_COLS) * CN_CELL);
        f[1] = (float)(CN_Y0 + (i / CN_COLS) * CN_CELL);
        f[2] = (float)CN_CELL;
        f[3] = (float)CN_CELL;
        f[4] = 0.0f;
        f[5] = 0.0f;
        f[6] = (float)CN_CELL;
        f[7] = 0.0f;
        done++;
    }
    vcn_strcpy(line, "[font] instance ");
    app_dec(line + vcn_strlen(line), index);
    vcn_strcat(line, " slots=");
    app_dec(line + vcn_strlen(line), done);
    vcn_strcat(line, " skipped=");
    app_dec(line + vcn_strlen(line), skipped);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

static void font_substitute(void) {
    u32 esp = g_font_esp;
    u32 cur, slot;
    char line[200];

    if (!esp || IsBadReadPtr((void*)(unsigned long)esp, 12)) return;
    cur = *(u32*)(unsigned long)(esp + 8);

    /* diagnosis: what reaches Font::place at all? */
    if (g_font_calls <= 16) {
        vcn_strcpy(line, "[arg] #");
        app_dec(line + vcn_strlen(line), g_font_calls);
        vcn_strcat(line, " arg2=");
        put_hex8(line + vcn_strlen(line), cur);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }

    if (cur < 0x2E80) return;

    slot = cn_slot_for(cur);
    if (!slot) {
        if (g_font_subs < 200) {
            vcn_strcpy(line, "[font] missing glyph U+");
            put_hex8(line + vcn_strlen(line), cur);
            vcn_strcat(line, "\r\n");
            log_str(line);
        }
        g_font_subs++;
        return;
    }
    *(u32*)(unsigned long)(esp + 8) = slot;
    g_font_subs++;
    if (g_font_subs <= 8) {
        vcn_strcpy(line, "[font] sub U+");
        put_hex8(line + vcn_strlen(line), cur);
        vcn_strcat(line, " -> U+");
        put_hex8(line + vcn_strlen(line), slot);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
}

static u32 g_patched_arr[64];
static u32 g_patched_n;

static void font_apply_to(u32 obj, u32 index) {
    u32 arr = font_find_array(obj);
    if (!arr) return;
    font_patch_instance(arr, index);
}

static void font_c_hook(void) {
    u32 obj = g_font_this;
    u32 arr, i;

    g_font_calls++;
    font_substitute();
    if (!obj) return;

    arr = font_find_array(obj);
    if (!arr) return;
    for (i = 0; i < g_patched_n; i++)
        if (g_patched_arr[i] == arr) return;
    if (g_patched_n >= 64) return;
    g_patched_arr[g_patched_n] = arr;
    font_apply_to(obj, g_patched_n);
    g_patched_n++;
}
