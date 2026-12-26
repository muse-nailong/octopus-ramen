#!/usr/bin/env python3
"""A focused octopus chef running a whole ramen kitchen with eight arms.

Pure standard library: the scene is rasterised by hand into an RGB buffer
and written out as a PNG with zlib + struct. No text anywhere.
"""
import math
import os
import struct
import zlib

SIZE = 1024
assert SIZE <= 1024

W = H = SIZE
buf = bytearray(W * H * 3)


def span(y, x1, x2, color):
    if y < 0 or y >= H:
        return
    x1 = max(0, int(x1)); x2 = min(W - 1, int(x2))
    if x2 < x1:
        return
    i = (y * W + x1) * 3
    n = x2 - x1 + 1
    buf[i:i + n * 3] = bytes(color) * n


def rect(x1, y1, x2, y2, color):
    for y in range(int(y1), int(y2) + 1):
        span(y, x1, x2, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def rrect(x1, y1, x2, y2, r, color):
    rect(x1 + r, y1, x2 - r, y2, color)
    rect(x1, y1 + r, x2, y2 - r, color)
    for cx, cy in ((x1 + r, y1 + r), (x2 - r, y1 + r),
                   (x1 + r, y2 - r), (x2 - r, y2 - r)):
        circle(cx, cy, r, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], color)


def thick_line(p1, p2, width, color):
    dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    steps = max(1, int(dist / max(2, width / 3)))
    for i in range(steps + 1):
        t = i / steps
        circle(p1[0] + (p2[0] - p1[0]) * t,
               p1[1] + (p2[1] - p1[1]) * t, width / 2, color)


def polyline(points, width, color):
    for a, b in zip(points, points[1:]):
        thick_line(a, b, width, color)


def bezier(p0, p1, p2, n=28):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def arc(cx, cy, rx, ry, a1, a2, width, color, n=36):
    pts = [(cx + rx * math.cos(a1 + (a2 - a1) * i / n),
            cy + ry * math.sin(a1 + (a2 - a1) * i / n)) for i in range(n + 1)]
    polyline(pts, width, color)


# ---- palette -------------------------------------------------------------
INK = (43, 32, 48)
OCTO = (244, 114, 116)
OCTO_DARK = (219, 84, 96)
OCTO_LIGHT = (255, 170, 158)
CREAM = (255, 241, 214)
WOOD = (146, 90, 52)
WOOD_DARK = (104, 60, 36)
WOOD_LIGHT = (196, 132, 76)

# ---- background: warm kitchen wall ---------------------------------------
for y in range(H):
    t = y / H
    color = (int(38 + 92 * t), int(44 + 52 * t), int(74 - 18 * t))
    span(y, 0, W - 1, color)
# wall planks
for x in range(64, W, 128):
    rect(x, 0, x + 4, 760, (52, 52, 78))
# warm glow behind the lanterns
for cx in (170, 512, 854):
    ellipse(cx, 150, 190, 150, (110, 82, 70))
    ellipse(cx, 150, 130, 105, (150, 104, 72))

# ---- lanterns -------------------------------------------------------------
def lantern(cx, cy, body, rib):
    thick_line((cx, 0), (cx, cy - 78), 5, INK)
    ellipse(cx, cy, 78, 88, body)
    ellipse(cx - 26, cy - 30, 30, 44, tuple(min(255, c + 42) for c in body))
    for k in (-0.62, -0.32, 0.0, 0.32, 0.62):
        pts = [(cx + 78 * k * math.cos(a), cy + 88 * math.sin(a))
               for a in [math.radians(d) for d in range(-80, 81, 10)]]
        polyline(pts, 4, rib)
    rrect(cx - 30, cy - 98, cx + 30, cy - 76, 8, INK)
    rrect(cx - 30, cy + 76, cx + 30, cy + 98, 8, INK)
    thick_line((cx, cy + 98), (cx, cy + 138), 5, (220, 60, 60))
    circle(cx, cy + 146, 10, (220, 60, 60))


lantern(170, 168, (238, 92, 60), (190, 58, 44))
lantern(854, 168, (245, 166, 64), (198, 116, 40))
lantern(512, 128, (240, 120, 70), (196, 78, 48))

# ---- counter --------------------------------------------------------------
rect(0, 768, W - 1, H - 1, WOOD)
rect(0, 768, W - 1, 806, WOOD_LIGHT)
rect(0, 806, W - 1, 818, WOOD_DARK)
for x in range(40, W, 170):
    rect(x, 830, x + 6, H - 1, WOOD_DARK)
rect(0, 918, W - 1, 926, WOOD_DARK)

# ---- octopus arms (behind the big bowl, in front of the wall) -------------
# four per side, each busy with a different job
arms = [
    # (start, control, end)  left side, top to bottom
    ((330, 420), (180, 330), (150, 470)),    # ladle
    ((310, 520), (150, 520), (120, 640)),    # ingredient bowl
    ((340, 610), (210, 700), (215, 790)),    # stock pot
    ((400, 680), (150, 780), (72, 872)),     # towel on counter
    # right side, top to bottom
    ((694, 420), (850, 320), (880, 460)),    # strainer
    ((714, 520), (880, 530), (905, 650)),    # egg bowl
    ((684, 610), (820, 710), (812, 800)),    # scallion bowl
    ((624, 680), (800, 790), (875, 890)),    # chopsticks to the bowl
]
for start, ctrl, end in arms:
    pts = bezier(start, ctrl, end)
    polyline(pts, 52, OCTO_DARK)
    polyline(pts, 42, OCTO)
    # suckers
    for p in pts[5::5]:
        circle(p[0], p[1] + 8, 8, OCTO_LIGHT)
    circle(end[0], end[1], 27, OCTO)

# ---- head / body ----------------------------------------------------------
ellipse(512, 470, 238, 232, OCTO_DARK)
ellipse(512, 458, 228, 222, OCTO)
ellipse(512, 560, 150, 118, OCTO_LIGHT)          # belly patch
# freckles
for x, y in ((356, 430), (388, 462), (668, 430), (636, 462)):
    circle(x, y, 9, OCTO_DARK)

# chef headband (hachimaki) with knot tails
polygon([(292, 330), (732, 330), (742, 408), (282, 408)], CREAM)
rect(282, 396, 742, 412, (232, 214, 182))
polygon([(300, 340), (212, 300), (196, 396), (292, 402)], CREAM)   # left tail
polygon([(724, 340), (812, 300), (828, 396), (732, 402)], CREAM)   # right tail
circle(512, 368, 34, (220, 60, 60))              # red sun dot
circle(500, 356, 10, (242, 120, 110))

# focused face: brows angled in, eyes down at the bowl
thick_line((372, 452), (452, 478), 17, INK)
thick_line((652, 452), (572, 478), 17, INK)
for cx in (416, 608):
    ellipse(cx, 516, 44, 50, (255, 255, 255))
    circle(cx + (8 if cx < 512 else -8), 534, 21, INK)
    circle(cx + (2 if cx < 512 else -14), 526, 7, (255, 255, 255))
ellipse(356, 566, 40, 24, (250, 140, 140))       # blush
ellipse(668, 566, 40, 24, (250, 140, 140))
ellipse(512, 592, 20, 26, (150, 52, 62))         # little "o" of concentration
ellipse(512, 600, 11, 13, (196, 90, 96))

# ---- tools in the arm-tips -------------------------------------------------
# ladle (top-left)
thick_line((150, 470), (96, 372), 13, (120, 80, 50))
ellipse(88, 356, 44, 30, (176, 184, 196))
ellipse(88, 350, 34, 21, (250, 196, 110))
# ingredient bowl (mid-left)
ellipse(120, 656, 72, 26, (52, 110, 140))
polygon([(52, 652), (188, 652), (160, 706), (80, 706)], (64, 132, 164))
for x, y in ((92, 640), (124, 630), (154, 642)):
    circle(x, y, 19, (96, 190, 96))
    circle(x - 6, y - 6, 7, (150, 220, 140))
# stock pot (lower-left)
rrect(128, 786, 306, 902, 18, (84, 92, 112))
rrect(128, 786, 306, 822, 16, (120, 130, 150))
ellipse(217, 792, 84, 20, (250, 206, 128))
arc(217, 792, 46, 12, 0.2, 2.6, 7, (255, 232, 170))
circle(217, 762, 15, INK)
thick_line((217, 762), (217, 786), 9, INK)
# towel (bottom-left tip)
polygon([(38, 846), (110, 858), (98, 930), (26, 914)], (240, 240, 235))
thick_line((40, 876), (104, 888), 8, (90, 150, 200))
# strainer (top-right)
thick_line((880, 460), (936, 366), 13, (120, 80, 50))
ellipse(942, 344, 46, 34, (176, 184, 196))
ellipse(942, 340, 36, 24, (250, 220, 140))
for dx in (-18, 0, 18):
    thick_line((942 + dx, 320), (942 + dx, 362), 4, (130, 140, 156))
# egg bowl (mid-right)
ellipse(905, 666, 70, 25, (196, 84, 74))
polygon([(840, 662), (970, 662), (944, 714), (866, 714)], (220, 104, 92))
for x, y in ((878, 648), (916, 640), (940, 656)):
    ellipse(x, y, 19, 24, (255, 248, 232))
# scallion bowl (lower-right)
ellipse(812, 812, 66, 23, (52, 130, 96))
polygon([(750, 808), (874, 808), (850, 856), (774, 856)], (64, 154, 112))
for x, y in ((782, 796), (812, 788), (842, 798), (796, 806), (828, 806)):
    circle(x, y, 12, (110, 205, 110))
    circle(x, y, 5, (220, 245, 200))

# ---- the big ramen bowl ----------------------------------------------------
ellipse(512, 952, 300, 44, (70, 40, 26))         # shadow on counter
polygon([(196, 786), (828, 786), (742, 946), (282, 946)], (38, 74, 110))
ellipse(512, 946, 230, 34, (38, 74, 110))
polygon([(196, 786), (828, 786), (806, 842), (218, 842)], (52, 98, 142))
arc(512, 880, 268, 66, 0.25, math.pi - 0.25, 10, (240, 190, 90))  # gold trim
rrect(420, 962, 604, 990, 12, (30, 58, 88))      # foot
ellipse(512, 788, 316, 72, (250, 226, 176))      # broth
ellipse(512, 788, 316, 72, (250, 226, 176))
arc(512, 788, 316, 72, math.pi, 2 * math.pi, 12, (255, 244, 220))
# noodle swirls
for cx, cy, rx in ((400, 790, 120), (560, 806, 140), (660, 776, 90), (330, 812, 70)):
    for k in range(3):
        arc(cx, cy, rx - k * 22, (rx - k * 22) * 0.34,
            0.15, math.pi - 0.15, 9, (246, 196, 96))
        arc(cx, cy + 8, rx - k * 22, (rx - k * 22) * 0.34,
            math.pi + 0.15, 2 * math.pi - 0.15, 9, (252, 214, 122))
# nori sheet
polygon([(640, 700), (742, 724), (726, 806), (626, 782)], (34, 72, 58))
polygon([(656, 716), (726, 734), (716, 790), (646, 772)], (46, 92, 72))
# halved egg
ellipse(330, 766, 52, 34, (255, 250, 238))
circle(330, 766, 21, (250, 168, 48))
circle(322, 758, 7, (255, 205, 110))
# narutomaki slices
for cx, cy in ((470, 756), (596, 820)):
    circle(cx, cy, 30, (255, 250, 244))
    arc(cx, cy, 18, 18, 0, 4.6, 8, (244, 130, 160))
    arc(cx, cy, 8, 8, 2.2, 7.4, 7, (244, 130, 160))
# scallions + chilli oil dots
for x, y in ((420, 752), (452, 820), (540, 762), (690, 818), (372, 824), (616, 748)):
    circle(x, y, 11, (104, 196, 100))
    circle(x, y, 5, (222, 246, 204))
for x, y in ((492, 800), (646, 786), (398, 780)):
    circle(x, y, 8, (222, 84, 52))

# chopsticks from the eighth arm, lifting noodles
thick_line((875, 890), (612, 700), 11, (110, 70, 40))
thick_line((892, 868), (640, 696), 11, (134, 88, 50))
for i, x in enumerate(range(604, 652, 9)):
    pts = [(x + 7 * math.sin((y - 700) / 26 + i), y)
           for y in range(702, 792, 9)]
    polyline(pts, 7, (252, 214, 122))

# ---- steam curls ------------------------------------------------------------
for cx, phase in ((288, 0.0), (512, 1.6), (736, 3.1)):
    pts = [(cx + 26 * math.sin((700 - y) / 30 + phase), y)
           for y in range(704, 626, -6)]
    polyline(pts, 13, (255, 246, 226))
    polyline(pts, 6, (255, 255, 255))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    assert len(png) < 1024 * 1024, len(png)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    print(path, len(png))


if __name__ == "__main__":
    write_png("/output/entry.png")
