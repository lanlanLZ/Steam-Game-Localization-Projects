/* vcn_proxy.c - D3D11 proxy DLL for Warhammer: End Times - Vermintide
 *
 * Stage 3b: forward D3D11CreateDevice, then hook the device vtable so every
 * CreateTexture2D is logged, and dump the initial pixels of the bigger ones.
 * Purpose: find out where the UI's font atlas really comes from.
 *
 * Exports: D3D11CreateDevice (real name), vcn_probe (rundll32 smoke test)
 * Log:     <dll path without .dll>.log
 * Dumps:   <dll dir>\vcn_tex\<n>_<w>x<h>_f<fmt>.bin
 */
#include "win32_min.h"

static HINSTANCE g_inst;
static HMODULE   g_real;
static void*     g_pfn_create_device;
static HANDLE     g_log = INVALID_HANDLE_VALUE;

/* atlas texture pointers we noticed, so the SRV hook can flag their views */
static void* g_atlas_tex[16];
static u32   g_atlas_tex_n;

/* SRV -> texture, so a draw can be attributed to an atlas */
#define VCN_SRV_MAP 64
static void* g_srv_obj[VCN_SRV_MAP];
static void* g_srv_tex[VCN_SRV_MAP];
static u32   g_srv_n;

static void remember_srv(void* srv, void* tex) {
    if (!srv || g_srv_n >= VCN_SRV_MAP) return;
    g_srv_obj[g_srv_n] = srv;
    g_srv_tex[g_srv_n] = tex;
    g_srv_n++;
}

static void* srv_texture(void* srv) {
    u32 i;
    for (i = 0; i < g_srv_n; i++) {
        if (g_srv_obj[i] == srv) return g_srv_tex[i];
    }
    return (void*)0;
}

static void remember_buffer(void* obj, u32 bytes);
static void vcn_draw_init(void* ctx);

/* Chinese atlas support (implemented in vcn_font.c, used by the texture hook
 * above its include point) */
static int cn_atlas_ready(void);
static int cn_atlas_matches(const u8* data);
static void cn_atlas_capture(const u8* data);
static void cn_atlas_fill(u8* data);
static void cn_note_atlas(void* tex);
static int cn_font_atlas_here;

/* the vertex-capture paths are compiled out for now (see the include block
 * below); keep a no-op so the device hook stays compilable */
static void remember_buffer_weak(void* obj, u32 bytes) {
    (void)obj; (void)bytes;
}

/* ---------- logging ---------- */
static HANDLE log_open(void) {
    if (g_log != INVALID_HANDLE_VALUE) return g_log;
    char path[520];
    DWORD n = GetModuleFileNameA(g_inst, path, 500);
    if (n == 0 || n >= 500) return INVALID_HANDLE_VALUE;
    if (vcn_iends_with(path, ".dll")) vcn_str_truncate(path, vcn_strlen(path) - 4);
    vcn_strcat(path, ".log");
    g_log = CreateFileA(path, FILE_APPEND_DATA, FILE_SHARE_READ | FILE_SHARE_WRITE,
                        (void*)0, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, (void*)0);
    return g_log;
}

static void log_str(const char* s) {
    HANDLE h = log_open();
    if (h == INVALID_HANDLE_VALUE) return;
    DWORD w = 0;
    WriteFile(h, s, (DWORD)vcn_strlen(s), &w, (void*)0);
}

/* append decimal to p, NUL terminate, return new end */
static char* app_dec(char* p, u32 v) {
    char tmp[12];
    int n = 0, i;
    if (v == 0) { *p++ = '0'; *p = 0; return p; }
    while (v > 0) { tmp[n++] = (char)('0' + (v % 10)); v /= 10; }
    for (i = n - 1; i >= 0; i--) *p++ = tmp[i];
    *p = 0;
    return p;
}

static char* app_key(char* p, const char* key, u32 v) {
    vcn_strcpy(p, key);
    return app_dec(p + vcn_strlen(key), v);
}

static char* put_hex8(char* p, u32 v) {
    const char* dg = "0123456789ABCDEF";
    int i;
    for (i = 0; i < 8; i++) p[i] = dg[(v >> ((7 - i) * 4)) & 0xF];
    p[8] = 0;
    return p + 8;
}

/* ---------- win32 bits on top of win32_min.h ---------- */
__declspec(dllimport) int   STD VirtualProtect(void*, unsigned long, unsigned long, unsigned long*);
__declspec(dllimport) int   STD CreateDirectoryA(const char*, void*);

#define PAGE_EXECUTE_READWRITE 0x40

/* ---------- caller backtrace (implemented in vcn_scan.c) ---------- */
static void init_backtrace(void);
static void log_backtrace(const char* tag, u32 w, u32 h, u32 fmt, u32 ra);
static void log_code_context(const char* tag, u32 ra);
typedef struct {
    UINT Width;
    UINT Height;
    UINT MipLevels;
    UINT ArraySize;
    UINT Format;
    UINT SampleCount;
    UINT SampleQuality;
    UINT Usage;
    UINT BindFlags;
    UINT CPUAccessFlags;
    UINT MiscFlags;
} TEX2D_DESC;

typedef struct {
    const void* pSysMem;
    UINT SysMemPitch;
    UINT SysMemSlicePitch;
} SUBRES;

typedef HRESULT (STD *PFN_CREATE_DEVICE)(
    void* adapter, UINT driver_type, void* software, UINT flags,
    const UINT* feature_levels, UINT num_levels, UINT sdk_version,
    void** device, UINT* feature_level, void** context);

typedef HRESULT (STD *PFN_CREATE_TEX2D)(
    void* self, const TEX2D_DESC* desc, const SUBRES* init, void** out);

typedef HRESULT (STD *PFN_CREATE_SRV)(
    void* self, void* resource, const void* desc, void** out);

/* D3D11_BUFFER_DESC: 6 x u32 = 24 bytes */
typedef struct {
    UINT ByteWidth;
    UINT Usage;
    UINT BindFlags;
    UINT CPUAccessFlags;
    UINT MiscFlags;
    UINT StructureByteStride;
} BUF_DESC;

typedef HRESULT (STD *PFN_CREATE_BUFFER)(
    void* self, const BUF_DESC* desc, const SUBRES* init, void** out);

static PFN_CREATE_SRV g_orig_srv;
static PFN_CREATE_BUFFER g_orig_cbuf;
static void* g_device;                 /* the real device, for staging buffers */
static void* g_context;                /* the immediate context, for texture updates */
static u32 g_buf_seen;
static u32 g_buf_dumped;

/* dump a buffer's initial contents next to the dll */
static void dump_buffer(const BUF_DESC* d, const void* data) {
    char path[560];
    char line[200];
    DWORD written = 0;
    HANDLE h;
    u32 n = GetModuleFileNameA(g_inst, path, 460);
    char* p;
    u32 bytes = d->ByteWidth;
    if (n == 0 || n >= 460) return;
    p = path + vcn_strlen(path);
    while (p > path && *p != '\\') p--;
    if (*p == '\\') *p = 0;
    vcn_strcat(path, "\\vcn_buf");
    CreateDirectoryA(path, (void*)0);
    vcn_strcat(path, "\\");
    p = path + vcn_strlen(path);
    p = app_dec(p, g_buf_dumped + 1);
    *p++ = '_'; *p = 0;
    p = app_dec(p, bytes);
    vcn_strcpy(p, ".bin");
    if (bytes > 64 * 1024) bytes = 64 * 1024;
    h = CreateFileA(path, 0x40000000, 0, (void*)0, 2, FILE_ATTRIBUTE_NORMAL, (void*)0);
    if (h == INVALID_HANDLE_VALUE) return;
    WriteFile(h, data, bytes, &written, (void*)0);
    CloseHandle(h);
    g_buf_dumped++;
    vcn_strcpy(line, "[buf] #");
    app_dec(line + vcn_strlen(line), g_buf_dumped);
    vcn_strcat(line, " bytes=");
    app_dec(line + vcn_strlen(line), d->ByteWidth);
    vcn_strcat(line, " usage=");
    app_dec(line + vcn_strlen(line), d->Usage);
    vcn_strcat(line, " bind=");
    app_dec(line + vcn_strlen(line), d->BindFlags);
    vcn_strcat(line, " stride=");
    app_dec(line + vcn_strlen(line), d->StructureByteStride);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

static HRESULT STD hook_CreateBuffer(void* self, const BUF_DESC* desc,
                                     const SUBRES* init, void** out) {
    HRESULT hr = g_orig_cbuf(self, desc, init, out);
    if (hr == 0 && out && *out && desc) {
        remember_buffer_weak(*out, desc->ByteWidth);
    }
    if (hr == 0 && desc && g_buf_seen < 3000) {
        g_buf_seen++;
        /* only interesting: small buffers that arrived with CPU data */
        if (desc->ByteWidth >= 256 && desc->ByteWidth <= 64 * 1024
                && init && init[0].pSysMem && g_buf_dumped < 200) {
            dump_buffer(desc, init[0].pSysMem);
        }
    }
    return hr;
}

static HRESULT STD hook_CreateShaderResourceView(void* self, void* res,
                                                 const void* desc, void** out) {
    HRESULT hr = g_orig_srv(self, res, desc, out);
    if (hr == 0 && out && *out) {
        u32 i;
        remember_srv(*out, res);
        for (i = 0; i < g_atlas_tex_n; i++) {
            if (g_atlas_tex[i] == res) {
                char line[200];
                vcn_strcpy(line, "[atlas] SRV=");
                put_hex8(line + vcn_strlen(line), (u32)(unsigned long)*out);
                vcn_strcat(line, " texture=");
                put_hex8(line + vcn_strlen(line), (u32)(unsigned long)res);
                vcn_strcat(line, "\r\n");
                log_str(line);
            }
        }
    }
    return hr;
}

static PFN_CREATE_TEX2D g_orig_ctd;
static u32 g_tex_seen;
static u32 g_tex_dumped;
static u32 g_atlas_n;
static u32 g_bt_done;

/* Paint a coordinate-encoding colour map over a font-atlas-looking texture
 * (white RGB + alpha glyphs), so one screenshot reveals which atlas cell each
 * character is sampled from. */
static void tint_atlas(const TEX2D_DESC* d, const SUBRES* init) {
    const u8* p;
    u8* q;
    if (!(init && init[0].pSysMem)) return;
    p = (const u8*)init[0].pSysMem;
    q = (u8*)p;

    /* Identify a font atlas: white RGB with an alpha channel carrying the glyph
     * shapes.  Sample the image instead of only the first pixel, because the
     * first texel is often padding. */
    {
        u32 samples = 0, white = 0, k;
        u32 step = (d->Width * d->Height) / 512;
        if (step < 1) step = 1;
        for (k = 0; k < d->Width * d->Height && samples < 512; k += step) {
            u32 o = k * 4;
            samples++;
            if (p[o] >= 250 && p[o + 1] >= 250 && p[o + 2] >= 250) white++;
        }
        if (samples == 0 || white * 100 / samples < 55) {
            return;                       /* not a white-glyph atlas */
        }
    }

    g_atlas_n++;

    /* Paint a *continuous* coordinate code instead of blocky cells: red = x/2,
     * green = y/2, blue = 128 as a brightness reference.  If the material tints
     * the text, all three channels scale by the same factor, so dividing R and
     * G by (B/128) recovers the true atlas position.  Reading a glyph's pixel
     * range then yields its atlas rectangle exactly -- which is what we need to
     * seed a targeted memory search for the engine's glyph table. */
    {
        u32 y, x;
        u32 w = d->Width, h = d->Height;
        for (y = 0; y < h; y++) {
            u8 gv = (u8)((y > 255) ? 255 : y);
            for (x = 0; x < w; x++) {
                u32 o = (y * w + x) * 4;
                q[o]     = (u8)((x > 255) ? 255 : x);
                q[o + 1] = gv;
                q[o + 2] = 128;
            }
        }
    }
    {
        char line[180];
        vcn_strcpy(line, "[grid] painted #");
        app_dec(line + vcn_strlen(line), g_atlas_n);
        vcn_strcat(line, " ");
        app_dec(line + vcn_strlen(line), d->Width);
        vcn_strcat(line, "x");
        app_dec(line + vcn_strlen(line), d->Height);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
}

/* top-mip byte size by DXGI format */
static u32 tex_bytes(const TEX2D_DESC* d) {
    u32 w = d->Width, h = d->Height, blocks, f = d->Format;
    switch (f) {
    case 70: case 71: case 72: case 79: case 80:
        blocks = ((w + 3) / 4) * ((h + 3) / 4);
        return blocks * 8;
    case 73: case 74: case 75: case 76: case 77: case 78:
    case 82: case 83: case 94: case 95: case 96: case 97: case 98: case 99:
        blocks = ((w + 3) / 4) * ((h + 3) / 4);
        return blocks * 16;
    case 10: case 11: case 24: case 25:
        return w * h * 8;
    case 61: case 62:
        return w * h;
    default:
        return w * h * 4;
    }
}

/* build <dll dir>\vcn_tex\<n>_<w>x<h>_f<fmt>.bin into out */
static void make_dump_path(char* out, u32 w, u32 h, u32 fmt) {
    DWORD n = GetModuleFileNameA(g_inst, out, 460);
    char* p;
    if (n == 0 || n >= 460) { out[0] = 0; return; }
    p = out + vcn_strlen(out);
    while (p > out && *p != '\\') p--;
    if (*p == '\\') *p = 0;
    vcn_strcat(out, "\\vcn_tex");
    CreateDirectoryA(out, (void*)0);
    vcn_strcat(out, "\\");
    p = out + vcn_strlen(out);
    p = app_dec(p, g_tex_dumped + 1);
    *p++ = '_'; *p = 0;
    p = app_dec(p, w);
    *p++ = 'x'; *p = 0;
    p = app_dec(p, h);
    vcn_strcpy(p, "_f");
    p += 2;
    p = app_dec(p, fmt);
    vcn_strcpy(p, ".bin");
}

static void dump_texture(const TEX2D_DESC* d, const void* data) {
    char path[560];
    u32 bytes, written = 0;
    HANDLE h;
    char line[160];
    make_dump_path(path, d->Width, d->Height, d->Format);
    if (!path[0]) return;
    bytes = tex_bytes(d);
    if (bytes > 6 * 1024 * 1024) bytes = 6 * 1024 * 1024;
    h = CreateFileA(path, 0x40000000, 0, (void*)0, 2, FILE_ATTRIBUTE_NORMAL, (void*)0);
    if (h == INVALID_HANDLE_VALUE) {
        vcn_strcpy(line, "[dump] FAILED err=");
        app_dec(line + vcn_strlen(line), GetLastError());
        vcn_strcat(line, "\r\n");
        log_str(line);
        return;
    }
    WriteFile(h, data, bytes, &written, (void*)0);
    CloseHandle(h);
    g_tex_dumped++;
    vcn_strcpy(line, "[dump] ");
    app_dec(line + vcn_strlen(line), g_tex_dumped);
    vcn_strcat(line, " -> ");
    vcn_strcat(line, path);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

static HRESULT STD hook_CreateTexture2D(void* self, const TEX2D_DESC* desc,
                                        const SUBRES* init, void** out) {
    HRESULT hr;
    int is_atlas = 0;
    u32 ra = (u32)(unsigned long)__builtin_return_address(0);
    if (desc && desc->Format == 27
            && ((desc->Width == 512 && desc->Height == 512)
                || (desc->Width == 256 && desc->Height == 256)
                || (desc->Width == 512 && desc->Height == 256))) {
        is_atlas = 1;
    }
    /* Dump the ORIGINAL atlas data before any painting, then paint only the
     * first one.  Comparing the dump against the DDS payloads in the bundles
     * tells us the exact source file; whether the text turns coloured tells us
     * which of the two candidate atlases the UI actually samples. */
    if (is_atlas && init && init[0].pSysMem) {
        char path[560];
        DWORD written = 0;
        HANDLE h;
        u32 bytes = tex_bytes(desc);
        u32 n = GetModuleFileNameA(g_inst, path, 460);
        if (n && n < 460 && g_atlas_n < 8) {
            char* p = path + vcn_strlen(path);
            while (p > path && *p != '\\') p--;
            if (*p == '\\') *p = 0;
            vcn_strcat(path, "\\vcn_tex");
            CreateDirectoryA(path, (void*)0);
            vcn_strcat(path, "\\orig_");
            p = path + vcn_strlen(path);
            p = app_dec(p, g_atlas_n + 1);
            *p++ = '_'; *p = 0;
            p = app_dec(p, desc->Width);
            *p++ = 'x'; *p = 0;
            p = app_dec(p, desc->Height);
            vcn_strcpy(p, ".bin");
            if (bytes > 6 * 1024 * 1024) bytes = 6 * 1024 * 1024;
            h = CreateFileA(path, 0x40000000, 0, (void*)0, 2, FILE_ATTRIBUTE_NORMAL, (void*)0);
            if (h != INVALID_HANDLE_VALUE) {
                WriteFile(h, init[0].pSysMem, bytes, &written, (void*)0);
                CloseHandle(h);
                {
                    char line[400];
                    const u8* b = (const u8*)init[0].pSysMem;
                    vcn_strcpy(line, "[orig] ");
                    vcn_strcat(line, path);
                    vcn_strcat(line, " first=");
                    put_hex8(line + vcn_strlen(line), *(const u32*)b);
                    vcn_strcat(line, "\r\n");
                    log_str(line);
                }
            }
            if (g_atlas_n == 0) {
                /* the tint experiments are finished; the atlas is now replaced
                 * with our Chinese one when it is the atlas we built on */
            }
        }
    }
    if (is_atlas && desc->Width == 512 && desc->Height == 512
            && init && init[0].pSysMem
            && cn_atlas_ready() && cn_atlas_matches((const u8*)init[0].pSysMem)) {
        cn_atlas_fill((u8*)init[0].pSysMem);
        cn_font_atlas_here = 1;
        log_str("[cn] font atlas captured\r\n");
    }
    hr = g_orig_ctd(self, desc, init, out);
    if (cn_font_atlas_here && hr == 0 && out && *out) {
        cn_note_atlas(*out);            /* only this one may ever be updated */
        cn_font_atlas_here = 0;
    }
    if (is_atlas && g_bt_done < 24) {
        g_bt_done++;
        log_backtrace("atlas", desc->Width, desc->Height, desc->Format, ra);
        if (g_bt_done <= 3) {
            log_code_context("atlas", ra);
        }
    }
    if (is_atlas && hr == 0 && out && *out) {
        char line[160];
        if (g_atlas_tex_n < 16) g_atlas_tex[g_atlas_tex_n++] = *out;
        vcn_strcpy(line, "[atlas] texture=");
        put_hex8(line + vcn_strlen(line), (u32)(unsigned long)*out);
        vcn_strcat(line, " ");
        app_dec(line + vcn_strlen(line), desc->Width);
        vcn_strcat(line, "x");
        app_dec(line + vcn_strlen(line), desc->Height);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
    if (desc && g_tex_seen < 2000) {
        g_tex_seen++;
        if (desc->Width >= 96 && desc->Height >= 96) {
            char line[200];
            char* p;
            vcn_strcpy(line, "[tex] ");
            p = app_dec(line + vcn_strlen(line), desc->Width);
            p = app_key(p, "x", desc->Height);
            p = app_key(p, " fmt=", desc->Format);
            p = app_key(p, " mips=", desc->MipLevels);
            p = app_key(p, " init=", init ? 1u : 0u);
            vcn_strcat(line, "\r\n");
            log_str(line);
            if (init && init[0].pSysMem && g_tex_dumped < 60
                    && tex_bytes(desc) <= 1536 * 1024) {
                dump_texture(desc, init[0].pSysMem);
            }
        }
    }
    return hr;
}

static void patch_vtable(void* obj, int index, void* fn, void** old) {
    void** vt = *(void***)obj;
    unsigned long prot = 0;
    if (!vt) return;
    if (!VirtualProtect(&vt[index], 4, PAGE_EXECUTE_READWRITE, &prot)) return;
    if (old) *old = vt[index];
    vt[index] = fn;
    VirtualProtect(&vt[index], 4, prot, &prot);
}

/* is this function pointer inside the real d3d11.dll?  Used to avoid patching
 * a vtable slot when we are not sure the index is right: a wrong guess would
 * hijack an unrelated API with a mismatched signature and crash the game. */
static int in_d3d11(void* fn) {
    u8* base;
    u32 size;
    if (!fn || !g_real) return 0;
    base = (u8*)g_real;
    size = *(u32*)(base + *(u32*)(base + 0x3C) + 24 + 56);   /* SizeOfImage */
    return ((u8*)fn >= base && (u8*)fn < base + size) ? 1 : 0;
}

/* patch only if the slot really points into d3d11.dll */
static void patch_vtable_checked(void* obj, int index, void* fn, void** old) {
    void** vt = *(void***)obj;
    if (!vt || !in_d3d11(vt[index])) return;
    patch_vtable(obj, index, fn, old);
}

/* glyph-table memory scanner (needs log_str/app_dec above, so include here) */
#include "vcn_scan.c"

/* device-context instrumentation.  The eight-hook version crashed the game
 * with 0xc0000095, so it is compiled out; vcn_min.c is the safe, incremental
 * probe that hooks a single entry point. */
#if 0
#include "vcn_draw.c"
#include "vcn_drawx.c"
#else
#include "vcn_min.c"
#include "vcn_draw2.c"
#endif

/* file-open observer: reveals whether the engine reads a system font
 * (needs GetModuleHandleA/VirtualProtect, both declared above) */
#include "vcn_iat.c"
#include "vcn_probe_stubs.c"

/* Font::place inline hook: dumps the runtime glyph table and (optionally)
 * repoints one ASCII glyph at another, to prove the table is the sampled one */
#include "vcn_font.c"

/* ---------- real d3d11 ---------- */
static int load_real(void) {
    if (g_pfn_create_device) return 1;
    char dir[300];
    char path[340];
    UINT n = GetSystemDirectoryA(dir, 290);
    if (n == 0) { log_str("[vcn] GetSystemDirectoryA failed\r\n"); return 0; }
    vcn_strcpy(path, dir);
    vcn_strcat(path, "\\d3d11.dll");
    g_real = LoadLibraryA(path);
    if (!g_real) { log_str("[vcn] LoadLibraryA(d3d11) failed\r\n"); return 0; }
    g_pfn_create_device = GetProcAddress(g_real, "D3D11CreateDevice");
    if (!g_pfn_create_device) { log_str("[vcn] no D3D11CreateDevice export\r\n"); return 0; }
    return 1;
}

/* a device object must only be vtable-patched once, or the "original" pointer
 * we save would be our own hook and every call would recurse forever */
static void* g_dev_seen[4];
static u32   g_dev_seen_n;

static int device_already_patched(void* dev) {
    u32 i;
    for (i = 0; i < g_dev_seen_n; i++) {
        if (g_dev_seen[i] == dev) return 1;
    }
    if (g_dev_seen_n < 4) g_dev_seen[g_dev_seen_n++] = dev;
    return 0;
}

/* Exported -> renamed to "D3D11CreateDevice" by build_payload.py */
__declspec(dllexport) HRESULT STD D3D11CreateDevice(
    void* adapter, UINT driver_type, void* software, UINT flags,
    const UINT* feature_levels, UINT num_levels, UINT sdk_version,
    void** device, UINT* feature_level, void** context)
{
    HRESULT hr;
    char line[160];
    log_str("[vcn] D3D11CreateDevice called\r\n");
    if (!load_real()) return (HRESULT)0x80004005L;
    hr = ((PFN_CREATE_DEVICE)g_pfn_create_device)(
        adapter, driver_type, software, flags, feature_levels, num_levels,
        sdk_version, device, feature_level, context);
    vcn_strcpy(line, "[vcn] real hr=");
    app_dec(line + vcn_strlen(line), (u32)hr);
    vcn_strcat(line, "\r\n");
    log_str(line);
    /* S_FALSE (1) is a SUCCESS code: the first two calls returned it and the
     * engine may well render with that device, so accept any SUCCEEDED hr. */
    if ((u32)hr <= 0x7FFFFFFFu && device && *device && !device_already_patched(*device)) {
        g_device = *device;
        if (context && *context) {
            void** cvt;
            u32 k;
            g_context = *context;
            cvt = *(void***)g_context;
            vcn_strcpy(line, "[vcn] ctx-from-create=");
            put_hex8(line + vcn_strlen(line), (u32)g_context);
            vcn_strcat(line, " vtbl=");
            put_hex8(line + vcn_strlen(line), (u32)cvt);
            vcn_strcat(line, "\r\n");
            log_str(line);
            /* the context D3D11CreateDevice handed back is not a COM object
             * (its "vtbl" is self+4), so take the real one from the device:
             * ID3D11Device::GetImmediateContext is vtable slot 40, and slots
             * 3/5/7 around it are verified by our own hooks. */
            {
                typedef long (STD* PFN_GIC)(void*, void**);
                void** dvt = *(void***)g_device;
                void* real = (void*)0;
                PFN_GIC gic = (PFN_GIC)dvt[40];
                if (gic) gic(g_device, &real);
                vcn_strcpy(line, "[vcn] real-ctx=");
                put_hex8(line + vcn_strlen(line), (u32)real);
                vcn_strcat(line, " vtbl=");
                put_hex8(line + vcn_strlen(line), real ? (u32)(*(void***)real) : 0);
                vcn_strcat(line, "\r\n");
                log_str(line);
                if (real) g_context = real;
                cvt = g_context ? *(void***)g_context : (void**)0;
            }
            if (cvt) {
                for (k = 36; k < 48; k++) {
                    vcn_strcpy(line, "[vcn] vt[");
                    app_dec(line + vcn_strlen(line), k);
                    vcn_strcat(line, "]=");
                    put_hex8(line + vcn_strlen(line), (u32)cvt[k]);
                    vcn_strcat(line, "\r\n");
                    log_str(line);
                }
                /* which module do those function pointers live in? */
                for (k = 36; k < 48; k += 4) {
                    u8 mbi[64];
                    u32 base;
                    char name[260];
                    if (!cvt[k]) continue;
                    if (!VirtualQuery((void*)cvt[k], mbi, sizeof(mbi))) continue;
                    base = *(u32*)(mbi + 4);           /* AllocationBase */
                    name[0] = 0;
                    GetModuleFileNameA((void*)base, name, 255);
                    vcn_strcpy(line, "[vcn] owner vt[");
                    app_dec(line + vcn_strlen(line), k);
                    vcn_strcat(line, "]=");
                    vcn_strcat(line, name);
                    vcn_strcat(line, "\r\n");
                    log_str(line);
                }
                pb_install(cvt);
                /* CE cannot read d3d11.log (we keep it open), so drop the
                 * vtable address into a small file that is closed at once */
                {
                    char p2[520];
                    DWORD n2 = GetModuleFileNameA(g_inst, p2, 500);
                    if (n2 > 0 && n2 < 500) {
                        char b[64];
                        DWORD wrote = 0;
                        HANDLE h2;
                        while (n2 > 0 && p2[n2 - 1] != '\\') n2--;
                        p2[n2] = 0;
                        vcn_strcat(p2, "vcn_ctx.txt");
                        vcn_strcpy(b, "vtbl=");
                        put_hex8(b + vcn_strlen(b), (u32)cvt);
                        vcn_strcat(b, "\r\n");
                        h2 = CreateFileA(p2, (DWORD)0x40000000, FILE_SHARE_READ | FILE_SHARE_WRITE,
                                         (void*)0, 2 /* CREATE_ALWAYS */, FILE_ATTRIBUTE_NORMAL, (void*)0);
                        if (h2 != INVALID_HANDLE_VALUE) {
                            WriteFile(h2, b, vcn_strlen(b), &wrote, (void*)0);
                            CloseHandle(h2);
                        }
                    }
                }
            }
        }
        patch_vtable(*device, 3, (void*)hook_CreateBuffer, (void**)&g_orig_cbuf);
        patch_vtable(*device, 5, (void*)hook_CreateTexture2D, (void**)&g_orig_ctd);
        patch_vtable(*device, 7, (void*)hook_CreateShaderResourceView, (void**)&g_orig_srv);
        vcn_strcpy(line, "[vcn] hooks ctd=");
        app_dec(line + vcn_strlen(line), g_orig_ctd ? 1u : 0u);
        vcn_strcat(line, " srv=");
        app_dec(line + vcn_strlen(line), g_orig_srv ? 1u : 0u);
        vcn_strcat(line, " cbuf=");
        app_dec(line + vcn_strlen(line), g_orig_cbuf ? 1u : 0u);
        vcn_strcat(line, "\r\n");
        log_str(line);
    }
    /* Only the context D3D11CreateDevice handed back is patched.  Dropping the
     * GetImmediateContext hook is what makes this safe: that call also returns
     * the engine's own wrapper objects, whose vtable slots hold small integers,
     * and calling one as a function crashed the game four times. */
    if ((u32)hr <= 0x7FFFFFFFu && device && *device) {
        d2_device_patch(*device);   /* hook GetImmediateContext, safely */
    }
    if ((u32)hr <= 0x7FFFFFFFu && context && *context) {
        d2_patch(*context);
    }
    return hr;
}

/* rundll32-compatible smoke test: no game needed. */
__declspec(dllexport) int STD vcn_probe(HWND hwnd, HINSTANCE inst, LPCSTR cmd, int show) {
    (void)hwnd; (void)inst; (void)cmd; (void)show;
    log_str("[vcn] probe export ran inside a 32-bit process\r\n");
    return 0;
}

/* TCC's DLL entry expects the symbol __dllstart@12, which comes from a
 * function literally named _dllstart when declared stdcall. */
int STD _dllstart(HINSTANCE inst, DWORD reason, void* reserved) {
    (void)reserved;
    if (reason == DLL_PROCESS_ATTACH) {
        g_inst = inst;
        log_str("[vcn] d3d11 proxy: DLL_PROCESS_ATTACH\r\n");
        vcn_iat_init();
        d2_init_backtrace();
        vcn_font_init();
        vcn_layout_init();
        /* The legacy memory scanner (start_scan) is deliberately NOT started:
         * it only ever matched its own pattern constants inside this DLL and it
         * crashed the game with 0xc0000095.  Draw capture is the real tool now.
         * init_backtrace() is likewise skipped -- it walks stacks and reads
         * memory we do not own. */
    }
    return 1;
}
