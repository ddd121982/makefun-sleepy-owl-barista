"""Brewed to Perfection: A Sleepy Owl Barista's First Latte Art.

A tiny owl in a cafe apron, one eye half shut, pours steamed
milk into a mug and reveals a hilariously crooked heart.
Pure standard library: hand-rasterised shapes at 2048x2048,
box-averaged to 1024x1024, PNG written with zlib/struct.

Composition (one frozen comic moment, readable small):
huge sleepy eyes, milk jug tipped too far, a thin white
stream, and the crooked heart big in the mug's foam.
"""

import math
import os
import random
import struct
import zlib

S = 2
SIZE = 1024
W = SIZE * S


class Canvas:
    def __init__(self):
        self.data = bytearray(W * W * 3)

    def span(self, y, x0, x1, color, alpha=255):
        if y < 0 or y >= W:
            return
        x0, x1 = max(0, x0), min(W, x1)
        if x1 <= x0:
            return
        i = (y * W + x0) * 3
        n = x1 - x0
        if alpha >= 255:
            self.data[i:i + n * 3] = bytes(color) * n
        else:
            r, g, b = color
            inv = 255 - alpha
            d = self.data
            for _ in range(n):
                d[i] = (r * alpha + d[i] * inv) // 255
                d[i + 1] = (g * alpha + d[i + 1] * inv) // 255
                d[i + 2] = (b * alpha + d[i + 2] * inv) // 255
                i += 3

    def rect(self, x, y, w, h, color, alpha=255):
        for yy in range(round(y * S), round((y + h) * S)):
            self.span(yy, round(x * S), round((x + w) * S), color, alpha)

    def gradient(self, x, y, w, h, top, bottom):
        rows = max(1, round(h * S))
        for row in range(rows):
            t = row / max(1, rows - 1)
            color = tuple(round(top[i] + (bottom[i] - top[i]) * t)
                          for i in range(3))
            self.span(round(y * S) + row, round(x * S),
                      round((x + w) * S), color)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for yy in range(math.ceil(cy - ry), math.floor(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, round(cx - dx), round(cx + dx), color, alpha)

    def circle(self, cx, cy, r, color, alpha=255):
        self.ellipse(cx, cy, r, r, color, alpha)

    def polygon(self, points, color, alpha=255):
        pts = [(x * S, y * S) for x, y in points]
        ys = [p[1] for p in pts]
        for yy in range(math.ceil(min(ys)), math.floor(max(ys)) + 1):
            nodes = []
            for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self.span(yy, round(a), round(b), color, alpha)

    def thick_line(self, x1, y1, x2, y2, width, color, alpha=255):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                        width / 2, color, alpha)

    def save_png(self, path):
        out = bytearray()
        for y in range(SIZE):
            out.append(0)
            row0 = (2 * y) * W * 3
            row1 = (2 * y + 1) * W * 3
            for x in range(SIZE):
                i0 = row0 + 6 * x
                i1 = row1 + 6 * x
                for c in range(3):
                    out.append((self.data[i0 + c] + self.data[i0 + 3 + c]
                                + self.data[i1 + c]
                                + self.data[i1 + 3 + c]) // 4)

        def chunk(tag, payload):
            body = tag + payload
            return (struct.pack(">I", len(payload)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE,
                                            8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(out), 6))
               + chunk(b"IEND", b""))
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


def heart(c, cx, cy, scale, tilt, color):
    # A heart from the classic parametric curve, tilted so
    # it reads as crooked latte art rather than a logo.
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        xr = x * math.cos(tilt) + y * math.sin(tilt)
        yr = -x * math.sin(tilt) + y * math.cos(tilt)
        pts.append((cx + xr * scale, cy - yr * scale * 0.62))
    c.polygon(pts, color)


def draw():
    c = Canvas()
    c.gradient(0, 0, 1024, 740, (255, 238, 214), (246, 205, 160))
    c.rect(0, 740, 1024, 284, (150, 96, 62))           # cafe counter
    c.rect(0, 740, 1024, 12, (184, 128, 84))
    rng = random.Random(11)
    for x in (150, 874):                               # hanging lamps
        c.rect(x - 3, 0, 6, 120, (120, 84, 56))
        c.polygon([(x - 62, 190), (x + 62, 190), (x + 26, 118),
                   (x - 26, 118)], (214, 120, 74))
        c.circle(x, 205, 20, (255, 226, 150))
        c.circle(x, 205, 66, (255, 226, 150), 60)
    c.ellipse(430, 900, 300, 40, (96, 60, 38), 90)

    brown, dark, cream = (166, 116, 78), (116, 76, 48), (250, 232, 202)
    # owl body and belly
    c.ellipse(430, 590, 215, 265, brown)
    c.ellipse(430, 680, 150, 175, cream)
    for row in range(4):                               # belly scallops
        for col in range(4):
            c.ellipse(360 + col * 48 + (row % 2) * 24,
                       620 + row * 52, 20, 13, (232, 204, 164))
    # apron
    c.polygon([(350, 560), (510, 560), (545, 820), (315, 820)],
              (74, 116, 110))
    c.rect(350, 552, 160, 14, (52, 88, 84))
    c.rect(392, 720, 76, 56, (62, 100, 94))            # pocket
    c.thick_line(392, 720, 468, 720, 7, (255, 214, 120))
    # ear tufts, ruffled
    c.polygon([(268, 330), (300, 196), (372, 292)], dark)
    c.polygon([(592, 330), (560, 196), (488, 292)], dark)
    c.polygon([(292, 310), (318, 226), (362, 292)], brown)
    c.polygon([(568, 310), (542, 226), (498, 292)], brown)
    # face disc
    c.ellipse(430, 410, 185, 165, cream)
    c.ellipse(362, 408, 86, 92, (255, 248, 232))
    c.ellipse(498, 408, 86, 92, (255, 248, 232))
    # left eye wide, right eye half shut: the sleepy joke
    c.circle(362, 408, 46, (255, 255, 255))
    c.circle(362, 414, 25, (44, 34, 28))
    c.circle(371, 404, 9, (255, 255, 255))
    c.circle(498, 408, 46, (255, 255, 255))
    c.circle(498, 420, 23, (44, 34, 28))
    c.ellipse(498, 382, 52, 34, cream)                 # drooping lid
    c.thick_line(450, 404, 546, 398, 10, dark)         # lid line
    c.thick_line(306, 336, 404, 322, 12, dark)         # brows
    c.thick_line(554, 344, 466, 330, 12, dark)
    c.polygon([(404, 462), (456, 462), (430, 500)],
              (240, 158, 64))                          # beak
    c.ellipse(312, 482, 32, 18, (244, 150, 130), 170)
    c.ellipse(548, 482, 32, 18, (244, 150, 130), 170)
    # sleepy Z drifting up
    for x, y, s in ((640, 300, 16), (684, 248, 22), (738, 186, 30)):
        c.thick_line(x, y, x + s, y, 8, (120, 130, 170))
        c.thick_line(x + s, y, x, y + s, 8, (120, 130, 170))
        c.thick_line(x, y + s, x + s, y + s, 8, (120, 130, 170))

    # wing holding the milk jug, tipped too far
    c.thick_line(590, 620, 716, 560, 58, brown)
    c.ellipse(716, 560, 44, 36, dark)
    c.polygon([(700, 470), (812, 512), (786, 622), (682, 584)],
              (196, 206, 212))                         # steel jug
    c.polygon([(700, 470), (812, 512), (800, 548), (692, 508)],
              (232, 238, 242))
    c.thick_line(700, 520, 648, 566, 16, (150, 162, 170))  # handle
    c.ellipse(700, 478, 30, 14, (255, 255, 255))       # milk at the lip

    # the mug, big in the foreground
    c.ellipse(700, 880, 190, 34, (96, 60, 38), 80)     # saucer shadow
    c.ellipse(700, 862, 185, 30, (255, 250, 240))      # saucer
    c.polygon([(560, 700), (840, 700), (812, 856), (588, 856)],
              (206, 84, 74))
    c.ellipse(700, 700, 140, 40, (255, 250, 240))      # rim
    c.ellipse(700, 700, 124, 33, (122, 74, 44))         # coffee
    heart(c, 706, 700, 5.0, 0.5, (255, 244, 222))      # crooked heart,
    # tilted harder and enlarged after the first render so
    # the lopsided payoff reads at thumbnail size
    c.thick_line(838, 730, 916, 762, 26, (206, 84, 74))  # handle
    c.thick_line(916, 762, 842, 812, 26, (206, 84, 74))
    # milk stream from jug lip to the heart
    for i in range(34):
        t = i / 33
        x = 700 + 6 * math.sin(t * 3.0)
        c.circle(x, 492 + 196 * t, 6 - 2 * t, (255, 255, 255), 235)
    for _ in range(14):                                # splashes
        c.circle(rng.uniform(640, 770), rng.uniform(660, 700),
                 rng.uniform(2, 6), (255, 255, 255), 200)
    # feet on the counter
    for x in (372, 488):
        for dx in (-26, 0, 26):
            c.thick_line(x, 848, x + dx, 880, 13, (240, 158, 64))
    return c


def main():
    canvas = draw()
    try:
        os.makedirs("/output", exist_ok=True)
        out_path = "/output/entry.png"
    except OSError:
        os.makedirs("./output", exist_ok=True)
        out_path = "./output/entry.png"
    size = canvas.save_png(out_path)
    assert 0 < size <= 1048576, size
    print(f"wrote {out_path}: 1024x1024 PNG, {size} bytes")


if __name__ == "__main__":
    main()
