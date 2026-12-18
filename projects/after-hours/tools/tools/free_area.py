"""free_area.py -- locate unused rectangles on GameMaker texture pages.

The TPAG chunk lists every sprite region placed on a texture page.  Any area
of a page that no TPAG item covers is safe to draw into (e.g. to stamp CJK
glyph sprites for the font we want to re-use).

Layout in data.win (verified against the file):
    TPAG chunk at 3849712 : b'TPAG' + u32 len(103384) + u32 count(3976)
    u32 pointer table     : starts at 3849724, one pointer per item
    item records          : first at 3865628, 22 bytes each, '<11H'
        srcx, srcy, srcw, srch, tx, ty, tw, th, bw, bh, texid

Public API:
    find_free_rect(texid, need_w, need_h, page_w=2048, page_h=2048,
                   ignore_item=None, margin=0) -> (x, y) | None
    items_for(texid)        -> list of TpagItem on that page
    load_items(path=...)    -> list of all TpagItem (cached)

CLI:
    python tools/free_area.py
        finds 512x1024 and 1024x1024 holes on pages 0, 2 and 7.
"""

import os
import struct
import sys
import time

DATA_WIN = r"__STEAM_DIR__\steamapps\common\After Hours\data.win"

TPAG_OFF = 3849712
TPAG_COUNT_OFF = TPAG_OFF + 8
TPAG_PTRS_OFF = TPAG_OFF + 12
ITEM_SIZE = 22
ITEM_FMT = "<11H"
ITEM_FIELDS = ("srcx", "srcy", "srcw", "srch", "tx", "ty", "tw", "th",
               "bw", "bh", "texid")

BLOCK = 8            # occupancy granularity in pixels


class TpagItem:
    __slots__ = ("offset",) + ITEM_FIELDS

    def __init__(self, offset, values):
        self.offset = offset
        for name, value in zip(ITEM_FIELDS, values):
            setattr(self, name, value)

    @property
    def rect(self):
        return self.srcx, self.srcy, self.srcw, self.srch

    def __repr__(self):
        return ("TpagItem(off=0x%X, %dx%d at (%d,%d), texid=%d)"
                % (self.offset, self.srcw, self.srch, self.srcx, self.srcy,
                   self.texid))


_ITEMS = None


def load_items(path=DATA_WIN, force=False):
    """Read the whole TPAG item table once and cache it."""
    global _ITEMS
    if _ITEMS is not None and not force:
        return _ITEMS
    items = []
    with open(path, "rb") as f:
        f.seek(TPAG_OFF)
        head = f.read(12)
        if head[:4] != b"TPAG":
            raise ValueError("no TPAG chunk at offset %d (found %r)"
                             % (TPAG_OFF, head[:4]))
        _length, count = struct.unpack("<II", head[4:12])
        f.seek(TPAG_PTRS_OFF)
        ptrs = struct.unpack("<%dI" % count, f.read(4 * count))
        for ptr in ptrs:
            f.seek(ptr)
            body = f.read(ITEM_SIZE)
            if len(body) != ITEM_SIZE:
                raise ValueError("short TPAG item at 0x%X" % ptr)
            items.append(TpagItem(ptr, struct.unpack(ITEM_FMT, body)))
    _ITEMS = items
    return items


def items_for(texid, path=DATA_WIN):
    """All TPAG items that live on texture page `texid`."""
    return [it for it in load_items(path) if it.texid == texid]


# --------------------------------------------------------------------------
# occupancy grid + search
# --------------------------------------------------------------------------

def _grid_dims(page_w, page_h):
    return (page_w + BLOCK - 1) // BLOCK, (page_h + BLOCK - 1) // BLOCK


def build_occupancy(texid, page_w=2048, page_h=2048, ignore_item=None,
                    margin=0, items=None):
    """Return (occ_rows, gw, gh) where occ_rows[y][x] is 1 if block is used.

    `ignore_item` is either one item offset or an iterable of offsets; those
    items are treated as free (used to re-claim the font's own region).
    `margin` grows every occupied rectangle by that many pixels, giving a
    safety gutter against texture filtering bleeding.
    """
    if items is None:
        items = load_items()
    gw, gh = _grid_dims(page_w, page_h)
    zero_row = bytes(gw)
    occ = [bytearray(zero_row) for _ in range(gh)]

    if ignore_item is None:
        ignore = ()
    elif isinstance(ignore_item, int):
        ignore = (ignore_item,)
    else:
        ignore = tuple(ignore_item)

    used = 0
    for it in items:
        if it.texid != texid or it.offset in ignore:
            continue
        x0 = it.srcx - margin
        y0 = it.srcy - margin
        x1 = it.srcx + it.srcw + margin
        y1 = it.srcy + it.srch + margin
        # clamp to the page
        if x0 < 0:
            x0 = 0
        if y0 < 0:
            y0 = 0
        if x1 > page_w:
            x1 = page_w
        if y1 > page_h:
            y1 = page_h
        if x1 <= x0 or y1 <= y0:
            continue
        bx0 = x0 // BLOCK
        by0 = y0 // BLOCK
        bx1 = (x1 + BLOCK - 1) // BLOCK
        by1 = (y1 + BLOCK - 1) // BLOCK
        if bx1 > gw:
            bx1 = gw
        if by1 > gh:
            by1 = gh
        if bx1 <= bx0 or by1 <= by0:
            continue
        fill = b"\x01" * (bx1 - bx0)
        for by in range(by0, by1):
            occ[by][bx0:bx1] = fill
        used += 1
    return occ, gw, gh


def _first_fit(occ, gw, gh, bw, bh):
    """Left-most, top-most placement of a bw x bh block rectangle."""
    max_x = gw - bw
    if max_x < 0:
        return None
    streak = [0] * (max_x + 1)       # consecutive rows where run >= bw
    for y in range(gh):
        row = occ[y]
        runs = [0] * gw
        r = 0
        for x in range(gw - 1, -1, -1):
            if row[x]:
                r = 0
            else:
                r += 1
            runs[x] = r
        for x in range(max_x + 1):
            streak[x] = streak[x] + 1 if runs[x] >= bw else 0
        if y >= bh - 1:
            for x in range(max_x + 1):
                if streak[x] >= bh:
                    return x * BLOCK, (y - bh + 1) * BLOCK
    return None


def find_free_rect(texid, need_w, need_h, page_w=2048, page_h=2048,
                   ignore_item=None, margin=0, items=None):
    """Find an unused need_w x need_h rectangle on texture page `texid`.

    Returns the top-left corner (x, y) in page pixels, or None if the page
    has no such hole.  The returned rectangle is guaranteed (checked against
    the raw TPAG rectangles, not just the 8x8 grid) not to overlap any other
    sprite region.
    """
    if need_w <= 0 or need_h <= 0:
        raise ValueError("need_w/need_h must be positive")
    if need_w > page_w or need_h > page_h:
        return None
    bw = (need_w + BLOCK - 1) // BLOCK
    bh = (need_h + BLOCK - 1) // BLOCK
    occ, gw, gh = build_occupancy(texid, page_w, page_h, ignore_item,
                                  margin, items=items)
    pos = _first_fit(occ, gw, gh, bw, bh)
    if pos is None:
        return None
    x, y = pos

    # --- hard verification against the exact TPAG rectangles ---------------
    if items is None:
        items = load_items()
    if ignore_item is None:
        ignore = ()
    elif isinstance(ignore_item, int):
        ignore = (ignore_item,)
    else:
        ignore = tuple(ignore_item)
    for it in items:
        if it.texid != texid or it.offset in ignore:
            continue
        ix0 = it.srcx - margin
        iy0 = it.srcy - margin
        ix1 = it.srcx + it.srcw + margin
        iy1 = it.srcy + it.srch + margin
        if x < ix1 and ix0 < x + need_w and y < iy1 and iy0 < y + need_h:
            raise AssertionError(
                "internal error: found rect %dx%d at (%d,%d) overlaps %r"
                % (need_w, need_h, x, y, it))
    return x, y


def largest_free_rect(texid, page_w=2048, page_h=2048, ignore_item=None,
                      margin=0, items=None):
    """Return (x, y, w, h) of the largest axis-aligned unused rectangle.

    Sizes are rounded down to the 8x8 block grid and the search is the
    classic maximal-rectangle-in-a-histogram sweep.  Returns None if the page
    is completely full.
    """
    occ, gw, gh = build_occupancy(texid, page_w, page_h, ignore_item,
                                  margin, items=items)
    heights = [0] * gw
    best = (0, 0, 0, 0)            # area, x, y, w, h -> squeezed below
    best_area = 0
    for y in range(gh):
        row = occ[y]
        for x in range(gw):
            heights[x] = 0 if row[x] else heights[x] + 1
        stack = []                 # (start_x, height), increasing height
        for x in range(gw + 1):
            cur = heights[x] if x < gw else 0
            start = x
            while stack and stack[-1][1] >= cur:
                sx, sh = stack.pop()
                area = sh * (x - sx)
                if area > best_area:
                    best_area = area
                    best = (sx, y - sh + 1, x - sx, sh)
                start = sx
            if not stack or stack[-1][1] < cur:
                stack.append((start, cur))
    if best_area == 0:
        return None
    x, y, w, h = best
    return x * BLOCK, y * BLOCK, w * BLOCK, h * BLOCK


# --------------------------------------------------------------------------
# reporting helpers
# --------------------------------------------------------------------------

def page_stats(texid, page_w=2048, page_h=2048, items=None, ignore_item=None):
    """Return (n_items, occupied_pixels, free_pixels) for one page."""
    if items is None:
        items = load_items()
    n = sum(1 for it in items if it.texid == texid)
    occ, gw, gh = build_occupancy(texid, page_w, page_h, ignore_item,
                                  items=items)
    used_blocks = sum(sum(row) for row in occ)
    covered = used_blocks * BLOCK * BLOCK
    total = gw * BLOCK * gh * BLOCK
    return n, covered, total - covered


def selftest():
    """Exercise the finder on synthetic pages (positive and negative cases)."""
    def mkitems(rects):
        return [TpagItem(0x1000 + i * ITEM_SIZE,
                         (x, y, w, h, 0, 0, w, h, w, h, texid))
                for i, (x, y, w, h, texid) in enumerate(rects)]

    # page 256x256, one solid 64x64 sprite in the top-left corner
    its = mkitems([(0, 0, 64, 64, 0)])
    assert find_free_rect(0, 32, 32, 256, 256, items=its) == (64, 0)
    assert find_free_rect(0, 256, 256, 256, 256, items=its) is None
    # ignoring that item frees the whole page
    assert find_free_rect(0, 256, 256, 256, 256, ignore_item=its[0].offset,
                          items=its) == (0, 0)
    # ignoring a tuple works too
    assert find_free_rect(0, 256, 256, 256, 256,
                          ignore_item=(its[0].offset,), items=its) == (0, 0)
    # a row of sprites leaves a 64px strip free at the bottom
    its2 = mkitems([(x, 0, 64, 192, 0) for x in range(0, 256, 64)])
    assert find_free_rect(0, 64, 64, 256, 256, items=its2) == (0, 192)
    assert find_free_rect(0, 64, 65, 256, 256, items=its2) is None
    # wrong page id sees nothing
    assert find_free_rect(1, 64, 64, 256, 256, items=its2) == (0, 0)
    # margin shrinks the usable area
    assert find_free_rect(0, 64, 64, 256, 256, items=its2, margin=64) is None
    # largest rect picks the big hole, not the narrow ones
    assert largest_free_rect(0, 256, 256, items=its2) == (0, 192, 256, 64)
    print("free_area selftest: all checks passed")


def main():
    if "--selftest" in sys.argv[1:]:
        selftest()
        return 0

    texids = (0, 2, 7)
    sizes = ((512, 1024), (1024, 1024))
    all_items = load_items()
    print("TPAG: %d items, %d texture pages referenced"
          % (len(all_items), len({it.texid for it in all_items})))
    print("%-6s %-11s %-16s %-10s %s"
          % ("texid", "size", "position", "time_s", "notes"))
    print("-" * 78)
    failures = 0
    for texid in texids:
        items = [it for it in all_items if it.texid == texid]
        n, covered, free = page_stats(texid, items=items)
        hole = largest_free_rect(texid, items=items)
        print("page %d: %d items, %.2f%% occupied, largest unused rect %s"
              % (texid, n, 100.0 * covered / (2048 * 2048),
                 ("%dx%d at (%d,%d)" % (hole[2], hole[3], hole[0], hole[1]))
                 if hole else "none"))
        for need_w, need_h in sizes:
            t0 = time.perf_counter()
            pos = find_free_rect(texid, need_w, need_h, items=items)
            dt = time.perf_counter() - t0
            if pos is None:
                failures += 1
                print("%-6d %-11s %-16s %-10.3f %s"
                      % (texid, "%dx%d" % (need_w, need_h), "NONE", dt,
                         "no such hole on this page"))
            else:
                print("%-6d %-11s %-16s %-10.3f %s"
                      % (texid, "%dx%d" % (need_w, need_h),
                         "(%d, %d)" % pos, dt, "ok"))
    print("-" * 78)
    if failures:
        print("RESULT: %d request(s) could not be satisfied" % failures)
        return 1
    print("RESULT: every requested rectangle found a free spot")
    return 0


if __name__ == "__main__":
    sys.exit(main())
