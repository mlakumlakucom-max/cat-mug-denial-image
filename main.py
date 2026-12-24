#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Draws a 1024x1024 PNG with nothing but the Python standard library:
a wide-eyed, totally innocent orange cat sitting calmly beside a
freshly toppled coffee mug. No text anywhere in the image.
"""

import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def _clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def hline(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = _clamp(int(x0), 0, W - 1)
    x1 = _clamp(int(x1), 0, W - 1)
    if x1 < x0:
        x0, x1 = x1, x0
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        hline(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        hline(y, cx - dx, cx + dx, c)


def ellipse_alpha(cx, cy, rx, ry, c, a):
    """Blend an ellipse over the buffer (soft shadows, blush)."""
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        x0 = _clamp(int(cx - dx), 0, W - 1)
        x1 = _clamp(int(cx + dx), 0, W - 1)
        # fade toward the rim so the edge stays soft
        row_a = a * (1.0 - 0.45 * abs(t))
        i = (y * W + x0) * 3
        for _ in range(x0, x1 + 1):
            buf[i] = int(buf[i] * (1 - row_a) + c[0] * row_a)
            buf[i + 1] = int(buf[i + 1] * (1 - row_a) + c[1] * row_a)
            buf[i + 2] = int(buf[i + 2] * (1 - row_a) + c[2] * row_a)
            i += 3


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def polygon(points, c):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(y, xs[i], xs[i + 1], c)


def thick_line(x0, y0, x1, y1, r, c):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist / max(1.0, r * 0.45)))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, c)


def polyline(points, r, c):
    for i in range(len(points) - 1):
        thick_line(points[i][0], points[i][1],
                   points[i + 1][0], points[i + 1][1], r, c)


def arc(cx, cy, rx, ry, a0, a1, r, c):
    pts = []
    steps = 40
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, r, c)


def gradient(y0, y1, top, bottom, x0=0, x1=None):
    if x1 is None:
        x1 = W - 1
    for y in range(max(0, y0), min(H, y1 + 1)):
        t = (y - y0) / max(1, y1 - y0)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        hline(y, x0, x1, c)


# ---------------------------------------------------------------- palette
CREAM = (252, 236, 205)
WALL_TOP = (253, 231, 196)
WALL_BOT = (244, 199, 148)
TILE = (214, 138, 96)
TILE_D = (196, 118, 78)
WOOD_TOP = (176, 112, 62)
WOOD_BOT = (138, 82, 42)
WOOD_LINE = (116, 66, 34)
OUTLINE = (92, 48, 26)
FUR = (240, 140, 52)
FUR_LIGHT = (250, 172, 92)
FUR_DARK = (205, 102, 34)
CHEST = (255, 238, 214)
PINK = (244, 150, 150)
NOSE = (226, 104, 116)
COFFEE = (74, 42, 24)
COFFEE_L = (110, 66, 36)
MUG = (198, 52, 48)
MUG_D = (158, 36, 36)
MUG_L = (226, 96, 84)
TEAL = (38, 128, 124)
GOLD = (244, 190, 64)
WHITE = (255, 252, 246)
BLACK = (34, 24, 20)


def draw_kitchen():
    gradient(0, 700, WALL_TOP, WALL_BOT)
    # terracotta tile backsplash
    rect(0, 548, W - 1, 702, TILE)
    for y in (586, 624, 662):
        rect(0, y, W - 1, y + 3, TILE_D)
    for x in range(40, W, 128):
        rect(x, 548, x + 3, 702, TILE_D)
    rect(0, 544, W - 1, 550, (170, 100, 66))

    # window, upper right: morning light, the scene of the crime is lit
    rect(706, 66, 962, 400, (150, 96, 58))
    gradient(82, 384, (255, 232, 172), (255, 204, 138), 722, 946)
    # repaint frame + muntins over the window gradient
    rect(706, 66, 962, 82, (150, 96, 58))
    rect(706, 384, 962, 400, (150, 96, 58))
    rect(706, 66, 722, 400, (150, 96, 58))
    rect(946, 66, 962, 400, (150, 96, 58))
    rect(826, 82, 840, 384, (150, 96, 58))
    rect(722, 224, 946, 238, (150, 96, 58))
    circle(884, 150, 40, (255, 244, 196))          # sun
    ellipse(782, 150, 52, 20, (255, 240, 210))     # cloud
    ellipse(818, 138, 36, 16, (255, 240, 210))
    polygon([(722, 384), (722, 348), (790, 316), (858, 348), (858, 384)],
            (240, 176, 110))                       # distant rooftops
    polygon([(842, 384), (842, 356), (902, 328), (946, 352), (946, 384)],
            (232, 162, 98))
    rect(706, 384, 962, 400, (150, 96, 58))        # sill over roof bases
    # little plant on the sill
    polygon([(752, 384), (796, 384), (788, 344), (760, 344)], (178, 84, 56))
    for dx, dy, r in ((-16, -52, 17), (0, -66, 19), (16, -50, 16),
                      (-7, -40, 14), (9, -38, 13)):
        circle(774 + dx, 344 + dy, r, (92, 150, 84))

    # pendant lamp, upper left
    rect(150, 0, 156, 96, OUTLINE)
    polygon([(96, 168), (210, 168), (172, 96), (134, 96)], TEAL)
    polygon([(96, 168), (210, 168), (200, 184), (106, 184)], (28, 104, 100))
    circle(153, 196, 22, (255, 230, 150))
    ellipse_alpha(153, 210, 120, 60, (255, 226, 150), 0.20)

    # shelf with jars, mid left (kept clear of the cat's ear)
    rect(40, 330, 232, 344, (150, 96, 58))
    rect(58, 344, 70, 372, (128, 80, 48))
    rect(196, 344, 208, 372, (128, 80, 48))
    for x, w, h, c in ((56, 48, 70, (226, 176, 110)),
                       (118, 42, 54, (196, 120, 84)),
                       (172, 48, 80, (240, 206, 150))):
        rect(x, 330 - h, x + w, 330, c)
        rect(x - 3, 330 - h - 12, x + w + 3, 330 - h, (128, 80, 48))

    # wooden table the whole drama sits on
    gradient(702, H - 1, WOOD_TOP, WOOD_BOT)
    rect(0, 702, W - 1, 712, (198, 132, 76))
    for y in (782, 866, 950):
        rect(0, y, W - 1, y + 4, WOOD_LINE)
    for x, y in ((120, 740), (430, 824), (860, 742), (240, 908),
                 (700, 982), (90, 990)):
        ellipse(x, y, 34, 7, (150, 94, 50))        # wood knots / grain


def draw_cat():
    # soft shadow under the suspect
    ellipse_alpha(392, 902, 268, 52, (70, 38, 18), 0.35)

    # tail curled around the left side, tip flicking up innocently
    tail = [(212, 856), (128, 838), (92, 772), (104, 700), (150, 648)]
    polyline(tail, 40, OUTLINE)
    polyline(tail, 33, FUR)
    for x, y in ((104, 742), (122, 688)):
        thick_line(x - 26, y + 10, x + 24, y - 14, 10, FUR_DARK)
    circle(150, 648, 30, FUR_LIGHT)

    # haunches + body
    ellipse(222, 790, 104, 128, OUTLINE)
    ellipse(222, 788, 96, 120, FUR)
    ellipse(560, 790, 104, 128, OUTLINE)
    ellipse(560, 788, 96, 120, FUR)
    ellipse(392, 700, 212, 252, OUTLINE)
    ellipse(392, 696, 203, 243, FUR)
    ellipse(392, 738, 128, 178, CHEST)             # cream chest / belly

    # body stripes peeking at the sides
    for sx, sy in ((212, 640), (204, 712), (572, 640), (580, 712)):
        arc(sx, sy, 34, 52, -1.1, 1.1, 9, FUR_DARK)

    # front legs, planted neatly together like a good cat
    for lx in (322, 462):
        ellipse(lx, 812, 52, 104, OUTLINE)
        ellipse(lx, 810, 44, 96, FUR_LIGHT)
    # paws
    for px in (322, 462):
        ellipse(px, 902, 62, 34, OUTLINE)
        ellipse(px, 900, 55, 28, CHEST)
        for dx in (-20, 0, 20):
            thick_line(px + dx, 884, px + dx, 904, 4, (196, 150, 110))

    # ears
    for pts, inner in (
            ([(238, 300), (252, 128), (386, 214)], [(272, 272), (282, 178), (348, 224)]),
            ([(546, 300), (532, 128), (398, 214)], [(512, 272), (502, 178), (436, 224)])):
        polygon(pts, OUTLINE)
        cx = sum(p[0] for p in pts) / 3
        cy = sum(p[1] for p in pts) / 3
        shrunk = [(cx + (x - cx) * 0.88, cy + (y - cy) * 0.88) for x, y in pts]
        polygon(shrunk, FUR)
        polygon(inner, PINK)

    # head
    ellipse(392, 384, 202, 188, OUTLINE)
    ellipse(392, 380, 194, 180, FUR)
    # cheek fluff
    polygon([(212, 430), (158, 470), (224, 500)], FUR)
    polygon([(572, 430), (626, 470), (560, 500)], FUR)
    # cream muzzle
    ellipse(392, 478, 112, 72, CHEST)

    # forehead stripes
    for dx, tilt in ((-58, -14), (0, 0), (58, 14)):
        thick_line(392 + dx, 216, 392 + dx + tilt, 282, 11, FUR_DARK)
    # cheek stripes
    for sx, sy, ex, ey in ((228, 408, 282, 424), (232, 452, 284, 456),
                           (556, 408, 502, 424), (552, 452, 500, 456)):
        thick_line(sx, sy, ex, ey, 8, FUR_DARK)

    # raised brows: who, me?
    arc(316, 322, 52, 34, math.pi * 1.15, math.pi * 1.85, 8, FUR_DARK)
    arc(468, 322, 52, 34, math.pi * 1.15, math.pi * 1.85, 8, FUR_DARK)

    # enormous innocent eyes, pupils slid sideways toward the mug
    for ex in (316, 468):
        ellipse(ex, 386, 56, 70, OUTLINE)
        ellipse(ex, 386, 50, 64, WHITE)
        ellipse(ex + 20, 396, 30, 40, (122, 74, 34))   # iris
        ellipse(ex + 22, 398, 19, 30, BLACK)           # pupil
        circle(ex + 12, 374, 10, WHITE)                # highlights
        circle(ex + 30, 420, 5, WHITE)

    # nose + tiny mouth
    polygon([(368, 462), (416, 462), (392, 490)], NOSE)
    thick_line(392, 490, 392, 506, 5, OUTLINE)
    arc(372, 500, 22, 16, 0.15 * math.pi, 0.95 * math.pi, 5, OUTLINE)
    arc(412, 500, 22, 16, 0.05 * math.pi, 0.85 * math.pi, 5, OUTLINE)

    # blush
    ellipse_alpha(262, 486, 36, 20, PINK, 0.45)
    ellipse_alpha(522, 486, 36, 20, PINK, 0.45)

    # whiskers
    for sx, sy, ex, ey in ((300, 470, 176, 442), (298, 492, 180, 496),
                           (302, 512, 196, 546), (484, 470, 608, 442),
                           (486, 492, 604, 496), (482, 512, 588, 546)):
        thick_line(sx, sy + 3, ex, ey + 3, 4, (196, 130, 80))
        thick_line(sx, sy, ex, ey, 4, WHITE)

    # collar + bell
    arc(392, 520, 150, 92, 0.12 * math.pi, 0.88 * math.pi, 17, TEAL)
    circle(392, 618, 27, OUTLINE)
    circle(392, 616, 22, GOLD)
    thick_line(376, 626, 408, 626, 5, (176, 128, 36))
    circle(392, 634, 5, (176, 128, 36))


def draw_spill_and_mug():
    # coffee puddle spreading from the mug toward the cat's paw
    ellipse_alpha(742, 884, 250, 46, (70, 38, 18), 0.30)   # mug shadow
    for cx, cy, rx, ry in ((700, 862, 190, 44), (836, 848, 130, 38),
                           (586, 846, 96, 30), (760, 902, 170, 34),
                           (640, 896, 110, 28)):
        ellipse(cx, cy, rx, ry, COFFEE)
    for cx, cy, rx, ry in ((700, 854, 150, 30), (820, 842, 92, 24)):
        ellipse(cx, cy, rx, ry, COFFEE_L)
    ellipse(668, 846, 64, 13, (146, 96, 56))               # glossy sheen
    # stray droplets + one accusing splash near the paw
    for x, y, r in ((512, 884, 13), (548, 922, 10), (486, 928, 8),
                    (946, 906, 12), (976, 862, 9), (612, 948, 9),
                    (880, 946, 8), (528, 842, 7)):
        ellipse(x, y, r + 5, max(4, r - 3), COFFEE)

    # faint wisps of steam still rising from the spill (soft, thin, wavy;
    # drawn before the mug so the mug overlaps them naturally)
    for x0, phase in ((618, 0.0), (806, 1.6)):
        pts = [(x0 + 20 * math.sin(i / 1.9 + phase), 812 - i * 24)
               for i in range(6)]
        polyline(pts, 5, (238, 214, 184))
        polyline(pts, 2, (252, 240, 218))

    # handle, sticking up off the fallen mug; the mug body drawn next
    # covers its lower half so it reads as attached, not floating
    ellipse(820, 622, 74, 50, OUTLINE)
    ellipse(820, 622, 67, 43, MUG_D)
    ellipse(820, 622, 46, 24, TILE)

    # mug body, tipped on its side, mouth toward the cat
    polygon([(694, 668), (876, 612), (908, 762), (720, 828)], OUTLINE)
    polygon([(702, 676), (868, 622), (898, 754), (726, 818)], MUG)
    # base of the mug
    ellipse(886, 688, 34, 78, OUTLINE)
    ellipse(886, 688, 27, 70, MUG_D)
    ellipse(886, 688, 16, 52, (132, 28, 28))
    # glossy highlight stripe along the body
    polygon([(742, 682), (852, 640), (862, 676), (752, 720)], MUG_L)
    # cream band near the base
    polygon([(838, 632), (868, 622), (898, 754), (868, 764)], CREAM)

    # the open mouth of the mug, last of the coffee dribbling out
    ellipse(708, 748, 44, 86, OUTLINE)
    ellipse(708, 748, 37, 78, CREAM)
    ellipse(712, 748, 28, 66, COFFEE)
    ellipse(716, 726, 16, 34, COFFEE_L)
    thick_line(692, 818, 678, 862, 9, COFFEE)
    circle(676, 868, 10, COFFEE)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw_kitchen()
    draw_cat()
    draw_spill_and_mug()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path)
    print(path)


if __name__ == "__main__":
    main()
