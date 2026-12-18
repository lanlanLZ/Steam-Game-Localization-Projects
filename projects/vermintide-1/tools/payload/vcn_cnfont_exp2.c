/* vcn_cnfont.c -- Chinese glyphs by extending the font atlas downwards.
 *
 * What the measurements established:
 *   - glyph records hold TEXEL coordinates: u/v origin, w/h size, ox/oy bearing,
 *     adv advance (e.g. 'A' = u357 v204 w29 h34 ox-4 oy-2 adv20 in 512x512);
 *   - the Font object stores the atlas size as floats at [obj]+12 (width) and
 *     [obj]+16 (height), and the renderer divides texel coordinates by those.
 *
 * So the atlas can grow downwards without changing the on-screen text size: the
 * width stays 512 (so u/512 is unchanged) and only the height grows.  The
 * earlier failures happened because the texture was resized while +16 still said
 * 512, so every glyph sampled ten times too far down.
 *
 * Layout of the new atlas, 512 x 5760:
 *   rows    0..511   the original atlas, untouched (Latin, digits, punctuation)
 *   row 512..        our glyphs, 16 columns x 32px cells, 164 rows = 2,624 cells
 *
 * All 2,615 characters are baked into the texture at creation time, so no
 * runtime texture update is ever needed.  At draw time a CJK codepoint is
 * assigned one of 64 scratch codepoints (0xC0..0xFF); that codepoint's glyph
 * record is repointed at the character's cell and the argument passed to
 * Font::place is swapped.  Vertices are emitted per call, so a scratch slot can
 * be recycled immediately.
 *
 * Log: binaries\d3d11.log
 */
#include "win32_min.h"

__declspec(dllimport) int   STD VirtualProtect(void*, unsigned long, unsigned long, unsigned long*);
__declspec(dllimport) void* STD VirtualAlloc(void*, unsigned long, unsigned long, unsigned long);
__declspec(dllimport) int   STD VirtualFree(void*, unsigned long, unsigned long);
__declspec(dllimport) int   STD IsBadReadPtr(const void*, unsigned int);
__declspec(dllimport) int   STD FlushInstructionCache(HANDLE, const void*, unsigned long);
__declspec(dllimport) int   STD ReadFile(HANDLE, void*, unsigned long, unsigned long*, void*);

#define FONT_PLACE_RVA  0x244500u
#define FONT_PLACE_LEN  6
#define FONT_REC_BYTES  36

#define CN_CELL     32
#define CN_COLS     16
#define CN_Y0       512
#define CN_ATLAS_W  512
#define CN_ATLAS_H  8192
#define CN_SLOTS    64
#define CN_SCRATCH  0xC0
#define CN_HASH     8192

static u32    g_inst;
static HANDLE g_log = INVALID_HANDLE_VALUE;
static u32    g_font_this;
static u32    g_font_esp;
static u32    g_calls;
static u32    g_subs;
static u32    g_missing;

/* glyph library: cp -> cell index */
typedef struct { u32 cp; u32 cell; } CN_MAP;
static u8*    g_gl;
static u32    g_gl_n;
static u32    g_gl_cell;
static CN_MAP g_map[CN_HASH];
static u8     g_map_used[CN_HASH];

/* per font object state */
static u32 g_obj[8];
static u32 g_obj_arr[8];
static u32 g_obj_ours[8];
static u32 g_obj_n;
static u32 g_dim_logged;

/* Scratch slot table.
 *
 * Slots are assigned permanently and never recycled: the engine builds a static
 * label's vertex buffer once and keeps it, so re-pointing a slot that an old
 * mesh still refers to makes that label change its glyphs later ("PLAY" showing
 * "师塔").  With only 64 scratch codepoints this cannot cover 2,615 characters,
 * which is exactly why the durable fix is to give the font real CJK glyph
 * records instead of substituting codepoints. */
static u32 g_slot_cp[CN_SLOTS];
static u32 g_slot_rec[CN_SLOTS];
static u32 g_slot_used;
static u32 g_rec_scanned;

/* ---------- logging ---------- */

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

/* ---------- glyph library ---------- */

static u32 cn_hash(u32 cp) { return (cp * 2654435761u) & (CN_HASH - 1); }

static u32 cn_cell_of(u32 cp) {
    u32 h = cn_hash(cp);
    while (g_map_used[h]) {
        if (g_map[h].cp == cp) return g_map[h].cell;
        h = (h + 1) & (CN_HASH - 1);
    }
    return 0xFFFFFFFFu;
}

static void cn_index(void) {
    u32 i;
    for (i = 0; i < g_gl_n; i++) {
        u32 cp = *(u32*)(unsigned long)(g_gl + i * (4 + CN_CELL * CN_CELL));
        u32 h = cn_hash(cp);
        while (g_map_used[h]) h = (h + 1) & (CN_HASH - 1);
        g_map_used[h] = 1;
        g_map[h].cp = cp;
        g_map[h].cell = i;
    }
}

static void cn_load(void) {
    char path[520];
    HANDLE h;
    DWORD n, got = 0;
    u32 bytes;
    u8 hdr[12];

    if (g_gl) return;
    n = GetModuleFileNameA((HMODULE)(unsigned long)g_inst, path, 500);
    if (!n) { log_str("[cn] no module path\r\n"); return; }
    while (n > 0 && path[n - 1] != '\\') n--;
    path[n] = 0;
    vcn_strcat(path, "glyphs.bin");
    h = CreateFileA(path, (DWORD)0x80000000, FILE_SHARE_READ | FILE_SHARE_WRITE,
                    (void*)0, 3, FILE_ATTRIBUTE_NORMAL, (void*)0);
    if (h == INVALID_HANDLE_VALUE) { log_str("[cn] glyphs.bin missing\r\n"); return; }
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
    g_gl = (u8*)VirtualAlloc((void*)0, bytes, 0x3000, 0x04);
    if (!g_gl) { CloseHandle(h); return; }
    ReadFile(h, g_gl, bytes, &got, (void*)0);
    CloseHandle(h);
    if (got != bytes) { log_str("[cn] glyphs.bin short read\r\n"); g_gl = 0; return; }
    cn_index();
    {
        char line[160];
        char* p = ap(line, "[cn] glyphs=");
        p = app_dec(p, g_gl_n);
        p = ap(p, " cell=");
        p = app_dec(p, g_gl_cell);
        ap(p, "\r\n");
        log_str(line);
    }
}

/* ---------- atlas ---------- */

static const u32 g_sig_idx[8] =
    { 3525, 19016, 53646, 77246, 98046, 126373, 147734, 186381 };
static const u8 g_sig_a[8] = { 214, 239, 240, 255, 255, 255, 255, 235 };

static int atlas_matches(const u8* d) {
    u32 i;
    for (i = 0; i < 8; i++) {
        const u8* p = d + g_sig_idx[i] * 4;
        if (p[0] != 255 || p[1] != 255 || p[2] != 255) return 0;
        if (p[3] != g_sig_a[i]) return 0;
    }
    return 1;
}

static void down2(const u8* src, u32 sw, u32 sh, u8* dst, u32 dw, u32 dh) {
    u32 x, y, c;
    for (y = 0; y < dh; y++) {
        for (x = 0; x < dw; x++) {
            u32 sx = x * 2, sy = y * 2;
            const u8* p00 = src + (sy * sw + sx) * 4;
            const u8* p01 = p00 + 4;
            const u8* p10 = src + ((sy + 1) * sw + sx) * 4;
            const u8* p11 = p10 + 4;
            u8* d = dst + (y * dw + x) * 4;
            for (c = 0; c < 4; c++)
                d[c] = (u8)((p00[c] + p01[c] + p10[c] + p11[c] + 2) >> 2);
        }
    }
}

static u32 cell_x(u32 cell) { return (cell % CN_COLS) * CN_CELL; }
static u32 cell_y(u32 cell) { return CN_Y0 + (cell / CN_COLS) * CN_CELL; }

/* paint one glyph into the atlas buffer */
static void paint_cell(u8* buf, u32 cell, u32 cp) {
    u32 cul = cn_cell_of(cp);
    u32 x, y, r, c;
    const u8* src;
    if (cul == 0xFFFFFFFFu || cul >= g_gl_n) return;
    src = g_gl + cul * (4 + CN_CELL * CN_CELL) + 4;
    x = cell_x(cell);
    y = cell_y(cell);
    for (r = 0; r < CN_CELL; r++) {
        for (c = 0; c < CN_CELL; c++) {
            u8* px = buf + (((y + r) * CN_ATLAS_W) + (x + c)) * 4;
            px[0] = 255; px[1] = 255; px[2] = 255;
            px[3] = src[r * CN_CELL + c];
        }
    }
}

/* ---------- d3d11 shapes ---------- */

typedef struct {
    u32 Width, Height, MipLevels, ArraySize, Format;
    u32 SampleCount, SampleQuality;
    u32 Usage, BindFlags, CPUAccessFlags, MiscFlags;
} TEX2D_DESC;

typedef struct { const void* pSysMem; u32 SysMemPitch; u32 SysMemSlicePitch; } SUBRES;

typedef long (STD* PFN_CD)(void*, UINT, void*, UINT, const UINT*, UINT, UINT,
                           void**, UINT*, void**);
typedef long (STD* PFN_CTD2)(void*, const TEX2D_DESC*, const SUBRES*, void**);

static void* g_real;
static void* g_pfn_create_device;
static void* g_orig_ctd;
static u32   g_built;
static u32   g_tex_logged;

static HRESULT STD hook_ctd(void* self, const TEX2D_DESC* desc,
                            const SUBRES* init, void** out) {
    /* record only font-atlas-shaped textures: the earlier "log the first N big
     * textures" filter was filled up by level art before any font appeared */
    if (desc && init && init[0].pSysMem && g_tex_logged < 12
            && ((desc->Width == 512 && (desc->Height == 512 || desc->Height == 256))
                || (desc->Width == 256 && desc->Height == 256)
                || (desc->Width == 1024 && desc->Height == 2048))) {
        char line[220];
        char* p = ap(line, "[tex] ");
        p = app_dec(p, desc->Width);
        p = ap(p, "x");
        p = app_dec(p, desc->Height);
        p = ap(p, " fmt=");
        p = app_dec(p, desc->Format);
        p = ap(p, " mips=");
        p = app_dec(p, desc->MipLevels);
        ap(p, "\r\n");
        log_str(line);
        g_tex_logged++;
    }
    if (desc && desc->Width == CN_ATLAS_W && desc->Height == CN_ATLAS_W
            && desc->Format == 27 && desc->MipLevels == 10
            && init && init[0].pSysMem) {
        u32 levels = desc->MipLevels ? desc->MipLevels : 1u;
        u32 total = 0, w = CN_ATLAS_W, h = CN_ATLAS_H, i, r, off;
        u32 cells = g_gl ? g_gl_n : 0;
        u8* chain;
        SUBRES* sub;
        char line[220];
        char* p;

        p = ap(line, "[cn] atlas match, glyphs=");
        p = app_dec(p, cells);
        p = ap(p, " levels=");
        p = app_dec(p, levels);
        ap(p, "\r\n");
        log_str(line);

        for (i = 0; i < levels; i++) {
            total += w * h * 4;
            w = w > 1 ? (w >> 1) : 1;
            h = h > 1 ? (h >> 1) : 1;
        }
        chain = (u8*)VirtualAlloc((void*)0, total, 0x3000, 0x04);
        sub = (SUBRES*)VirtualAlloc((void*)0, levels * sizeof(SUBRES) + 64, 0x3000, 0x04);
        if (chain && sub) {
            TEX2D_DESC d2;
            HRESULT hr;
            const u8* src = (const u8*)init[0].pSysMem;

            for (i = 0; i < total; i++) chain[i] = 0;
            /* original atlas rows verbatim */
            for (r = 0; r < CN_ATLAS_W; r++) {
                const u8* s = src + r * CN_ATLAS_W * 4;
                u8* d = chain + r * CN_ATLAS_W * 4;
                for (i = 0; i < CN_ATLAS_W * 4; i++) d[i] = s[i];
            }
            /* our glyphs below it */
            for (i = 0; i < cells; i++) {
                u32 cp = *(u32*)(unsigned long)(g_gl + i * (4 + CN_CELL * CN_CELL));
                paint_cell(chain, i, cp);
            }

            off = 0; w = CN_ATLAS_W; h = CN_ATLAS_H;
            for (i = 0; i < levels; i++) {
                u32 nw = w > 1 ? (w >> 1) : 1;
                u32 nh = h > 1 ? (h >> 1) : 1;
                sub[i].pSysMem = chain + off;
                sub[i].SysMemPitch = w * 4;
                sub[i].SysMemSlicePitch = 0;
                if (i + 1 < levels) down2(chain + off, w, h, chain + off + w * h * 4, nw, nh);
                off += w * h * 4;
                w = nw; h = nh;
            }

            d2.Width = CN_ATLAS_W;
            d2.Height = CN_ATLAS_H;
            d2.MipLevels = levels;
            d2.ArraySize = desc->ArraySize;
            d2.Format = desc->Format;
            d2.SampleCount = 1;
            d2.SampleQuality = 0;
            d2.Usage = desc->Usage;
            d2.BindFlags = desc->BindFlags;
            d2.CPUAccessFlags = 0;
            d2.MiscFlags = desc->MiscFlags;

            hr = ((PFN_CTD2)g_orig_ctd)(self, &d2, sub, out);
            p = ap(line, "[cn] tall atlas hr=");
            p = app_dec(p, (u32)hr);
            p = ap(p, " h=");
            p = app_dec(p, CN_ATLAS_H);
            ap(p, "\r\n");
            log_str(line);
            VirtualFree(chain, 0, 0x8000);
            VirtualFree(sub, 0, 0x8000);
            if ((u32)hr <= 0x7FFFFFFFu && out && *out) {
                return hr;
            }
        } else {
            log_str("[cn] atlas alloc failed\r\n");
            if (chain) VirtualFree(chain, 0, 0x8000);
            if (sub) VirtualFree(sub, 0, 0x8000);
        }
    }
    return ((PFN_CTD2)g_orig_ctd)(self, desc, init, out);
}

/* ---------- font object ---------- */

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

static u32 obj_slot_index(u32 obj) {
    u32 i;
    for (i = 0; i < g_obj_n; i++) if (g_obj[i] == obj) return i;
    return 0xFFFFFFFFu;
}

/* Only the font that samples OUR atlas may have its height changed: another
 * font may still be 512x512, and dividing its texels by 5760 would scramble it.
 * The atlas content was copied verbatim, so 'A' (u357 v204 w29 h34) is an exact
 * fingerprint of the font we replaced. */
static int uses_our_atlas(u32 arr) {
    u32 rec = arr + (65 - 32) * FONT_REC_BYTES;
    float* f;
    if (IsBadReadPtr((void*)(unsigned long)rec, FONT_REC_BYTES)) return 0;
    if (*(u32*)(unsigned long)rec != 65) return 0;
    f = (float*)(unsigned long)(rec + 4);
    return f[0] == 357.0f && f[1] == 204.0f && f[2] == 29.0f && f[3] == 34.0f;
}

/* set [obj]+16 to the new atlas height so v/height samples the right row */
static void patch_height(u32 base) {
    float* hp = (float*)(unsigned long)(base + 16);
    unsigned long old = 0;
    if (IsBadReadPtr(hp, 4)) return;
    VirtualProtect(hp, 4, 0x04, &old);
    *hp = (float)CN_ATLAS_H;
    VirtualProtect(hp, 4, old, &old);
}

/* The runtime glyph array is a cache of the characters used so far, not a dense
 * table indexed by codepoint, so a scratch record has to be found by scanning. */
static u32 rec_for_cp(u32 arr, u32 cp) {
    u32 k;
    for (k = 0; k < 600; k++) {
        u32 rec = arr + k * FONT_REC_BYTES;
        u32 v;
        if (IsBadReadPtr((void*)(unsigned long)rec, FONT_REC_BYTES)) return 0;
        v = *(u32*)(unsigned long)rec;
        if (v == cp) return rec;
        if (v > 0x10FFFFu) return 0;          /* ran past the end of the array */
    }
    return 0;
}

/* give cp a scratch slot, repoint that slot's glyph record at cp's cell */
static u32 slot_for(u32 arr, u32 cp) {
    u32 i, cell, slot, rec;
    float* f;
    char line[220];
    char* p;

    cell = cn_cell_of(cp);
    if (cell == 0xFFFFFFFFu) {
        g_missing++;
        return 0;
    }
    for (i = 0; i < g_slot_used; i++) {
        if (g_slot_cp[i] == cp) {
            slot = i;
            goto have;
        }
    }
    if (g_slot_used >= CN_SLOTS) return 0;    /* pool exhausted: draw nothing */
    slot = g_slot_used++;
    g_slot_cp[slot] = cp;
    g_slot_rec[slot] = 0;                     /* needs resolving */

have:
    rec = g_slot_rec[slot];
    if (!rec) {
        rec = rec_for_cp(arr, CN_SCRATCH + slot);
        g_rec_scanned++;
        if (g_rec_scanned <= 8) {
            p = ap(line, "[cn] scratch cp=");
            p = app_dec(p, CN_SCRATCH + slot);
            p = ap(p, rec ? " found at " : " NOT FOUND in arr ");
            p = put_hex(p, rec);
            ap(p, "\r\n");
            log_str(line);
        }
        if (!rec) return 0;
        g_slot_rec[slot] = rec;
    }
    if (IsBadReadPtr((void*)(unsigned long)(rec + 4), 32)) return 0;
    f = (float*)(unsigned long)(rec + 4);
    f[0] = (float)cell_x(cell);
    f[1] = (float)cell_y(cell);
    f[2] = (float)CN_CELL;
    f[3] = (float)CN_CELL;
    f[4] = 0.0f;
    f[5] = 0.0f;
    f[6] = (float)CN_CELL;
    f[7] = 0.0f;

    g_subs++;
    if (g_subs <= 8) {
        p = ap(line, "[cn] slot ");
        p = app_dec(p, slot);
        p = ap(p, " cp=");
        p = app_dec(p, cp);
        p = ap(p, " cell=");
        p = app_dec(p, cell);
        ap(p, "\r\n");
        log_str(line);
    }
    return CN_SCRATCH + slot;
}

/* Determine how the glyph table is stored: an inline array cannot grow, while
 * vector-like storage (pointer + size + capacity) can.  Dump the header dwords,
 * the record count, and whatever follows the last record. */
static void dump_layout(u32 base, u32 arr) {
    char line[420];
    char* p;
    u32 i, k, last = 0;
    u32 after[8];

    p = ap(line, "[layout] base=");
    p = put_hex(p, base);
    p = ap(p, " arr=");
    p = put_hex(p, arr);
    p = ap(p, " delta=");
    p = app_dec(p, arr - base);
    ap(p, "\r\n");
    log_str(line);

    for (i = 0; i < 0x40; i += 4) {
        u32 v;
        if (IsBadReadPtr((void*)(unsigned long)(base + i), 4)) break;
        v = *(u32*)(unsigned long)(base + i);
        p = ap(line, "[hdr] +");
        p = app_dec(p, i);
        p = ap(p, " = ");
        p = put_hex(p, v);
        ap(p, "\r\n");
        log_str(line);
    }

    for (k = 0; k < 4000; k++) {
        u32 rec = arr + k * FONT_REC_BYTES;
        u32 cp;
        if (IsBadReadPtr((void*)(unsigned long)rec, FONT_REC_BYTES)) break;
        cp = *(u32*)(unsigned long)rec;
        if (cp > 0x10FFFFu) break;
        last = k;
    }
    p = ap(line, "[layout] records=");
    p = app_dec(p, last + 1);
    p = ap(p, " arraybytes=");
    p = app_dec(p, (last + 1) * FONT_REC_BYTES);
    ap(p, "\r\n");
    log_str(line);

    for (i = 0; i < 8; i++) {
        u32 addr = arr + (last + 1) * FONT_REC_BYTES + i * 4;
        if (IsBadReadPtr((void*)(unsigned long)addr, 4)) break;
        after[i] = *(u32*)(unsigned long)addr;
        p = ap(line, "[after] +");
        p = app_dec(p, i * 4);
        p = ap(p, " = ");
        p = put_hex(p, after[i]);
        ap(p, "\r\n");
        log_str(line);
    }
}

/* Replace the font's glyph table with an expanded copy that also carries every
 * CJK character, so the engine can look Chinese up natively: no scratch
 * codepoints, no substitution, nothing to invalidate a cached mesh.
 *
 * Layout measured at runtime:
 *   +0x0C width (float)      +0x10 height (float)   +0x14 glyph count (u32)
 *   +0x41 first glyph record, 36 bytes each, sorted by codepoint
 * The table is inline, so the whole object is copied into a larger block with
 * the original records first (codepoints 32..255) and the CJK records appended
 * (all above 0x2E80, so the array stays sorted), then the instance pointer is
 * repointed at the copy. */
#define MAX_FONTS 8
static u32 g_src[MAX_FONTS];             /* original font data blocks */
static u32 g_exp[MAX_FONTS];             /* our expanded replacements */
static u32 g_fonts;

static int find_font(u32 base) {
    u32 i;
    for (i = 0; i < g_fonts; i++)
        if (g_src[i] == base || g_exp[i] == base) return (int)i;
    return -1;
}
static u32 g_repatch;                   /* how often the engine handed us the old one */
static u32 g_new_obj[8];

static u32 expand_font(u32 obj) {
    u32 base, arr, count, hdr, i, n, total, size;
    u32* d;
    u8* blk;
    char line[260];
    char* p;

    if (!obj || IsBadReadPtr((void*)(unsigned long)obj, 8)) return 0;
    base = *(u32*)(unsigned long)obj;
    if (!base || IsBadReadPtr((void*)(unsigned long)base, 0x44)) return 0;
    d = (u32*)(unsigned long)base;
    count = d[5];                         /* +0x14 */
    if (count < 32 || count > 2000) {
        p = ap(line, "[cn] odd glyph count ");
        p = app_dec(p, count);
        ap(p, "\r\n");
        log_str(line);
        return 0;
    }
    /* E5 measured the runtime array at base+0x41, not +0x40.  Use the same
     * scan the slot path uses, so a future layout change does not silently
     * shift every record by one byte again. */
    arr = find_array(obj);
    if (!arr) arr = base + 0x41;
    if (arr < base || arr - base > 0x80) {
        log_str("[cn] unexpected glyph array offset\r\n");
        return 0;
    }
    hdr = arr - base;
    if (IsBadReadPtr((void*)(unsigned long)arr, count * FONT_REC_BYTES)) return 0;

    n = g_gl ? g_gl_n : 0;
    if (!n) return 0;
    total = count + n;
    size = hdr + total * FONT_REC_BYTES + 4096;
    blk = (u8*)VirtualAlloc((void*)0, size, 0x3000, 0x04);
    if (!blk) { log_str("[cn] expand alloc failed\r\n"); return 0; }

    for (i = 0; i < size; i++) blk[i] = 0;
    for (i = 0; i < hdr; i++) blk[i] = *(u8*)(unsigned long)(base + i);

    /* original records verbatim */
    for (i = 0; i < count * FONT_REC_BYTES; i++)
        blk[hdr + i] = *(u8*)(unsigned long)(arr + i);

    /* our glyphs, sorted by codepoint already (the library is built sorted) */
    for (i = 0; i < n; i++) {
        u32 off = hdr + (count + i) * FONT_REC_BYTES;
        u32 cp = *(u32*)(unsigned long)(g_gl + i * (4 + CN_CELL * CN_CELL));
        const u8* src = g_gl + i * (4 + CN_CELL * CN_CELL) + 4;
        float* f = (float*)(unsigned long)(blk + off + 4);
        (void)src;
        *(u32*)(unsigned long)(blk + off) = cp;
        f[0] = (float)cell_x(i);
        f[1] = (float)cell_y(i);
        f[2] = (float)CN_CELL;
        f[3] = (float)CN_CELL;
        f[4] = 0.0f;
        f[5] = 0.0f;
        f[6] = (float)CN_CELL;
        f[7] = 0.0f;
    }

    /* header: new height and count */
    *(u32*)(unsigned long)(blk + 16) = 0x46000000u;   /* 8192.0f */
    *(u32*)(unsigned long)(blk + 20) = total;

    {
        u32 old4 = *(u32*)(unsigned long)(obj + 4);
        *(u32*)(unsigned long)obj = (u32)(unsigned long)blk;
        if (old4 == base + 0x1C) {
            *(u32*)(unsigned long)(obj + 4) = (u32)(unsigned long)blk + 0x1C;
            log_str("[cn] obj+4 repointed to +0x1C\r\n");
        } else {
            p = ap(line, "[cn] obj+4 not base+0x1C: ");
            p = put_hex(p, old4);
            ap(p, "\r\n");
            log_str(line);
        }
    }

    p = ap(line, "[cn] font expanded: ");
    p = app_dec(p, count);
    p = ap(p, " + ");
    p = app_dec(p, n);
    p = ap(p, " = ");
    p = app_dec(p, total);
    p = ap(p, " records, hdr=");
    p = app_dec(p, hdr);
    p = ap(p, " at ");
    p = put_hex(p, (u32)(unsigned long)blk);
    ap(p, "\r\n");
    log_str(line);
    return (u32)(unsigned long)blk;
}

static void font_hook(void) {
    u32 obj = g_font_this;
    u32 base;
    int idx;

    g_calls++;
    if (!obj || IsBadReadPtr((void*)(unsigned long)obj, 8)) return;
    base = *(u32*)(unsigned long)obj;
    if (!base) return;

    /* Put back every expanded font the engine re-reads from its resource
     * manager.  There is more than one 512-wide font (gw_body_32, gw_head_32,
     * ...), so a single global replacement was not enough. */
    idx = find_font(base);
    if (idx >= 0) {
        *(u32*)(unsigned long)obj = g_exp[idx];
        if (*(u32*)(unsigned long)(obj + 4) == g_src[idx] + 0x1C)
            *(u32*)(unsigned long)(obj + 4) = g_exp[idx] + 0x1C;
        g_repatch++;
        return;
    }
    if (g_fonts >= MAX_FONTS) return;
    if (IsBadReadPtr((void*)(unsigned long)base, 0x44)) return;
    /* +0x0C holds the atlas width: 512 identifies the fonts whose 512x512
     * atlases we replace with 512xH versions. */
    if (*(u32*)(unsigned long)(base + 12) != 0x44000000u) return;
    if (!g_gl) return;
    {
        u32 exp = expand_font(obj);
        if (exp) {
            g_src[g_fonts] = base;
            g_exp[g_fonts] = exp;
            g_fonts++;
        }
    }
}

static u32 build_stub(u32 back) {
    u8* s;
    u32 self, rel;

    s = (u8*)VirtualAlloc((void*)0, 0x1000, 0x3000, 0x40);
    if (!s) return 0;
    self = (u32)(unsigned long)s;
    s[0] = 0x89; s[1] = 0x0D;
    *(u32*)(s + 2) = (u32)(unsigned long)&g_font_this;
    s[6] = 0x89; s[7] = 0x25;
    *(u32*)(s + 8) = (u32)(unsigned long)&g_font_esp;
    s[12] = 0x60;
    s[13] = 0xE8;
    rel = (u32)(unsigned long)&font_hook - (self + 13 + 5);
    *(u32*)(s + 14) = rel;
    s[18] = 0x61;
    s[19] = 0x55;
    s[20] = 0x8B; s[21] = 0xEC;
    s[22] = 0x83; s[23] = 0xEC; s[24] = 0x14;
    s[25] = 0xE9;
    rel = back - (self + 25 + 5);
    *(u32*)(s + 26) = rel;

    FlushInstructionCache(GetCurrentProcess(), s, 64);
    return self;
}

static void install_font_hook(void) {
    u32 base, old, stub;
    u8* p;

    base = (u32)(unsigned long)GetModuleHandleA((LPCSTR)0);
    if (!base) { log_str("[cn] no module base\r\n"); return; }
    p = (u8*)(unsigned long)(base + FONT_PLACE_RVA);
    if (IsBadReadPtr(p, 8)) { log_str("[cn] font target unreadable\r\n"); return; }
    if (!(p[0] == 0x55 && p[1] == 0x8B && p[2] == 0xEC && p[3] == 0x83 && p[4] == 0xEC)) {
        log_str("[cn] unexpected Font::place prologue\r\n");
        return;
    }
    stub = build_stub(base + FONT_PLACE_RVA + FONT_PLACE_LEN);
    if (!stub) { log_str("[cn] stub alloc failed\r\n"); return; }
    if (!VirtualProtect(p, FONT_PLACE_LEN, 0x40, &old)) return;
    p[0] = 0xE9;
    *(u32*)(p + 1) = stub - (base + FONT_PLACE_RVA + 5);
    p[5] = 0x90;
    VirtualProtect(p, FONT_PLACE_LEN, old, &old);
    FlushInstructionCache(GetCurrentProcess(), p, FONT_PLACE_LEN);
    log_str("[cn] Font::place hooked\r\n");
}

/* ---------- d3d11 ---------- */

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
    HRESULT hr;
    log_str("[cn] D3D11CreateDevice\r\n");
    if (!load_real()) return (HRESULT)0x80004005L;
    hr = ((PFN_CD)g_pfn_create_device)(adapter, driver_type, software, flags,
                                       feature_levels, num_levels, sdk_version,
                                       device, feature_level, context);
    if ((u32)hr <= 0x7FFFFFFFu && device && *device && !g_orig_ctd) {
        void** vt = *(void***)*device;
        unsigned long old = 0;
        if (vt && vt[5]) {
            VirtualProtect(&vt[5], 4, 0x04, &old);
            g_orig_ctd = vt[5];
            vt[5] = (void*)hook_ctd;
            VirtualProtect(&vt[5], 4, old, &old);
            log_str("[cn] CreateTexture2D hooked\r\n");
        }
    }
    return hr;
}

int STD _dllstart(HINSTANCE inst, DWORD reason, void* reserved) {
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        g_inst = (u32)(unsigned long)inst;
        log_str("\r\n[cn] attached\r\n");
        cn_load();
        install_font_hook();
    }
    return 1;
}
