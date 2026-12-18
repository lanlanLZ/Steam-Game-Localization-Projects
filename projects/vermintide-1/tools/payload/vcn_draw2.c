/* vcn_draw2.c -- minimal, crash-free instrumentation.
 *
 * History: patching context slots 12/13/18/20/21 never saw a single draw, and
 * hooking the device's GetImmediateContext slot crashed the game repeatedly
 * (wrong slot => argument-count mismatch => stack imbalance => delayed crash).
 *
 * So this version keeps ONLY the one hook that is proven to fire and proven
 * safe: ID3D11DeviceContext::PSSetShaderResources (slot 8) on the context
 * D3D11CreateDevice returned.
 *
 * What it records: the immediate return address plus a full call chain via
 * RtlCaptureStackBackTrace.  The immediate caller turned out to be the D3D
 * state cache; the interesting frames are further up, and they are where the
 * engine actually sets up a text draw.
 */

typedef void (STD *PFN_PS_SRV)(void*, UINT, UINT, void* const*);
typedef unsigned short (STD *PFN_CAP_STACK)(unsigned long, unsigned long, void**, unsigned long*);

static PFN_PS_SRV    g_d2_srv;
static PFN_CAP_STACK g_d2_capture;
static void*         g_d2_ctx;
static u32           g_d2_calls;
static u32           g_d2_logged;

static void STD d2_hook_srv(void* self, UINT slot, UINT num, void* const* srv) {
    u32 ra = (u32)(unsigned long)__builtin_return_address(0);
    g_d2_calls++;
    if (g_d2_logged < 40) {
        char line[460];
        void* s0 = (srv && num > 0) ? srv[0] : (void*)0;
        void* tex = s0 ? srv_texture(s0) : (void*)0;
        g_d2_logged++;
        vcn_strcpy(line, "[d2] #");
        app_dec(line + vcn_strlen(line), g_d2_calls);
        app_key(line + vcn_strlen(line), " slot=", slot);
        app_key(line + vcn_strlen(line), " num=", num);
        vcn_strcat(line, " srv0=");
        put_hex8(line + vcn_strlen(line), (u32)(unsigned long)s0);
        vcn_strcat(line, " tex=");
        put_hex8(line + vcn_strlen(line), (u32)(unsigned long)tex);
        vcn_strcat(line, " ra=");
        put_hex8(line + vcn_strlen(line), ra);
        vcn_strcat(line, "\r\n");
        log_str(line);

        /* RtlCaptureStackBackTrace walks frames itself, so we never read stack
         * memory that might not be mapped. */
        if (g_d2_capture) {
            void* frames[12];
            unsigned short n = g_d2_capture(1, 12, frames, (unsigned long*)0);
            u32 i;
            vcn_strcpy(line, "[bt]");
            for (i = 0; i < n && i < 12; i++) {
                vcn_strcat(line, " ");
                put_hex8(line + vcn_strlen(line), (u32)(unsigned long)frames[i]);
            }
            vcn_strcat(line, "\r\n");
            log_str(line);
        }
    }
    if (g_d2_srv) g_d2_srv(self, slot, num, srv);
}

/* patch ONLY slot 8, and only on the trusted context */
static void d2_patch(void* ctx) {
    char line[200];
    void** vt;
    if (!ctx || g_d2_ctx == ctx) return;
    vt = *(void***)ctx;
    if (!vt) return;
    if (g_d2_ctx == (void*)0) g_d2_ctx = ctx;      /* first one is trusted */
    if (ctx != g_d2_ctx) return;
    if (!in_d3d11(vt[8])) return;
    patch_vtable(ctx, 8, (void*)d2_hook_srv, (void**)&g_d2_srv);
    vcn_strcpy(line, "[d2] slot8 hooked=");
    app_dec(line + vcn_strlen(line), g_d2_srv ? 1u : 0u);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

/* resolve RtlCaptureStackBackTrace once, from ntdll */
static void d2_init_backtrace(void) {
    HMODULE nt = LoadLibraryA("ntdll.dll");
    if (!nt) return;
    g_d2_capture = (PFN_CAP_STACK)GetProcAddress(nt, "RtlCaptureStackBackTrace");
    log_str(g_d2_capture ? "[d2] backtrace available\r\n"
                         : "[d2] backtrace unavailable\r\n");
}

/* kept for call-site compatibility; device-level hooks are not used any more */
static void d2_device_patch(void* device) {
    (void)device;
}
