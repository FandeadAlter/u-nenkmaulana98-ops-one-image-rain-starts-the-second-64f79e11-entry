#!/usr/bin/env python3
"""The First Drop Picked the White Uniform.

One frame, no text: a sagging clothesline of just-hung laundry under a
still-sunny sky, one slate cloud arriving at the corner, and the very
first fat raindrop landing squarely on the crisp white school shirt --
while its owner, last peg still pinched in a raised hand and empty wash
basin in the other, stares up at the cloud that waited for this moment.

Drawn with PIL at 3x and downsampled with LANCZOS so the thick outlines
stay crisp at thumbnail size. Writes one PNG (<=1024x1024, <=1 MiB) to
/output/entry.png, or to $ENTRY_OUTPUT when that is set.
"""

import os

from PIL import Image, ImageDraw

W, H = 900, 600
SS = 3  # supersampling factor

INK = (30, 42, 56)          # thick outline colour
SKY = (141, 208, 240)
SUN = (255, 201, 60)
SUN_CORE = (255, 224, 130)
CLOUD = (70, 88, 107)       # slate
CLOUD_DARK = (52, 68, 86)
GRASS = (110, 190, 90)
GRASS_DARK = (88, 165, 72)
PATIO = (222, 205, 168)
TOWEL = (255, 205, 55)
TOWEL_STRIPE = (240, 140, 40)
TROUSERS = (38, 58, 110)    # navy
TROUSERS_DARK = (28, 44, 86)
SHIRT = (255, 255, 255)
SHIRT_SHADE = (214, 228, 240)
WET = (70, 120, 190)        # wet bloom on the white shirt
WET_DARK = (45, 90, 160)
DROP = (60, 140, 230)
DROP_LIGHT = (170, 220, 255)
SKIN = (243, 183, 140)
HAIR = (40, 32, 28)
OWNER_TOP = (20, 160, 150)  # teal
BASIN = (40, 110, 220)
BASIN_IN = (150, 200, 245)
PEG_WOOD = (222, 184, 120)
PEG_RED = (225, 45, 55)
SANDAL = (245, 120, 30)


def s(v):
    return v * SS


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def pts(coords):
    return [(s(x), s(y)) for x, y in coords]


def poly(d, coords, fill, width=7):
    d.polygon(pts(coords), fill=fill)
    d.line(pts(coords + [coords[0]]), fill=INK, width=s(width), joint="curve")


def ellipse(d, x0, y0, x1, y1, fill, width=7):
    d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=INK, width=s(width))


def line(d, coords, fill=INK, width=7):
    d.line(pts(coords), fill=fill, width=s(width), joint="curve")


def peg(d, cx, cy, colour=PEG_WOOD, h=34, w=13):
    """A clothespin clipped over the line at (cx, cy)."""
    d.rounded_rectangle(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2),
                        radius=s(4), fill=colour, outline=INK, width=s(4))
    line(d, [(cx, cy + 2), (cx, cy + h / 2 - 3)], fill=INK, width=3)


def teardrop(d, cx, cy, r, fill=DROP):
    """Fat raindrop: round belly below, point above. (cx, cy) is belly centre."""
    d.polygon(pts([(cx - r * 0.82, cy - r * 0.35), (cx, cy - r * 2.1),
                   (cx + r * 0.82, cy - r * 0.35)]), fill=fill)
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=fill)
    # outline: two curves meeting at the tip, around the belly
    import math
    outline = []
    for i in range(41):
        t = i / 40.0
        ang = math.pi * (0.72 + 1.56 * t)  # sweep around the belly
        outline.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    left = [(cx - r * 0.82, cy - r * 0.35), (cx - r * 0.45, cy - r * 1.25),
            (cx, cy - r * 2.1)]
    right = [(cx, cy - r * 2.1), (cx + r * 0.45, cy - r * 1.25),
             (cx + r * 0.82, cy - r * 0.35)]
    line(d, left + outline + right, fill=INK, width=5)
    # glossy highlight
    d.ellipse(box(cx - r * 0.55, cy - r * 0.45, cx - r * 0.15, cy + r * 0.25),
              fill=DROP_LIGHT)


def draw():
    img = Image.new("RGB", (s(W), s(H)), SKY)
    d = ImageDraw.Draw(img)

    # sun, top-left, still shining
    for ang in range(0, 360, 30):
        import math
        a = math.radians(ang)
        x0, y0 = 105 + 62 * math.cos(a), 95 + 62 * math.sin(a)
        x1, y1 = 105 + 86 * math.cos(a), 95 + 86 * math.sin(a)
        line(d, [(x0, y0), (x1, y1)], fill=SUN, width=11)
    ellipse(d, 45, 35, 165, 155, SUN, width=6)
    d.ellipse(box(68, 58, 142, 132), fill=SUN_CORE)

    # --- ground -------------------------------------------------------------
    d.rectangle(box(0, 492, W, H), fill=GRASS)
    line(d, [(0, 492), (W, 492)], width=6)
    poly(d, [(0, 600), (0, 528), (560, 512), (700, 600)], PATIO, width=5)
    for gx, gy in [(60, 560), (150, 580), (640, 545), (760, 575), (860, 540)]:
        line(d, [(gx, gy), (gx - 7, gy - 20)], fill=GRASS_DARK, width=5)
        line(d, [(gx + 10, gy), (gx + 16, gy - 22)], fill=GRASS_DARK, width=5)

    # --- the one slate cloud, upper right, just arriving --------------------
    for (x0, y0, x1, y1) in [(545, 55, 700, 150), (635, 25, 800, 145),
                             (735, 50, 895, 150)]:
        d.ellipse(box(x0, y0, x1, y1), fill=CLOUD)
    d.rectangle(box(575, 95, 880, 148), fill=CLOUD)
    # flat dark belly
    d.rounded_rectangle(box(560, 118, 890, 158), radius=s(20), fill=CLOUD_DARK)
    # outline the silhouette
    d.arc(box(545, 55, 700, 150), start=90, end=300, fill=INK, width=s(6))
    d.arc(box(635, 25, 800, 145), start=180, end=355, fill=INK, width=s(6))
    d.arc(box(735, 50, 895, 150), start=270, end=95, fill=INK, width=s(6))
    line(d, [(580, 156), (870, 156)], width=6)

    # --- clothesline, sagging under fresh laundry ---------------------------
    line_pts = [(8, 158), (160, 188), (320, 202), (480, 198), (640, 172),
                (790, 150)]
    line(d, line_pts, width=6)
    # left pole
    line(d, [(14, 150), (14, 520)], width=10)
    ellipse(d, 2, 138, 26, 162, PEG_WOOD, width=4)

    # --- yellow towel --------------------------------------------------------
    poly(d, [(78, 182), (232, 196), (228, 368), (82, 356)], TOWEL)
    line(d, [(80, 318), (230, 330)], fill=TOWEL_STRIPE, width=14)
    line(d, [(81, 338), (229, 350)], fill=TOWEL_STRIPE, width=8)
    peg(d, 105, 180)
    peg(d, 205, 192)

    # --- navy trousers --------------------------------------------------------
    poly(d, [(258, 198), (378, 204), (386, 420), (332, 422), (318, 300),
             (304, 422), (252, 420)], TROUSERS)
    d.rectangle(box(258, 198, 378, 232), fill=TROUSERS_DARK)
    line(d, [(258, 232), (378, 232)], width=5)
    line(d, [(318, 300), (318, 250)], fill=TROUSERS_DARK, width=5)
    peg(d, 282, 196)
    peg(d, 355, 200)

    # --- the big crisp white school shirt, centre stage ----------------------
    # sleeves first, angled out
    poly(d, [(428, 212), (372, 262), (404, 322), (446, 292)], SHIRT)
    poly(d, [(596, 206), (656, 250), (628, 314), (584, 288)], SHIRT)
    # body
    poly(d, [(424, 200), (600, 194), (612, 448), (414, 452)], SHIRT)
    # soft shade down one side so the white reads against the sky
    d.polygon(pts([(560, 196), (600, 194), (612, 448), (572, 449)]),
              fill=SHIRT_SHADE)
    line(d, [(424, 200), (600, 194), (612, 448), (414, 452), (424, 200)],
         width=7)
    # collar: two triangles and a V
    poly(d, [(468, 198), (512, 198), (490, 248)], SHIRT_SHADE, width=5)
    poly(d, [(512, 198), (556, 196), (534, 248)], SHIRT_SHADE, width=5)
    line(d, [(490, 248), (512, 272), (534, 248)], width=5)
    # button placket + buttons
    line(d, [(512, 272), (514, 446)], fill=SHIRT_SHADE, width=6)
    for by in (300, 345, 390, 428):
        ellipse(d, 506, by - 6, 518, by + 6, (180, 200, 220), width=3)
    # chest pocket
    d.rounded_rectangle(box(438, 300, 486, 352), radius=s(6), fill=SHIRT,
                        outline=INK, width=s(4))
    line(d, [(438, 316), (486, 316)], width=4)
    # the one red clothespin, holding the shirt's shoulder
    peg(d, 452, 196, colour=PEG_RED, h=44, w=17)
    peg(d, 580, 192)

    # --- THE first drop: landed on the white shirt ---------------------------
    # dark wet bloom spreading where it touched
    for (x0, y0, x1, y1) in [(468, 318, 560, 398), (492, 300, 576, 380),
                             (452, 340, 528, 410)]:
        d.ellipse(box(x0, y0, x1, y1), fill=WET)
    d.ellipse(box(488, 322, 548, 382), fill=WET_DARK)
    # the fat drop itself, belly just kissing the bloom
    teardrop(d, 516, 306, 30)

    # two smaller drops still in the air, falling from the cloud
    teardrop(d, 712, 222, 17)
    teardrop(d, 838, 212, 14)

    # --- orange rubber sandals under the line --------------------------------
    for sx, sy in [(296, 542), (396, 552)]:
        # flat elongated sole, toe to the right
        ellipse(d, sx, sy, sx + 92, sy + 24, SANDAL, width=6)
        d.ellipse(box(sx + 8, sy + 5, sx + 84, sy + 19), fill=(255, 165, 80))
        # Y-strap: two straps meeting at the toe post
        line(d, [(sx + 22, sy + 6), (sx + 58, sy + 12)], width=6)
        line(d, [(sx + 24, sy + 19), (sx + 58, sy + 12)], width=6)
        ellipse(d, sx + 54, sy + 8, sx + 64, sy + 17, SANDAL, width=3)

    # --- owner, lower-right foreground, face large ---------------------------
    # body (teal top), cropped by the frame edge
    poly(d, [(648, 600), (660, 492), (724, 452), (826, 452), (892, 500),
             (900, 600)], OWNER_TOP)
    # raised arm reaching for the line, last peg pinched in hand
    line(d, [(700, 486), (652, 330), (638, 238)], fill=OWNER_TOP, width=34)
    line(d, [(700, 486), (652, 330), (638, 238)], fill=INK, width=34)
    line(d, [(700, 486), (652, 330), (638, 238)], fill=OWNER_TOP, width=22)
    # bare forearm below the hand
    line(d, [(645, 318), (638, 242)], fill=INK, width=28)
    line(d, [(645, 318), (638, 242)], fill=SKIN, width=17)
    # hand + the last wooden peg between finger and thumb
    ellipse(d, 612, 196, 664, 248, SKIN, width=6)
    peg(d, 638, 190, h=46, w=16)
    line(d, [(622, 214), (640, 200)], width=6)   # pinching fingers
    line(d, [(652, 216), (642, 202)], width=6)

    # other arm down to the empty blue wash basin
    line(d, [(676, 520), (612, 548)], fill=INK, width=32)
    line(d, [(676, 520), (612, 548)], fill=OWNER_TOP, width=20)
    # basin: empty, rim toward viewer
    poly(d, [(478, 532), (648, 532), (622, 596), (504, 596)], BASIN)
    ellipse(d, 470, 512, 656, 556, BASIN_IN, width=7)
    d.ellipse(box(498, 522, 628, 548), fill=(220, 240, 255))
    # hand gripping the basin rim
    ellipse(d, 596, 524, 644, 566, SKIN, width=6)
    line(d, [(608, 532), (606, 552)], width=5)
    line(d, [(624, 532), (624, 554)], width=5)

    # head
    ellipse(d, 668, 272, 862, 470, SKIN, width=8)
    # ears
    ellipse(d, 652, 362, 686, 404, SKIN, width=6)
    ellipse(d, 846, 362, 878, 404, SKIN, width=6)
    # hair cap
    d.pieslice(box(664, 258, 866, 420), start=180, end=360, fill=HAIR)
    d.arc(box(664, 258, 866, 420), start=180, end=360, fill=INK, width=s(7))
    line(d, [(668, 340), (730, 312), (800, 318), (862, 340)], fill=HAIR,
         width=16)

    # angled brows, slanted up toward the cloud in disbelief
    line(d, [(700, 356), (748, 338)], width=11)
    line(d, [(786, 336), (834, 352)], width=11)
    # eyes wide, pupils rolled up at the cloud
    ellipse(d, 702, 362, 750, 404, (255, 255, 255), width=5)
    ellipse(d, 786, 360, 834, 402, (255, 255, 255), width=5)
    d.ellipse(box(722, 362, 746, 386), fill=INK)
    d.ellipse(box(806, 360, 830, 384), fill=INK)
    # nose
    line(d, [(768, 386), (758, 416), (776, 420)], width=6)
    # tight crooked mouth: a flat wavy line, one corner dragged down
    line(d, [(716, 444), (742, 436), (766, 446), (790, 436), (816, 448)],
         width=8)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    draw().save(out, "PNG", optimize=True)


if __name__ == "__main__":
    main()
