# -*- coding: utf-8 -*-
"""Repaint baked text inside texture-page sprites with Chinese, in place.

Usage: python tools/l10n_build.py [--win IN] [--out OUT] JOBJSON [JOBJSON...]
Job format:
  {
    "sSpriteName": {
        "item": <tpag index>,        # optional, resolved from tools/spritemap.json
        "paras": ["第一行", "", ...],
        "body_top": 31,              # optional, px from sprite top where body starts
        "px": 13, "pitch": 14        # optional text metrics
    }
  }
Writes a new data.win of identical size (page PNGs replaced in place, zero padded).
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngio
import textdraw as td
import crop as C

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAD_X = 4
TOP = 3


def png_len(data, p):
    pos = p + 8
    while True:
        ln = struct.unpack_from(">I", data, pos)[0]
        typ = data[pos + 4:pos + 8]
        pos += 12 + ln
        if typ == b"IEND":
            return pos - p


class Font:
    def __init__(self, px, face="SimSun"):
        import cjkrender
        self.px = px
        self.r = cjkrender.GdiRenderer(face, px)
        self._w = {}

    def adv(self, ch):
        if ch not in self._w:
            self._w[ch] = self.px if ord(ch) > 0x2E7F else self.r.measure_advance(ch)
        return self._w[ch]

    def wrap(self, text, maxw):
        tokens, buf = [], ""
        for ch in text:
            if ch.isascii() and not ch.isspace():
                buf += ch
            else:
                if buf:
                    tokens.append(buf)
                    buf = ""
                tokens.append(ch)
        if buf:
            tokens.append(buf)
        lines, cur, curw = [], "", 0
        for tok in tokens:
            tw = sum(self.adv(c) for c in tok)
            if cur and curw + tw > maxw:
                lines.append(cur.rstrip())
                cur, curw = "", 0
                if tok.isspace():
                    continue
            cur += tok
            curw += tw
        if cur.strip():
            lines.append(cur.rstrip())
        punct = "，。！？、：；）】》」』…—"
        out = []
        for ln in lines:
            if out and ln and ln[0] in punct:
                out[-1] += ln[0]
                ln = ln[1:]
            if ln:
                out.append(ln)
        return out

    def close(self):
        self.r.close()


def main():
    args = sys.argv[1:]
    win = os.path.join(HERE, "backup", "data.win.orig")
    out = os.path.join(HERE, "after_hours_zh_baked.win")
    job_files = []
    i = 0
    while i < len(args):
        if args[i] == "--win":
            win = args[i + 1]; i += 2
        elif args[i] == "--out":
            out = args[i + 1]; i += 2
        else:
            job_files.append(args[i]); i += 1

    smap = json.load(open(os.path.join(HERE, "tools", "spritemap.json"), encoding="utf-8"))
    jobs = {}
    for jf in job_files:
        jobs.update(json.load(open(jf, encoding="utf-8")))

    data = bytearray(open(win, "rb").read())
    _d, pages, items = C.load(win)
    fonts = {}
    page_cache = {}
    modified = {}

    for name, job in jobs.items():
        idx = job.get("item")
        if idx is None:
            ent = smap.get(name)
            if not ent or not ent["items"]:
                print("SKIP (no item)", name)
                continue
            idx = ent["items"][0]
        srcx, srcy, srcw, srch, _tx, _ty, _tw, _th, _bw, _bh, texid = items[idx]
        if "block" in job:
            if texid not in page_cache:
                page_cache[texid] = list(C.page_rgba(_d, pages, texid))
            w, h, rgba = page_cache[texid]
            rgba = bytearray(rgba)
            blk = job["block"]
            bx, by, bw, bh = blk["box"]
            if blk.get("fill", True):
                td.fill(w, rgba, srcx + bx, srcy + by, bw, bh, tuple(blk["bg"]))
            y = srcy + by + blk.get("pad_top", 3)
            for item in blk["texts"]:
                px = item.get("px", 16)
                lw, lh, alpha, _t = td.render_line(item["text"], px, face="SimSun", aa=False)
                if blk.get("align") == "center":
                    tx = srcx + bx + max(0, (bw - lw) // 2)
                else:
                    tx = srcx + bx + 2
                td.blit_alpha(w, rgba, tx, y, lw, lh, alpha, tuple(blk.get("fg", (255, 255, 255))), aa=False)
                y += item.get("pitch", lh + 6)
            page_cache[texid] = (w, h, rgba)
            modified[texid] = True
            os.makedirs(os.path.join(HERE, "crops", "zh"), exist_ok=True)
            prev = bytearray(srcw * srch * 4)
            for yy in range(srch):
                si = ((srcy + yy) * w + srcx) * 4
                prev[yy * srcw * 4:(yy + 1) * srcw * 4] = rgba[si:si + srcw * 4]
            open(os.path.join(HERE, "crops", "zh", name + ".png"), "wb").write(
                pngio.encode_png(srcw, srch, bytes(prev), level=6))
            print("block", name, "item", idx, "page", texid)
            continue

        if "labels" in job:
            if texid not in page_cache:
                page_cache[texid] = list(C.page_rgba(_d, pages, texid))
            w, h, rgba = page_cache[texid]
            rgba = bytearray(rgba)
            for lb in job["labels"]:
                bx, by, bw, bh = lb["box"] or [0, 0, srcw, srch]
                px = lb.get("px", 12)
                if lb.get("fill", True):
                    if lb.get("keep_edge"):
                        for dx in range(bw):
                            x = srcx + bx + dx
                            top = None
                            for yy in range(by, by + bh):
                                i = ((srcy + yy) * w + x) * 4
                                if rgba[i] > 200 and rgba[i + 1] > 200 and rgba[i + 2] > 200:
                                    top = yy
                                    break
                            if top is None:
                                continue
                            td.fill(w, rgba, x, srcy + top, 1, by + bh - top, tuple(lb["bg"]))
                    else:
                        td.fill(w, rgba, srcx + bx, srcy + by, bw, bh, tuple(lb["bg"]))
                lw, lh, alpha, _t = td.render_line(lb["text"], px, face="SimSun", aa=False)
                if lb.get("align") == "left":
                    tx = srcx + bx + 1
                else:
                    tx = srcx + bx + max(0, (bw - lw) // 2)
                ty = srcy + by + max(0, (bh - lh) // 2)
                td.blit_alpha(w, rgba, tx, ty, lw, lh, alpha, tuple(lb["fg"]), aa=False)
            page_cache[texid] = (w, h, rgba)
            modified[texid] = True
            os.makedirs(os.path.join(HERE, "crops", "zh"), exist_ok=True)
            prev = bytearray(srcw * srch * 4)
            for yy in range(srch):
                si = ((srcy + yy) * w + srcx) * 4
                prev[yy * srcw * 4:(yy + 1) * srcw * 4] = rgba[si:si + srcw * 4]
            open(os.path.join(HERE, "crops", "zh", name + ".png"), "wb").write(
                pngio.encode_png(srcw, srch, bytes(prev), level=6))
            print("label", name, "item", idx, "page", texid)
            continue

        body_top = job.get("body_top", 31)
        px = job.get("px", 13)
        pitch = job.get("pitch", 14)
        if px not in fonts:
            fonts[px] = Font(px)
        font = fonts[px]

        if texid not in page_cache:
            page_cache[texid] = list(C.page_rgba(_d, pages, texid))
        w, h, rgba = page_cache[texid]
        rgba = bytearray(rgba)

        if "bubble" in job:
            if texid not in page_cache:
                page_cache[texid] = list(C.page_rgba(_d, pages, texid))
            w, h, rgba = page_cache[texid]
            rgba = bytearray(rgba)
            seed = None
            if job["bubble"].get("auto"):
                best = None
                for cy in range(30, 200, 25):
                    for cx in range(30, 340, 25):
                        sd = (srcx + cx, srcy + cy)
                        i0 = (sd[1] * w + sd[0]) * 4
                        b0 = rgba[i0:i0 + 3]
                        st = [sd]
                        sn = set()
                        lo_x, hi_x, lo_y, hi_y = 10 ** 9, -1, 10 ** 9, -1
                        while st:
                            x, y = st.pop()
                            if (x, y) in sn or not (srcx <= x < srcx + srcw and srcy <= y < srcy + srch):
                                continue
                            i = (y * w + x) * 4
                            if abs(rgba[i] - b0[0]) > 40 or abs(rgba[i + 1] - b0[1]) > 40 or abs(rgba[i + 2] - b0[2]) > 40:
                                continue
                            sn.add((x, y))
                            if len(sn) > 120000:
                                break
                            lo_x, hi_x = min(lo_x, x), max(hi_x, x)
                            lo_y, hi_y = min(lo_y, y), max(hi_y, y)
                            st.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
                        bw_, bh_ = hi_x - lo_x + 1, hi_y - lo_y + 1
                        if 250 <= bw_ <= 430 and 110 <= bh_ <= 220:
                            score = len(sn)
                            if best is None or score > best[0]:
                                best = (score, sd)
                if not best:
                    print("SKIP (no bubble found)", name)
                    continue
                seed = best[1]
            else:
                sx0, sy0 = job["bubble"]["seed"]
                seed = (srcx + sx0, srcy + sy0)
            base = rgba[(seed[1] * w + seed[0]) * 4:(seed[1] * w + seed[0]) * 4 + 3]
            tol = job["bubble"].get("tol", 40)
            seen = set()
            stack = [seed]
            rows = {}
            xmin, xmax, ymin, ymax = 10 ** 9, -1, 10 ** 9, -1
            while stack:
                x, y = stack.pop()
                if (x, y) in seen or not (srcx <= x < srcx + srcw and srcy <= y < srcy + srch):
                    continue
                i = (y * w + x) * 4
                if abs(rgba[i] - base[0]) > tol or abs(rgba[i + 1] - base[1]) > tol or abs(rgba[i + 2] - base[2]) > tol:
                    continue
                seen.add((x, y))
                lo, hi = rows.get(y, (x, x))
                rows[y] = (min(lo, x), max(hi, x))
                xmin, xmax, ymin, ymax = min(xmin, x), max(xmax, x), min(ymin, y), max(ymax, y)
                stack.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
            for y, (lo, hi) in rows.items():
                td.fill(w, rgba, lo, y, hi - lo + 1, 1, tuple(base))
            tbox = job["bubble"].get("box")
            if tbox:
                bx0, by0 = srcx + tbox[0], srcy + tbox[1]
                bw, bh = tbox[2], tbox[3]
            else:
                bx0, by0 = xmin + 8, ymin + 8
                bw, bh = (xmax - 8) - bx0, (ymax - 6) - by0
            px = job.get("px", 12)
            pitch = job.get("pitch", 14)
            if px not in fonts:
                fonts[px] = Font(px)
            font = fonts[px]
            fg = tuple(job.get("fg", (0, 0, 0)))
            wrapped = []
            for para in job["paras"]:
                if para == "":
                    wrapped.append(None)
                else:
                    wrapped.extend(font.wrap(para, bw))
            total_h = len(wrapped) * pitch
            y = by0 + max(4, (bh - total_h) // 2)
            for line in wrapped:
                if line is None:
                    y += pitch
                    continue
                lw, lh, alpha, _t = td.render_line(line, px, face="SimSun", aa=False)
                td.blit_alpha(w, rgba, bx0, y, lw, lh, alpha, fg, aa=False)
                y += pitch
            if y > by0 + bh:
                print("WARNING bubble overflow", name, y, by0 + bh)
            page_cache[texid] = (w, h, rgba)
            modified[texid] = True
            os.makedirs(os.path.join(HERE, "crops", "zh"), exist_ok=True)
            prev = bytearray(srcw * srch * 4)
            for yy in range(srch):
                si = ((srcy + yy) * w + srcx) * 4
                prev[yy * srcw * 4:(yy + 1) * srcw * 4] = rgba[si:si + srcw * 4]
            open(os.path.join(HERE, "crops", "zh", name + ".png"), "wb").write(
                pngio.encode_png(srcw, srch, bytes(prev), level=6))
            print("bubble", name, "item", idx, "box", xmin, ymin, xmax, ymax, "page", texid)
            continue

        margin = job.get("mx", 3)
        bx0, by0 = srcx + margin, srcy + body_top
        bw, bh = srcw - 2 * margin, job.get("body_h", srch - body_top - 3)
        fg = tuple(job.get("fg", (0, 0, 0)))
        td.fill(w, rgba, bx0, by0, bw, bh, tuple(job.get("bg", (255, 255, 255))))
        y = by0 + TOP
        for para in job["paras"]:
            if para == "":
                y += pitch
                continue
            for line in font.wrap(para, bw - 2 * PAD_X):
                lw, lh, alpha, _top = td.render_line(line, px, face="SimSun", aa=False)
                td.blit_alpha(w, rgba, bx0 + PAD_X, y, lw, lh, alpha, fg, aa=False)
                y += pitch
        if y > by0 + bh:
            print("WARNING overflow", name, "y=%d limit=%d text=%r" % (y, by0 + bh, job["paras"][:1]))
        page_cache[texid] = (w, h, rgba)
        modified[texid] = True

        os.makedirs(os.path.join(HERE, "crops", "zh"), exist_ok=True)
        hh = min(body_top, 30)
        ch = bh + hh
        ctx = bytearray(bw * ch * 4)
        for yy in range(ch):
            si = ((by0 - hh + yy) * w + bx0) * 4
            ctx[yy * bw * 4:(yy + 1) * bw * 4] = rgba[si:si + bw * 4]
        open(os.path.join(HERE, "crops", "zh", name + ".png"), "wb").write(
            pngio.encode_png(bw, ch, bytes(ctx), level=6))
        print("painted", name, "item", idx, "page", texid)

    for texid in modified:
        p = pages[texid]
        orig_len = png_len(bytes(data), p)
        w, h, rgba = page_cache[texid]
        enc = pngio.encode_png(w, h, bytes(rgba), level=9)
        if len(enc) > orig_len:
            raise SystemExit("page %d: encoded %d > original %d" % (texid, len(enc), orig_len))
        data[p:p + orig_len] = bytes(enc) + b"\x00" * (orig_len - len(enc))
        print("page %d replaced: %d -> %d bytes (pad %d)" % (texid, orig_len, len(enc), orig_len - len(enc)))

    open(out, "wb").write(bytes(data))
    print("wrote", out, len(data))


if __name__ == "__main__":
    main()
