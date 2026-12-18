"""Render CJK glyphs to 8-bit alpha bitmaps via Windows GDI (ctypes, no external deps)."""
import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)

DEFAULT_CHARSET = 1
OUT_TT_PRECIS = 4
CLIP_DEFAULT_PRECIS = 0
ANTIALIASED_QUALITY = 4
DEFAULT_PITCH = 0
FW_NORMAL = 400
BI_RGB = 0
DIB_RGB_COLORS = 0
TRANSPARENT = 1

class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG), ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD),
    ]

class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", wintypes.DWORD * 3)]

user32.GetDC.restype = wintypes.HDC
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateDIBSection.restype = wintypes.HBITMAP
gdi32.CreateDIBSection.argtypes = [wintypes.HDC, ctypes.POINTER(BITMAPINFO), wintypes.UINT, ctypes.POINTER(ctypes.c_void_p), wintypes.HANDLE, wintypes.DWORD]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
gdi32.CreateFontW.restype = wintypes.HFONT
gdi32.CreateFontW.argtypes = [ctypes.c_int]*5 + [wintypes.DWORD]*3 + [ctypes.c_int] + [wintypes.DWORD]*4 + [wintypes.LPCWSTR]
gdi32.SetTextColor.argtypes = [wintypes.HDC, wintypes.DWORD]
gdi32.SetBkMode.argtypes = [wintypes.HDC, ctypes.c_int]
gdi32.TextOutW.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.LPCWSTR, ctypes.c_int]
gdi32.GetTextExtentPoint32W.restype = wintypes.BOOL
gdi32.GetTextExtentPoint32W.argtypes = [wintypes.HDC, wintypes.LPCWSTR, ctypes.c_int, ctypes.POINTER(wintypes.SIZE)]
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteDC.argtypes = [wintypes.HDC]
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]


class GdiRenderer:
    def __init__(self, face="Microsoft YaHei", px=24):
        self.px = px
        self.face = face
        self.hdc_screen = user32.GetDC(None)
        self.hdc = gdi32.CreateCompatibleDC(self.hdc_screen)
        self.w = px * 3
        self.h = px * 3
        self.bmi = BITMAPINFO()
        bi = self.bmi.bmiHeader
        bi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bi.biWidth = self.w
        bi.biHeight = -self.h          # top-down
        bi.biPlanes = 1
        bi.biBitCount = 32
        bi.biCompression = BI_RGB
        self.bits = ctypes.c_void_p()
        self.hbmp = gdi32.CreateDIBSection(self.hdc, ctypes.byref(self.bmi), DIB_RGB_COLORS,
                                           ctypes.byref(self.bits), None, 0)
        assert self.hbmp, "CreateDIBSection failed"
        gdi32.SelectObject(self.hdc, self.hbmp)
        self.hfont = gdi32.CreateFontW(
            -px, 0, 0, 0, FW_NORMAL, 0, 0, 0, DEFAULT_CHARSET,
            OUT_TT_PRECIS, CLIP_DEFAULT_PRECIS, ANTIALIASED_QUALITY, DEFAULT_PITCH, face)
        assert self.hfont, "CreateFontW failed"
        gdi32.SelectObject(self.hdc, self.hfont)
        gdi32.SetBkMode(self.hdc, TRANSPARENT)
        gdi32.SetTextColor(self.hdc, 0x00FFFFFF)

    def render(self, ch):
        """Return (w, h, alpha bytes) trimmed to the inked bbox, or None for blank glyphs."""
        w, h = self.w, self.h
        buf = ctypes.string_at(self.bits, w * h * 4)
        # clear to black
        ctypes.memset(self.bits, 0, w * h * 4)
        gdi32.TextOutW(self.hdc, 0, 0, ch, 1)
        buf = ctypes.string_at(self.bits, w * h * 4)
        # alpha = luminance; find bbox
        minx, miny, maxx, maxy = w, h, -1, -1
        rows = []
        for y in range(h):
            base = y * w * 4
            for x in range(w):
                a = buf[base + x * 4 + 1]      # green channel ~ luminance for white text
                if a:
                    rows.append((x, y, a))
                    if x < minx: minx = x
                    if x > maxx: maxx = x
                    if y < miny: miny = y
                    if y > maxy: maxy = y
        if maxx < 0:
            return None
        gw, gh = maxx - minx + 1, maxy - miny + 1
        alpha = bytearray(gw * gh)
        for x, y, a in rows:
            alpha[(y - miny) * gw + (x - minx)] = a
        return (gw, gh, bytes(alpha), minx, miny)

    def measure_advance(self, ch):
        size = wintypes.SIZE()
        gdi32.GetTextExtentPoint32W(self.hdc, ch, 1, ctypes.byref(size))
        return size.cx

    def close(self):
        try:
            gdi32.DeleteObject(self.hfont)
            gdi32.DeleteObject(self.hbmp)
            gdi32.DeleteDC(self.hdc)
        finally:
            user32.ReleaseDC(None, self.hdc_screen)


def render_set(chars, px, face="Microsoft YaHei"):
    r = GdiRenderer(face, px)
    out = {}
    try:
        for ch in chars:
            g = r.render(ch)
            adv = r.measure_advance(ch)
            out[ch] = (g, adv)
    finally:
        r.close()
    return out


if __name__ == "__main__":
    import sys
    chars = "你好世界，这是一次测试。"
    res = render_set(chars, 24)
    for ch, (g, adv) in res.items():
        if g:
            print(repr(ch), "w=%d h=%d adv=%d minx=%d miny=%d" % (g[0], g[1], adv, g[3], g[4]))
        else:
            print(repr(ch), "blank")
