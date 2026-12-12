#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. -- stdlib-only PNG painter.

Scene: the fridge is a nightclub. A milk carton works the door in
sunglasses, a cheese wedge DJs from the top shelf, pickles dance under
a disco ball, and the cake sits in VIP pretending nobody touched it --
while frosting footprints lead straight to its missing slice.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
            px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
            px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def span(y, x0, x1, color, alpha=1.0):
    """One horizontal run; slice assignment keeps big fills fast."""
    if not (0 <= y < H):
        return
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    if x1 <= x0:
        return
    i = (y * W + x0) * 3
    if alpha >= 1.0:
        px[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)
    else:
        keep = 1 - alpha
        for x in range(x0, x1):
            j = (y * W + x) * 3
            px[j] = int(px[j] * keep + color[0] * alpha)
            px[j + 1] = int(px[j + 1] * keep + color[1] * alpha)
            px[j + 2] = int(px[j + 2] * keep + color[2] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        span(y, x0, x1, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    if not rx or not ry:
        return
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = 1 - ((y - cy) / ry) ** 2
        if t < 0:
            continue
        half = rx * math.sqrt(t)
        span(y, cx - half, cx + half + 1, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def ring(cx, cy, r, width, color, alpha=1.0):
    for y in range(int(cy - r - width), int(cy + r + width) + 1):
        for x in range(int(cx - r - width), int(cx + r + width) + 1):
            d = math.hypot(x - cx, y - cy)
            if r - width <= d <= r + width:
                blend(x, y, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                blend(x, y, color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color, alpha)


def arc(cx, cy, r, a0, a1, width, color):
    steps = 60
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, color)


def eyes(cx, cy, gap, r=7, happy=False):
    ink = (38, 34, 52)
    if happy:
        arc(cx - gap, cy + 4, r, math.pi * 1.08, math.pi * 1.92, 5, ink)
        arc(cx + gap, cy + 4, r, math.pi * 1.08, math.pi * 1.92, 5, ink)
    else:
        circle(cx - gap, cy, r, ink)
        circle(cx + gap, cy, r, ink)
        circle(cx - gap + 2, cy - 2, 2, (255, 255, 255))
        circle(cx + gap + 2, cy - 2, 2, (255, 255, 255))


def smile(cx, cy, r=16):
    arc(cx, cy - 4, r, math.pi * 0.18, math.pi * 0.82, 6, (38, 34, 52))


def blush(cx, cy, gap):
    ellipse(cx - gap, cy, 13, 8, (255, 150, 160), 0.75)
    ellipse(cx + gap, cy, 13, 8, (255, 150, 160), 0.75)


def note(x, y, color, scale=1.0):
    ellipse(x, y, 13 * scale, 9 * scale, color)
    line(x + 11 * scale, y - 2, x + 11 * scale, y - 52 * scale, 6 * scale, color)
    polygon([(x + 11 * scale, y - 52 * scale), (x + 34 * scale, y - 42 * scale),
             (x + 34 * scale, y - 24 * scale), (x + 11 * scale, y - 34 * scale)], color)


INK = (38, 34, 52)


def draw():
    # dark kitchen, one cold pool of fridge light
    rect(0, 0, W, H, (13, 17, 38))
    for i in range(9):
        ellipse(470, 520, 560 - i * 42, 520 - i * 40, (70, 110, 150), 0.11)
    rect(0, 900, W, H, (9, 12, 28))
    line(0, 900, W, 900, 4, (40, 55, 90))

    # wall clock: three o'clock, nobody is asleep
    circle(112, 112, 62, (235, 240, 248))
    ring(112, 112, 62, 7, (90, 100, 130))
    for k in range(12):
        a = k * math.pi / 6
        circle(112 + 48 * math.cos(a), 112 + 48 * math.sin(a), 4, INK)
    line(112, 112, 112, 72, 9, INK)          # minute hand up
    line(112, 112, 148, 112, 11, INK)        # hour hand on three
    circle(112, 112, 8, (230, 70, 80))

    # fridge body
    rect(205, 92, 790, 918, (196, 222, 235))
    rect(228, 115, 767, 895, (226, 244, 250))
    rect(228, 115, 767, 895, (170, 215, 235), 0.25)
    # bulb glow
    for i in range(7):
        ellipse(497, 150, 300 - i * 40, 150 - i * 19, (255, 246, 190), 0.11)
    circle(497, 142, 17, (255, 238, 160))
    ring(497, 142, 20, 4, (240, 200, 90))

    # shelves
    for sy in (352, 612, 872):
        rect(228, sy, 767, sy + 16, (150, 190, 210))
        rect(228, sy, 767, sy + 5, (235, 250, 255))

    # disco ball + beams
    line(497, 115, 497, 168, 5, (120, 140, 165))
    polygon([(497, 205), (300, 610), (430, 610)], (255, 120, 200), 0.13)
    polygon([(497, 205), (565, 610), (700, 610)], (110, 220, 255), 0.13)
    polygon([(497, 205), (440, 612), (560, 612)], (255, 235, 140), 0.12)
    circle(497, 212, 46, (205, 220, 240))
    for dx in (-32, -16, 0, 16, 32):
        arc(497, 212, 46, math.pi * 0.5 - 0.9, math.pi * 0.5 + 0.9, 2, (140, 165, 195))
        line(497 + dx, 170, 497 + dx, 254, 3, (150, 175, 205), 0.8)
    for dy in (-28, -10, 8, 26):
        line(455, 212 + dy, 539, 212 + dy, 3, (150, 175, 205), 0.8)
    for sx, sy in ((430, 180), (560, 160), (585, 250), (415, 265)):
        line(sx - 14, sy, sx + 14, sy, 5, (255, 250, 200))
        line(sx, sy - 14, sx, sy + 14, 5, (255, 250, 200))

    # DJ cheese on the top shelf, headphones on, two turntables
    polygon([(300, 352), (300, 238), (452, 352)], (255, 196, 64))
    polygon([(300, 352), (300, 238), (452, 352)], (240, 170, 40), 0.35)
    for hx, hy, hr in ((335, 315, 17), (385, 330, 12), (330, 272, 10), (408, 344, 8)):
        circle(hx, hy, hr, (232, 160, 45))
    eyes(352, 300, 20, 7, happy=True)
    smile(352, 316, 15)
    arc(352, 292, 58, math.pi * 1.02, math.pi * 1.98, 13, (52, 52, 78))
    rect(282, 278, 308, 330, (52, 52, 78))
    rect(398, 278, 424, 330, (52, 52, 78))
    rect(268, 338, 486, 354, (52, 52, 78))
    circle(318, 346, 7, (20, 20, 34))
    circle(438, 346, 7, (20, 20, 34))
    line(318, 346, 352, 330, 5, (200, 205, 220))
    note(560, 300, (255, 105, 180), 0.9)
    note(640, 255, (90, 200, 255), 0.7)

    # top-shelf jars bobbing along
    for jx, body, lid in ((612, (255, 120, 120), (200, 60, 70)),
                          (690, (150, 220, 130), (80, 160, 90))):
        rect(jx - 34, 262, jx + 34, 352, body)
        rect(jx - 38, 240, jx + 38, 264, lid)
        eyes(jx, 302, 14, 6, happy=True)
        smile(jx, 316, 11)

    # dance floor: pickles, carrot and egg, arms in the air
    dancers = [(330, (96, 190, 92)), (438, (70, 170, 80)), (650, (110, 205, 100))]
    for i, (dx, green) in enumerate(dancers):
        lean = -14 if i % 2 else 14
        ellipse(dx, 520, 34, 86, green)
        ellipse(dx - 10, 500, 10, 55, (170, 235, 160), 0.7)
        for bx, by in ((dx - 16, 470), (dx + 14, 545), (dx - 8, 575)):
            circle(bx, by, 5, (55, 140, 60))
        line(dx - 28, 500, dx - 66, 448 + lean, 13, green)
        line(dx + 28, 500, dx + 66, 448 - lean, 13, green)
        eyes(dx, 472, 14, 6, happy=True)
        ellipse(dx, 498, 11, 14, (120, 45, 55))   # singing mouth
        blush(dx, 492, 26)
    # carrot with leafy hair
    polygon([(508, 612), (568, 612), (538, 498)], (250, 140, 55))
    line(522, 566, 548, 566, 6, (215, 105, 40))
    line(530, 592, 552, 592, 6, (215, 105, 40))
    polygon([(512, 470), (538, 430), (528, 478)], (80, 190, 90))
    polygon([(538, 462), (566, 424), (556, 478)], (65, 170, 80))
    polygon([(524, 466), (538, 418), (548, 470)], (95, 205, 105))
    eyes(538, 512, 13, 6, happy=True)
    smile(538, 528, 12)
    line(522, 540, 486, 492, 11, (250, 140, 55))
    line(554, 540, 592, 492, 11, (250, 140, 55))
    # egg in a bow tie
    ellipse(735, 535, 40, 58, (255, 252, 244))
    ellipse(722, 512, 12, 24, (255, 255, 255))
    eyes(735, 522, 14, 6)
    smile(735, 540, 12)
    polygon([(735, 578), (706, 562), (706, 594)], (230, 70, 90))
    polygon([(735, 578), (764, 562), (764, 594)], (230, 70, 90))
    circle(735, 578, 8, (190, 45, 70))
    note(272, 455, (255, 200, 80), 0.8)
    note(745, 430, (180, 140, 255), 0.75)

    # bottom shelf: milk-carton bouncer, arms crossed, sunglasses
    polygon([(292, 660), (392, 660), (392, 872), (292, 872)], (250, 250, 252))
    polygon([(292, 660), (342, 612), (392, 660)], (225, 235, 245))
    rect(292, 700, 392, 872, (90, 160, 230), 0.85)
    ellipse(342, 792, 34, 40, (255, 255, 255))
    rect(302, 688, 382, 716, (24, 24, 38))          # sunglasses
    line(302, 700, 288, 690, 8, INK)
    line(382, 700, 396, 690, 8, INK)
    line(312, 694, 330, 710, 5, (150, 210, 255))
    line(352, 694, 370, 710, 5, (150, 210, 255))
    line(322, 742, 362, 742, 7, INK)               # flat, unimpressed mouth
    line(296, 770, 388, 812, 22, (240, 240, 246))  # crossed arms
    line(388, 770, 296, 812, 22, (228, 232, 240))
    circle(296, 812, 13, (250, 220, 190))
    circle(388, 812, 13, (250, 220, 190))

    # velvet rope: two posts, one sagging red rope
    for rx in (432, 586):
        rect(rx - 6, 748, rx + 6, 872, (200, 175, 90))
        circle(rx, 740, 15, (235, 205, 110))
        ellipse(rx, 874, 26, 8, (170, 145, 70))
    for s in range(61):
        t = s / 60
        x = 432 + 154 * t
        y = 752 + 58 * math.sin(math.pi * t)
        circle(x, y, 10, (205, 45, 70))

    # VIP cake: one slice gone, frosting footprints confess everything
    rect(618, 742, 758, 872, (255, 214, 224))
    rect(618, 742, 758, 782, (255, 140, 175))
    rect(618, 812, 758, 838, (255, 170, 195))
    polygon([(706, 742), (758, 742), (758, 812)], (226, 244, 250))  # missing slice
    for dx in range(626, 750, 24):
        ellipse(dx, 786, 11, 15, (255, 140, 175))
    circle(652, 716, 24, (220, 40, 65))            # cherry on top
    arc(652, 700, 26, math.pi * 1.15, math.pi * 1.75, 6, (90, 60, 40))
    circle(644, 708, 6, (255, 190, 200))
    eyes(662, 800, 16, 6)                          # wide, innocent eyes
    ellipse(662, 828, 9, 7, (120, 45, 55))         # tiny o mouth
    blush(662, 820, 32)
    for fx, fy in ((600, 884), (566, 862), (600, 838), (566, 814)):
        ellipse(fx, fy, 13, 8, (255, 140, 175), 0.9)   # frosting footprints
    # the stolen slice, hiding behind the rope with the cherry's twin
    polygon([(458, 872), (552, 872), (552, 786)], (255, 214, 224))
    polygon([(458, 872), (552, 872), (552, 786)], (255, 140, 175), 0.40)
    rect(536, 786, 552, 872, (255, 140, 175))
    circle(540, 776, 17, (220, 40, 65))
    circle(534, 770, 5, (255, 190, 200))
    eyes(520, 838, 11, 5)
    smile(520, 852, 9)
    # little VIP sign hanging on the rope, block letters
    rect(478, 796, 542, 832, (52, 52, 78))
    rect(478, 796, 542, 802, (235, 205, 110))
    for lx, rows in ((486, ("10001", "10001", "10001", "01010", "00100")),
                     (504, ("01110", "00100", "00100", "00100", "01110")),
                     (522, ("11110", "10001", "11110", "10000", "10000"))):
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(lx + rx * 3, 806 + ry * 5, lx + rx * 3 + 3, 806 + ry * 5 + 4,
                         (255, 230, 150))

    # open door on the right, eggs and bottles watching the show
    polygon([(790, 92), (968, 168), (968, 850), (790, 918)], (178, 208, 226))
    polygon([(812, 150), (944, 212), (944, 800), (812, 862)], (214, 236, 246))
    for sy in (330, 520, 700):
        polygon([(812, sy + 120), (944, sy + 66), (944, sy + 92), (812, sy + 148)],
                (150, 190, 210))
    for ex in (852, 896):
        ellipse(ex, 408, 22, 30, (255, 252, 244))
        eyes(ex, 402, 9, 4, happy=True)
        smile(ex, 414, 8)
    rect(838, 556, 876, 662, (240, 90, 90))        # ketchup, swaying
    polygon([(838, 556), (876, 556), (862, 522), (852, 522)], (200, 60, 60))
    eyes(857, 602, 11, 5, happy=True)
    smile(857, 616, 10)
    rect(892, 566, 928, 662, (250, 200, 80))       # mustard
    polygon([(892, 566), (928, 566), (916, 536), (904, 536)], (220, 160, 50))
    eyes(910, 608, 10, 5)
    smile(910, 622, 9)
    rect(846, 716, 884, 822, (140, 210, 150))      # soda bottle
    rect(858, 692, 872, 720, (90, 170, 110))
    eyes(865, 762, 11, 5, happy=True)
    smile(865, 776, 10)

    # cold spill on the kitchen floor
    polygon([(228, 918), (790, 918), (900, 1024), (120, 1024)], (120, 180, 220), 0.20)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
