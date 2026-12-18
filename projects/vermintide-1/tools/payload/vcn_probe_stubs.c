/* vcn_probe_stubs.c -- identify ID3D11DeviceContext::UpdateSubresource at runtime.
 *
 * The vtable is a per-context copy in the heap, but its entries are real
 * d3d11.dll functions (verified with VirtualQuery + GetModuleFileNameA).
 *
 * Each slot in [36,64) gets a stub that logs `this` and the first six
 * arguments, then tail-jumps to the real function, so behaviour is preserved
 * even for slots we get wrong.
 *
 * Argument layout at stub entry (stdcall, this as first arg):
 *     [esp+0]  return address
 *     [esp+4]  this
 *     [esp+8]  arg1 ... [esp+28] arg6
 * after `pushad` (32 bytes) everything shifts by 32:
 *     this = [esp+0x24], arg1 = 0x28, ..., arg6 = 0x3C
 *
 * UpdateSubresource reads:
 *     (this, resource*, u32 sub, box*, data*, u32 rowPitch, u32 depthPitch)
 * so arg1 is a heap pointer, arg2 is usually 0, arg5/arg6 are pitches.
 */
#define PB_FIRST 36
#define PB_LAST  64
#define PB_N     (PB_LAST - PB_FIRST)

static void* g_pb_orig[PB_N];
static u32   g_pb_hits[PB_N];
static u8*   g_pb_code;

static void probe_log(u32 slot, u32 self, u32 a1, u32 a2, u32 a3, u32 a4, u32 a5, u32 a6) {
    char line[240];
    if (slot < PB_FIRST || slot >= PB_LAST) return;
    g_pb_hits[slot - PB_FIRST]++;
    if (g_pb_hits[slot - PB_FIRST] > 6) return;
    vcn_strcpy(line, "[pb] vt[");
    app_dec(line + vcn_strlen(line), slot);
    vcn_strcat(line, "] this=");
    put_hex8(line + vcn_strlen(line), self);
    vcn_strcat(line, " a1=");
    put_hex8(line + vcn_strlen(line), a1);
    vcn_strcat(line, " a2=");
    put_hex8(line + vcn_strlen(line), a2);
    vcn_strcat(line, " a3=");
    put_hex8(line + vcn_strlen(line), a3);
    vcn_strcat(line, " a4=");
    put_hex8(line + vcn_strlen(line), a4);
    vcn_strcat(line, " a5=");
    put_hex8(line + vcn_strlen(line), a5);
    vcn_strcat(line, " a6=");
    put_hex8(line + vcn_strlen(line), a6);
    vcn_strcat(line, "\r\n");
    log_str(line);
}

/* pushad; push a6..a1,this; push slot; call probe_log; add esp,32; popad;
 * jmp [&g_pb_orig[i]] */
static u8* pb_build(u8* p, u32 slot, void** orig_slot) {
    u32 rel;
    *p++ = 0x60;                                          /* pushad */
    *p++ = 0xFF; *p++ = 0x74; *p++ = 0x24; *p++ = 0x3C;   /* a6 */
    *p++ = 0xFF; *p++ = 0x74; *p++ = 0x24; *p++ = 0x3C;   /* a5 */
    *p++ = 0xFF; *p++ = 0x74; *p++ = 0x24; *p++ = 0x3C;   /* a4 */
    *p++ = 0xFF; *p++ = 0x74; *p++ = 0x24; *p++ = 0x3C;   /* a3 */
    *p++ = 0xFF; *p++ = 0x74; *p++ = 0x24; *p++ = 0x3C;   /* a2 */
    *p++ = 0xFF; *p++ = 0x74; *p++ = 0x24; *p++ = 0x3C;   /* a1 */
    *p++ = 0xFF; *p++ = 0x74; *p++ = 0x24; *p++ = 0x3C;   /* this */
    *p++ = 0x68; *(u32*)p = slot; p += 4;                 /* push slot */
    *p++ = 0xE8;                                          /* call rel32 */
    rel = (u32)probe_log - ((u32)p + 4);
    *(u32*)p = rel; p += 4;
    *p++ = 0x83; *p++ = 0xC4; *p++ = 0x20;                /* add esp, 32 */
    *p++ = 0x61;                                          /* popad */
    *p++ = 0xFF; *p++ = 0x25;                             /* jmp dword [abs] */
    *(u32*)p = (u32)orig_slot; p += 4;
    return p;
}

static void pb_install(void** cvt) {
    u32 i;
    u8* p;
    if (!cvt || g_pb_code) return;
    g_pb_code = (u8*)VirtualAlloc((void*)0, PB_N * 64, 0x3000, 0x40);
    if (!g_pb_code) { log_str("[pb] alloc failed\r\n"); return; }
    p = g_pb_code;
    for (i = 0; i < PB_N; i++) {
        u32 slot = PB_FIRST + i;
        u8* start = p;
        g_pb_orig[i] = cvt[slot];
        if (!g_pb_orig[i]) continue;
        p = pb_build(p, slot, &g_pb_orig[i]);
        cvt[slot] = (void*)start;
    }
    log_str("[pb] stubs installed on vt[36..63]\r\n");
}
