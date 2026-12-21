#!/usr/bin/env python3
"""The First Drop Picked the White Uniform.

One frame, no text: fresh laundry on a sagging line, sun still out on
the left, a slate cloud arriving on the right, and the very first
raindrop landing on the white school shirt while its owner glares up.

Standard library only (the grader sandbox has no PIL): a tiny RGB
framebuffer with rect/ellipse/polygon/line helpers, encoded as PNG
with zlib + struct.
"""

import os
import struct
import zlib
from pathlib import Path

W, H = 900, 600

SKY = (135, 196, 235)
SUN = (255, 205, 60)
CLOUD = (86, 102, 124)
CLOUD_DARK = (64, 78, 98)
GROUND = (112, 176, 92)
LINE = (60, 60, 66)
TOWEL = (250, 200, 40)
TROUSERS = (38, 52, 110)
SHIRT = (252, 252, 250)
SHIRT_SHADE = (214, 222, 232)
PEG_RED = (220, 40, 40)
PEG_WOOD = (196, 148, 92)
DROP = (30, 90, 200)
WET = (120, 165, 220)
SKIN = (240, 190, 150)
HAIR = (40, 32, 28)
DRESS = (20, 140, 140)
BASIN = (40, 90, 210)
SANDAL = (245, 130, 30)
INK = (30, 30, 34)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            row = y * self.w
            for x in range(max(0, x0), min(self.w, x1)):
                i = (row + x) * 3
                self.px[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                for x in range(int(a), int(b) + 1):
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, color, thick=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        r = thick // 2
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - r, y - r, x + r + 1, y + r + 1, color)

    def outline_rect(self, x0, y0, x1, y1, color, thick=4):
        self.line(x0, y0, x1, y0, color, thick)
        self.line(x1, y0, x1, y1, color, thick)
        self.line(x1, y1, x0, y1, color, thick)
        self.line(x0, y1, x0, y0, color, thick)

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            body = tag + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))


def sag_y(x):
    """Clothesline height at x: a gentle sag between the two poles."""
    t = (x - 60) / 780.0
    return int(120 + 46 * 4 * t * (1 - t))


def draw_scene(c):
    # Sky, sun (left, still shining), ground.
    c.rect(0, 470, W, H, GROUND)
    c.ellipse(110, 95, 52, 52, SUN)
    for dx, dy in [(0, -78), (0, 78), (-78, 0), (78, 0),
                   (-56, -56), (56, -56), (-56, 56), (56, 56)]:
        c.line(110 + dx * 3 // 4, 95 + dy * 3 // 4, 110 + dx, 95 + dy, SUN, 7)

    # Slate cloud arriving upper right.
    for cx, cy, rx, ry in [(700, 78, 120, 44), (640, 96, 84, 36),
                           (770, 96, 92, 38), (705, 112, 130, 34)]:
        c.ellipse(cx, cy, rx, ry, CLOUD)
    c.ellipse(705, 122, 120, 26, CLOUD_DARK)

    # Poles and sagging line.
    c.rect(52, 100, 66, 500, LINE)
    c.rect(834, 100, 848, 500, LINE)
    for x in range(60, 840):
        c.rect(x, sag_y(x), x + 2, sag_y(x) + 4, LINE)

    # Yellow towel (left).
    y = sag_y(150)
    c.rect(110, y + 4, 215, y + 150, TOWEL)
    c.rect(110, y + 118, 215, y + 134, (235, 120, 40))
    c.outline_rect(110, y + 4, 215, y + 150, INK, 4)
    c.rect(122, y - 12, 134, y + 16, PEG_WOOD)
    c.rect(192, y - 12, 204, y + 16, PEG_WOOD)

    # Navy trousers (middle-left).
    y = sag_y(320)
    c.polygon([(262, y + 4), (378, y + 4), (368, y + 190), (330, y + 190),
               (320, y + 84), (310, y + 190), (272, y + 190)], TROUSERS)
    c.line(262, y + 4, 378, y + 4, INK, 4)
    c.rect(274, y - 12, 286, y + 16, PEG_WOOD)
    c.rect(354, y - 12, 366, y + 16, PEG_WOOD)

    # White school shirt (central, largest).
    y = sag_y(520)
    c.polygon([(440, y + 26), (486, y + 4), (556, y + 4), (602, y + 26),
               (640, y + 96), (592, y + 116), (592, y + 216),
               (450, y + 216), (450, y + 116), (402, y + 96)], SHIRT)
    c.polygon([(486, y + 4), (521, y + 44), (556, y + 4),
               (540, y + 4), (521, y + 26), (502, y + 4)], SHIRT_SHADE)
    c.line(521, y + 44, 521, y + 216, SHIRT_SHADE, 4)
    for by in (80, 120, 160):
        c.ellipse(521, y + by, 5, 5, INK)
    c.line(450, y + 216, 592, y + 216, INK, 4)
    c.rect(496, y - 14, 510, y + 18, PEG_RED)      # the one red peg
    c.rect(548, y - 12, 560, y + 16, PEG_WOOD)

    # First drops: two falling, one landing on the shirt with a wet bloom.
    for dx, dy, r in [(660, 190, 13), (716, 238, 11)]:
        c.polygon([(dx, dy - r * 2), (dx - r, dy + r), (dx + r, dy + r)], DROP)
        c.ellipse(dx, dy + r // 2, r, r, DROP)
    c.ellipse(548, y + 108, 34, 26, WET)           # wet bloom on the shirt
    c.polygon([(548, y + 52), (532, y + 96), (564, y + 96)], DROP)
    c.ellipse(548, y + 92, 16, 16, DROP)

    # Owner, lower right: glare up at the cloud, last peg still pinched.
    c.polygon([(668, 600), (688, 452), (792, 452), (818, 600)], DRESS)
    c.line(700, 470, 636, 330, DRESS, 26)          # raised arm (sleeve)
    c.line(646, 352, 630, 312, SKIN, 18)           # forearm
    c.ellipse(628, 306, 15, 15, SKIN)              # pinching hand
    c.rect(620, 262, 632, 300, PEG_WOOD)           # last wooden peg
    c.line(786, 470, 838, 540, DRESS, 24)          # other arm down
    c.ellipse(842, 546, 14, 14, SKIN)
    c.polygon([(736, 536), (852, 536), (836, 592), (752, 592)], BASIN)
    c.ellipse(794, 536, 58, 13, (90, 140, 235))
    # Head: big, readable at thumbnail.
    c.ellipse(742, 392, 66, 72, SKIN)
    c.ellipse(742, 338, 68, 40, HAIR)
    c.ellipse(742, 316, 30, 24, HAIR)              # bun
    c.rect(676, 330, 690, 430, HAIR)
    c.rect(794, 330, 808, 430, HAIR)
    # Angled brows, eyes cut up-right toward the cloud.
    c.line(700, 384, 730, 396, INK, 7)
    c.line(784, 384, 754, 396, INK, 7)
    c.ellipse(716, 408, 13, 10, WHITE)
    c.ellipse(768, 408, 13, 10, WHITE)
    c.ellipse(722, 403, 6, 6, INK)
    c.ellipse(774, 403, 6, 6, INK)
    c.line(742, 414, 736, 432, INK, 4)             # nose
    c.line(716, 452, 762, 444, INK, 6)             # tight crooked mouth
    c.ellipse(692, 434, 12, 8, (245, 160, 140))    # cheek

    # Orange sandals below the line: the concrete yard detail.
    for sx in (300, 372):
        c.ellipse(sx + 30, 552, 36, 9, SANDAL)
        c.line(sx + 6, 550, sx + 30, 534, INK, 5)
        c.line(sx + 54, 550, sx + 30, 534, INK, 5)


def main():
    canvas = Canvas(W, H, SKY)
    draw_scene(canvas)
    out = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
    out.parent.mkdir(parents=True, exist_ok=True)
    data = canvas.png_bytes()
    out.write_bytes(data)
    print(f"wrote {out} {W}x{H} {len(data)} bytes")


if __name__ == "__main__":
    main()
