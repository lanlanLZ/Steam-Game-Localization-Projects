/* vcn_draw.c -- instrument the D3D11 device context so we can see exactly what
 * the engine feeds the GPU when it draws text.
 *
 * Round 2 findings: the first build logged 1096 texture creations and 120
 * atlases but ZERO draws -- the engine batches with the instanced entry points.
 * So this version also hooks DrawIndexedInstanced / DrawInstanced, and captures
 * vertex data by copying the vertex buffer into a staging buffer and mapping
 * that (safe: we never read a mapping the engine owns).
 *
 * ID3D11DeviceContext vtable slots used:
 *    8 PSSetShaderResources   12 DrawIndexed   13 Draw   14 Map   15 Unmap
 *   18 IASetVertexBuffers     20 DrawIndexedInstanced  21 DrawInstanced
 *   46 CopySubresourceRegion  47 CopyResource
 */

#define VCN_MAX_SRV   8
#define VCN_MAX_VB    4
#define VCN_MAX_BUF   256
#define VCN_STAGE_MAX (256 * 1024)

typedef struct {
    void* pData;
    UINT  RowPitch;
    UINT  DepthPitch;
} D11_MAPPED;

typedef struct {
    UINT left, top, front, right, bottom, back;
} D11_BOX;

typedef void  (STD *PFN_CTX_PS_SRV)(void*, UINT, UINT, void* const*);
typedef void  (STD *PFN_CTX_IA_VB)(void*, UINT, UINT, void* const*, const UINT*, const UINT*);
typedef void  (STD *PFN_CTX_DRAW_INDEXED)(void*, UINT, UINT, i32);
typedef void  (STD *PFN_CTX_DRAW)(void*, UINT, UINT);
typedef void  (STD *PFN_CTX_DII)(void*, UINT, UINT, UINT, i32, UINT);
typedef void  (STD *PFN_CTX_DI)(void*, UINT, UINT, UINT, UINT);
typedef HRESULT (STD *PFN_CTX_MAP)(void*, void*, UINT, UINT, UINT, D11_MAPPED*);
typedef void  (STD *PFN_CTX_UNMAP)(void*, void*, UINT);
typedef void  (STD *PFN_CTX_COPYSUB)(void*, void*, UINT, UINT, UINT, UINT, void*, UINT, const D11_BOX*);
typedef void  (STD *PFN_CTX_COPYRES)(void*, void*, void*);
typedef void  (STD *PFN_BUF_DESC)(void*, BUF_DESC*);

static PFN_CTX_PS_SRV        g_orig_ps_srv;
static PFN_CTX_IA_VB         g_orig_ia_vb;
static PFN_CTX_DRAW_INDEXED  g_orig_draw_indexed;
static PFN_CTX_DRAW          g_orig_draw;
static PFN_CTX_DII           g_orig_dii;
static PFN_CTX_DI            g_orig_di;
static PFN_CTX_MAP           g_orig_map;
static PFN_CTX_UNMAP         g_orig_unmap;
static PFN_CTX_COPYSUB       g_orig_copy_sub;
static PFN_CTX_COPYRES       g_orig_copy_res;
static PFN_BUF_DESC          g_pfn_buf_desc;

static void* g_srv_list[VCN_MAX_SRV];
static void* g_vb_obj[VCN_MAX_VB];
static u32   g_vb_stride[VCN_MAX_VB];

/* buffer bookkeeping (the proxy calls remember_buffer from CreateBuffer) */
static void* g_buf_obj[VCN_MAX_BUF];
static u32   g_buf_bytes[VCN_MAX_BUF];
static u32   g_buf_n;

static void* g_stage;
static u32   g_stage_size;
static u32   g_vb_dumps;
static u32   g_draws_logged;
static u32   g_map_calls;

static void remember_buffer(void* obj, u32 bytes) {
    if (!obj || g_buf_n >= VCN_MAX_BUF) return;
    g_buf_obj[g_buf_n] = obj;
    g_buf_bytes[g_buf_n] = bytes;
    g_buf_n++;
}

static void* current_srv_texture(void) {
    u32 i;
    for (i = 0; i < VCN_MAX_SRV; i++) {
        if (g_srv_list[i]) return srv_texture(g_srv_list[i]);
    }
    return (void*)0;
}

static int texture_is_atlas(void* tex) {
    u32 i;
    for (i = 0; i < g_atlas_tex_n; i++) {
        if (g_atlas_tex[i] == tex) return 1;
    }
    return 0;
}

/* ---------- vertex read-back ---------- */

static int ensure_stage(u32 bytes) {
    BUF_DESC d;
    void* buf = 0;
    HRESULT hr;
    if (bytes < 256) bytes = 256;
    if (bytes > VCN_STAGE_MAX) bytes = VCN_STAGE_MAX;
    if (g_stage && g_stage_size >= bytes) return 1;
    if (g_stage) return 1;                  /* reuse the existing, cap the copy */
    d.ByteWidth = bytes;
    d.Usage = 3;                            /* D3D11_USAGE_STAGING */
    d.BindFlags = 0;
    d.CPUAccessFlags = 0x20000;             /* CPU_ACCESS_READ */
    d.MiscFlags = 0;
    d.StructureByteStride = 0;
    hr = g_orig_cbuf(g_device, &d, (const SUBRES*)0, &buf);
    if (hr != 0 || !buf) return 0;
    g_stage = buf;
    g_stage_size = bytes;
    return 1;
}

static void dump_vertex_data(const void* data, u32 bytes, u32 stride, u32 indices) {
    char path[560];
    char line[220];
    DWORD written = 0;
    HANDLE h;
    u32 n = GetModuleFileNameA(g_inst, path, 460);
    char* p;
    u32 take = bytes;
    if (n == 0 || n >= 460 || !data || !bytes) return;
    p = path + vcn_strlen(path);
    while (p > path && *p != '\\') p--;
    if (*p == '\\') *p = 0;
    vcn_strcat(path, "\\vcn_vtx");
    CreateDirectoryA(path, (void*)0);
    vcn_strcat(path, "\\");
    p = path + vcn_strlen(path);
    p = app_dec(p, g_vb_dumps + 1);
    *p++ = '_'; *p = 0;
    p = app_dec(p, stride);
    *p++ = '_'; *p = 0;
    p = app_dec(p, bytes);
    vcn_strcpy(p, ".bin");
    if (take > 96 * 1024) take = 96 * 1024;
    h = CreateFileA(path, 0x40000000, 0, (void*)0, 2, FILE_ATTRIBUTE_NORMAL, (void*)0);
    if (h == INVALID_HANDLE_VALUE) return;
    WriteFile(h, data, take, &written, (void*)0);
    CloseHandle(h);
    g_vb_dumps++;
    vcn_strcpy(line, "[vtx] dump #");
    app_dec(line + vcn_strlen(line), g_vb_dumps);
    app_key(line + vcn_strlen(line), " stride=", stride);
    app_key(line + vcn_strlen(line), " bytes=", bytes);
    app_key(line + vcn_strlen(line), " idx=", indices);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

static void capture_vertices(void* ctx, u32 indices) {
    void* vb = g_vb_obj[0];
    u32 stride = g_vb_stride[0];
    BUF_DESC desc;
    u32 bytes;
    D11_MAPPED m;
    if (!vb || stride < 8 || stride > 128 || g_vb_dumps >= 40) return;
    if (!g_pfn_buf_desc) {
        /* lazy: ID3D11Buffer::GetDesc lives at vtable slot 10 */
        void** vt = *(void***)vb;
        if (vt) g_pfn_buf_desc = (PFN_BUF_DESC)vt[10];
    }
    if (!g_pfn_buf_desc || !g_device) return;
    desc.ByteWidth = 0;
    g_pfn_buf_desc(vb, &desc);
    bytes = desc.ByteWidth;
    if (bytes < 64) return;
    if (bytes > VCN_STAGE_MAX) bytes = VCN_STAGE_MAX;
    if (!ensure_stage(bytes)) return;
    if (g_stage_size < bytes) bytes = g_stage_size;
    if (g_orig_copy_sub) {
        D11_BOX box;
        box.left = 0; box.top = 0; box.front = 0;
        box.right = bytes; box.bottom = 1; box.back = 1;
        g_orig_copy_sub(ctx, g_stage, 0, 0, 0, 0, vb, 0, &box);
    } else if (g_orig_copy_res) {
        g_orig_copy_res(ctx, g_stage, vb);
    } else {
        return;
    }
    m.pData = 0;
    m.RowPitch = 0;
    m.DepthPitch = 0;
    if (g_orig_map(ctx, g_stage, 0, 1 /*READ*/, 0, &m) == 0 && m.pData) {
        dump_vertex_data(m.pData, bytes, stride, indices);
        g_orig_unmap(ctx, g_stage, 0);
    }
}

/* ---------- context hooks ---------- */

static void STD hook_ctx_ps_srv(void* self, UINT slot, UINT num, void* const* srv) {
    UINT i;
    for (i = 0; i < num && (slot + i) < VCN_MAX_SRV; i++) {
        g_srv_list[slot + i] = srv ? srv[i] : (void*)0;
    }
    g_orig_ps_srv(self, slot, num, srv);
}

static void STD hook_ctx_ia_vb(void* self, UINT slot, UINT num,
                               void* const* buf, const UINT* strides, const UINT* offsets) {
    UINT i;
    for (i = 0; i < num && (slot + i) < VCN_MAX_VB; i++) {
        g_vb_obj[slot + i] = buf ? buf[i] : (void*)0;
        g_vb_stride[slot + i] = strides ? strides[i] : 0;
    }
    g_orig_ia_vb(self, slot, num, buf, strides, offsets);
}

static HRESULT STD hook_ctx_map(void* self, void* res, UINT sub, UINT map_type,
                                UINT flags, D11_MAPPED* mapped) {
    g_map_calls++;
    return g_orig_map(self, res, sub, map_type, flags, mapped);
}

static void STD hook_ctx_unmap(void* self, void* res, UINT sub) {
    g_orig_unmap(self, res, sub);
}

static void log_draw(const char* kind, u32 count, u32 instances, void* tex, u32 stride) {
    char line[280];
    if (g_draws_logged >= 300) return;
    if (!tex) return;                      /* no texture bound: geometry pass */
    if (count > 20000) return;
    g_draws_logged++;
    vcn_strcpy(line, "[draw] ");
    vcn_strcat(line, kind);
    app_key(line + vcn_strlen(line), " n=", count);
    app_key(line + vcn_strlen(line), " inst=", instances);
    vcn_strcat(line, " tex=");
    put_hex8(line + vcn_strlen(line), (u32)(unsigned long)tex);
    app_key(line + vcn_strlen(line), " atlas=", texture_is_atlas(tex) ? 1u : 0u);
    app_key(line + vcn_strlen(line), " stride=", stride);
    app_key(line + vcn_strlen(line), " vbdumps=", g_vb_dumps);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

static void STD hook_ctx_draw_indexed(void* self, UINT count, UINT start, i32 base) {
    log_draw("DrawIndexed", count, 1, current_srv_texture(), g_vb_stride[0]);
    g_orig_draw_indexed(self, count, start, base);
}

static void STD hook_ctx_draw(void* self, UINT count, UINT start) {
    log_draw("Draw", count, 1, current_srv_texture(), g_vb_stride[0]);
    g_orig_draw(self, count, start);
}

static void STD hook_ctx_dii(void* self, UINT count, UINT instances, UINT start,
                             i32 base, UINT start_instance) {
    void* tex = current_srv_texture();
    log_draw("DrawIndexedInstanced", count, instances, tex, g_vb_stride[0]);
    if (tex && texture_is_atlas(tex) && count <= 4096) {
        capture_vertices(self, count);
    }
    g_orig_dii(self, count, instances, start, base, start_instance);
}

static void STD hook_ctx_di(void* self, UINT count, UINT instances, UINT start,
                            UINT start_instance) {
    void* tex = current_srv_texture();
    log_draw("DrawInstanced", count, instances, tex, g_vb_stride[0]);
    if (tex && texture_is_atlas(tex) && count <= 4096) {
        capture_vertices(self, count);
    }
    g_orig_di(self, count, instances, start, start_instance);
}

static void vcn_draw_init(void* ctx) {
    char line[240];
    void** vt;
    if (!ctx) return;
    patch_vtable(ctx, 8,  (void*)hook_ctx_ps_srv,       (void**)&g_orig_ps_srv);
    patch_vtable(ctx, 12, (void*)hook_ctx_draw_indexed, (void**)&g_orig_draw_indexed);
    patch_vtable(ctx, 13, (void*)hook_ctx_draw,         (void**)&g_orig_draw);
    patch_vtable(ctx, 14, (void*)hook_ctx_map,          (void**)&g_orig_map);
    patch_vtable(ctx, 15, (void*)hook_ctx_unmap,        (void**)&g_orig_unmap);
    patch_vtable(ctx, 18, (void*)hook_ctx_ia_vb,        (void**)&g_orig_ia_vb);
    patch_vtable(ctx, 20, (void*)hook_ctx_dii,          (void**)&g_orig_dii);
    patch_vtable(ctx, 21, (void*)hook_ctx_di,           (void**)&g_orig_di);
    vt = *(void***)ctx;
    if (vt) {
        g_orig_copy_sub = (PFN_CTX_COPYSUB)vt[46];
        g_orig_copy_res = (PFN_CTX_COPYRES)vt[47];
    }
    vcn_strcpy(line, "[draw] ctx2 hooks dii=");
    app_dec(line + vcn_strlen(line), g_orig_dii ? 1u : 0u);
    vcn_strcat(line, " di=");
    app_dec(line + vcn_strlen(line), g_orig_di ? 1u : 0u);
    vcn_strcat(line, " copyres=");
    app_dec(line + vcn_strlen(line), g_orig_copy_res ? 1u : 0u);
    vcn_strcat(line, " copysub=");
    app_dec(line + vcn_strlen(line), g_orig_copy_sub ? 1u : 0u);
    vcn_strcat(line, "\r\n");
    log_str(line);
}
