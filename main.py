#!/usr/bin/env python3
"""Corgi Astronaut Slurping Ramen in Zero Gravity.

Draws a 1024x1024 PNG with the standard library only: a corgi in a
white spacesuit and glass helmet, floating over Earth, slurping a
single endless noodle from a ramen bowl that drifts beside it --
egg, narutomaki and chives escaping in zero gravity. Flat shapes on
a pixel buffer, deterministic, independent of the working directory.
The image is written to /output/entry.png (fallback beside this
script, in output/).
"""

import math
import struct
import zlib
from pathlib import Path

W = H = 1024
buf = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(color)


def blend(x, y, color, alpha):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for c in range(3):
            buf[i + c] = int(buf[i + c] * (1 - alpha) + color[c] * alpha)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, color)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                if alpha >= 1.0:
                    put(x, y, color)
                else:
                    blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def ring(cx, cy, r, width, color, a0=0.0, a1=2 * math.pi, alpha=1.0):
    steps = max(24, int(r * abs(a1 - a0)))
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)),
               max(1, width // 2), color, alpha)


def triangle(p1, p2, p3, color):
    (x1, y1), (x2, y2), (x3, y3) = p1, p2, p3
    den = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
    if den == 0:
        return
    for y in range(min(y1, y2, y3), max(y1, y2, y3) + 1):
        for x in range(min(x1, x2, x3), max(x1, x2, x3) + 1):
            a = ((y2 - y3) * (x - x3) + (x3 - x2) * (y - y3)) / den
            b = ((y3 - y1) * (x - x3) + (x1 - x3) * (y - y3)) / den
            if a >= 0 and b >= 0 and a + b <= 1:
                put(x, y, color)


def line(x0, y0, x1, y1, width, color, alpha=1.0):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        t = s / steps
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
               max(1, width // 2), color, alpha)


def wavy(points, width, color):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        line(x0, y0, x1, y1, width, color)


# Palette
SPACE = (16, 22, 52)
SPACE_D = (10, 14, 38)
STAR = (255, 246, 214)
EARTH = (52, 120, 205)
EARTH_L = (96, 176, 235)
LAND = (86, 190, 120)
CREAM = (250, 238, 218)
ORANGE = (238, 150, 62)
ORANGE_D = (205, 112, 38)
PINK = (246, 168, 178)
SUIT = (244, 246, 250)
SUIT_D = (198, 208, 224)
RED = (216, 62, 58)
RED_D = (168, 40, 42)
BROTH = (244, 178, 84)
NOODLE = (252, 222, 140)
NOODLE_D = (232, 190, 92)
GREEN = (92, 196, 110)
YELLOW = (252, 205, 72)
DARK = (30, 28, 44)
TEAL = (64, 196, 200)


def background():
    for y in range(H):
        t = y / H
        rect(0, y, W, y + 1,
             tuple(int(SPACE_D[c] + (SPACE[c] - SPACE_D[c]) * t) for c in range(3)))
    # Deterministic stars
    for i in range(260):
        x = (i * 379 + 61) % W
        y = (i * 613 + 37) % H
        r = 1 + (i * 7) % 3
        circle(x, y, r, STAR if i % 5 else TEAL, 0.55 + (i % 4) * 0.12)
        if i % 23 == 0:
            line(x - 9, y, x + 9, y, 2, STAR, 0.6)
            line(x, y - 9, x, y + 9, 2, STAR, 0.6)
    # Earth curving along the bottom, with cloud swirls
    ellipse(240, 1330, 760, 470, EARTH)
    ellipse(240, 1310, 760, 470, EARTH_L, 0.35)
    for cx, cy, rx, ry in [(90, 950, 150, 42), (330, 1010, 190, 48),
                           (620, 1060, 220, 52), (60, 1080, 180, 46)]:
        ellipse(cx, cy, rx, ry, LAND, 0.85)
    for cx, cy, rx in [(170, 925, 120), (470, 985, 150), (760, 1035, 130),
                       (40, 1015, 110), (300, 1090, 170)]:
        ellipse(cx, cy, rx, 20, (255, 255, 255), 0.75)
    ring(240, 1330, 700, 5, TEAL, math.pi * 1.08, math.pi * 1.72, 0.5)
    # A small ringed planet, top right
    circle(884, 138, 52, (232, 168, 110))
    ellipse(884, 122, 52, 18, (246, 200, 140))
    ring(884, 138, 86, 7, (252, 222, 160), 0.15, math.pi - 0.15, 0.9)
    ring(884, 138, 86, 7, (252, 222, 160), math.pi + 0.15, 2 * math.pi - 0.15, 0.35)


def corgi():
    # Backpack and oxygen hose
    rect(150, 470, 262, 700, SUIT_D)
    rect(150, 470, 262, 512, TEAL)
    circle(206, 560, 26, RED)
    wavy([(250, 520), (300, 470), (330, 420), (345, 385)], 15, SUIT_D)
    wavy([(250, 520), (300, 470), (330, 420), (345, 385)], 7, TEAL)
    # Tail nub and short legs with boots, drifting
    circle(238, 700, 42, CREAM)
    line(350, 760, 300, 850, 62, SUIT)
    line(520, 765, 565, 855, 62, SUIT)
    ellipse(292, 862, 52, 30, RED)
    ellipse(578, 868, 52, 30, RED)
    rect(248, 838, 340, 856, CREAM)
    rect(532, 844, 624, 862, CREAM)
    # Body suit
    ellipse(435, 640, 215, 178, SUIT)
    ellipse(455, 665, 140, 122, (232, 238, 248))
    # Chest control panel with mission patch
    rect(385, 630, 512, 722, SUIT_D)
    circle(418, 658, 15, RED)
    circle(455, 658, 15, GREEN)
    circle(418, 692, 15, YELLOW)
    rect(442, 680, 496, 704, DARK)
    rect(448, 686, 490, 692, TEAL)
    circle(320, 655, 36, RED)
    circle(320, 655, 29, CREAM)
    triangle((304, 667), (320, 638), (336, 667), ORANGE)
    # Left arm waving, right arm reaching for the bowl
    line(265, 600, 165, 500, 66, SUIT)
    circle(158, 492, 40, SUIT)
    line(140, 462, 128, 428, 15, SUIT)
    line(165, 455, 162, 418, 15, SUIT)
    line(188, 462, 200, 430, 15, SUIT)
    line(605, 620, 700, 575, 66, SUIT)
    circle(712, 570, 40, SUIT)
    # Ears behind the helmet glass
    triangle((300, 300), (330, 140), (420, 255), ORANGE)
    triangle((318, 285), (338, 185), (398, 258), PINK)
    triangle((565, 300), (535, 140), (445, 255), ORANGE)
    triangle((547, 285), (527, 185), (467, 258), PINK)
    # Head
    ellipse(432, 385, 158, 138, ORANGE)
    ellipse(432, 440, 105, 82, CREAM)
    ellipse(432, 350, 52, 96, CREAM, 0.85)
    # Happy closed eyes, brows up in ramen bliss
    ring(362, 382, 26, 9, DARK, math.pi * 1.08, math.pi * 1.92)
    ring(502, 382, 26, 9, DARK, math.pi * 1.08, math.pi * 1.92)
    line(338, 332, 384, 320, 8, ORANGE_D)
    line(480, 320, 526, 332, 8, ORANGE_D)
    # Cheeks, nose, slurping mouth
    ellipse(325, 442, 30, 17, PINK, 0.8)
    ellipse(540, 442, 30, 17, PINK, 0.8)
    ellipse(432, 428, 27, 19, DARK)
    ellipse(424, 421, 9, 6, (255, 255, 255), 0.8)
    circle(455, 478, 17, (146, 62, 52))
    ring(455, 478, 17, 6, DARK)
    # Helmet bubble + collar + glass shine
    ring(432, 385, 205, 16, SUIT)
    ring(432, 385, 205, 5, SUIT_D)
    ellipse(432, 385, 198, 198, (170, 220, 255), 0.10)
    ring(432, 385, 168, 13, (255, 255, 255), math.pi * 1.12, math.pi * 1.48, 0.75)
    circle(300, 262, 11, (255, 255, 255), 0.85)
    rect(322, 568, 545, 606, SUIT_D)
    rect(322, 568, 545, 582, RED)


def ramen():
    # The endless noodle: bowl to mouth, looping in zero gravity
    pts = []
    for i in range(41):
        t = i / 40
        x = 735 + (468 - 735) * t
        y = 512 + (478 - 512) * t - math.sin(t * math.pi * 3) * 34 * math.sin(t * math.pi)
        pts.append((int(x), int(y)))
    wavy(pts, 13, NOODLE_D)
    wavy(pts, 7, NOODLE)
    # (chopsticks are drawn last, over the bowl)
    # Bowl (drifting, tilted) with broth surface
    ellipse(790, 600, 168, 118, RED_D)
    ellipse(790, 578, 168, 104, RED)
    ellipse(790, 548, 150, 52, BROTH)
    ellipse(790, 542, 132, 42, (250, 196, 104))
    # Noodle swirls on the surface
    for cx, cy, r in [(720, 538, 30), (792, 552, 36), (862, 536, 27)]:
        ring(cx, cy, r, 8, NOODLE)
        ring(cx, cy, r - 13, 7, NOODLE)
    # Egg half, narutomaki, chives in the bowl
    ellipse(700, 522, 34, 24, CREAM)
    circle(700, 520, 15, YELLOW)
    circle(884, 522, 27, (255, 250, 246))
    ring(884, 522, 16, 7, PINK)
    ring(884, 522, 7, 6, PINK)
    for i in range(16):
        x = 672 + (i * 53) % 240
        y = 516 + (i * 29) % 52
        circle(x, y, 6, GREEN)
    # Bowl foot and a cream band under the rim
    ellipse(790, 700, 62, 18, RED_D)
    ring(790, 560, 158, 8, CREAM, 0.35, math.pi - 0.35, 0.85)
    # Escaping toppings, floating away
    ellipse(905, 392, 36, 26, CREAM)
    circle(905, 390, 16, YELLOW)
    circle(650, 330, 30, (255, 250, 246))
    ring(650, 330, 18, 8, PINK)
    ring(650, 330, 8, 7, PINK)
    for x, y in [(700, 250), (760, 300), (620, 420), (940, 480), (860, 300)]:
        circle(x, y, 9, GREEN)
        circle(x + 16, y + 10, 6, GREEN)
    # Broth droplets in orbit
    for x, y, r in [(600, 520, 10), (660, 600, 8), (940, 610, 11),
                    (720, 690, 7), (580, 430, 7), (960, 700, 8)]:
        circle(x, y, r, BROTH, 0.9)
        circle(x - r // 3, y - r // 3, max(2, r // 3), (255, 255, 255), 0.8)
    # Chopsticks over the bowl, lifting a second strand
    wavy([(812, 452), (794, 502), (812, 542)], 8, NOODLE)
    line(700, 560, 812, 452, 10, (146, 92, 48))
    line(714, 574, 840, 478, 10, (170, 110, 58))


def scene():
    background()
    corgi()
    ramen()
    # A tiny flag planted on nothing, because space
    line(120, 830, 120, 730, 7, SUIT_D)
    triangle((120, 730), (196, 748), (120, 772), RED)
    circle(146, 749, 10, CREAM)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)
    return len(png)


def main():
    scene()
    out = Path("/output/entry.png")
    try:
        size = write_png(out)
    except OSError:
        out = Path(__file__).resolve().parent / "output" / "entry.png"
        size = write_png(out)
    print(f"corgi astronaut ramen: {W}x{H} PNG, {size} bytes -> {out}")


if __name__ == "__main__":
    main()
