"""Tiny Robot Coffee Buddy Art Jam — entry program.

Draws one square PNG (512x512) of the cutest tiny robot buddy holding a
cup of coffee, using only the Python standard library (no network, no
external files). Writes the picture to /output/entry.png.
"""

import math
import os
import struct
import zlib

W = H = 512
OUT = "/output/entry.png"


def clamp(v, lo=0, hi=255):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def blend(self, x, y, color, alpha):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            for c in range(3):
                self.px[i + c] = clamp(
                    round(self.px[i + c] * (1 - alpha) + color[c] * alpha))

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.set(x, y, color)

    def circle(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, color)

    def blend_circle(self, cx, cy, r, color, alpha):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.blend(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.set(x, y, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def thick_line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for s in range(steps + 1):
            t = s / steps
            x = round(x0 + (x1 - x0) * t)
            y = round(y0 + (y1 - y0) * t)
            self.circle(x, y, width // 2, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        a = a0
        while a <= a1:
            x = round(cx + r * math.cos(a))
            y = round(cy + r * math.sin(a))
            self.circle(x, y, width // 2, color)
            a += 0.02


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw():
    c = Canvas(W, H)

    # Warm morning gradient background: cream to soft peach.
    top = (255, 233, 196)
    bottom = (255, 205, 155)
    for y in range(H):
        c.rect(0, y, W - 1, y, lerp(top, bottom, y / (H - 1)))

    # Soft sun glow behind the robot.
    for r in range(190, 0, -1):
        alpha = 0.10 * (1 - r / 190)
        c.blend_circle(256, 250, r, (255, 244, 190), alpha)

    # Tiny floating coffee beans / hearts of steam in the air.
    for bx, by, br in ((92, 120, 9), (420, 96, 8), (448, 210, 7), (70, 250, 7)):
        c.blend_circle(bx, by, br, (255, 255, 255), 0.35)

    # Floor shadow.
    c.blend_circle(256, 448, 118, (214, 138, 74), 0.30)
    c.blend_circle(256, 448, 96, (214, 138, 74), 0.25)

    teal = (88, 176, 166)
    teal_dark = (58, 138, 130)
    teal_light = (111, 194, 184)
    belly = (217, 242, 238)
    dark = (43, 58, 66)
    cream = (255, 253, 248)
    yellow = (255, 209, 102)
    coffee = (138, 90, 51)

    # Antenna.
    c.thick_line(256, 118, 256, 78, 7, teal_dark)
    c.circle(256, 70, 15, yellow)
    c.circle(251, 65, 5, (255, 236, 170))

    # Little feet.
    c.rounded_rect(196, 408, 238, 432, 10, teal_dark)
    c.rounded_rect(274, 408, 316, 432, 10, teal_dark)

    # Body: small rounded robot torso.
    c.rounded_rect(168, 268, 344, 420, 42, teal)
    # Belly panel with a tiny heart.
    c.rounded_rect(206, 306, 306, 396, 22, belly)
    c.circle(246, 338, 10, (255, 140, 140))
    c.circle(264, 338, 10, (255, 140, 140))
    c.circle(255, 352, 13, (255, 140, 140))
    c.rect(240, 338, 270, 344, (255, 140, 140))

    # Left arm waving hello.
    c.thick_line(176, 300, 132, 252, 20, teal)
    c.circle(130, 248, 13, teal_light)

    # Right arm reaching to hold the cup.
    c.thick_line(336, 300, 372, 330, 20, teal)

    # Head: big, round, friendly.
    c.rounded_rect(158, 118, 354, 282, 58, teal_light)
    c.rounded_rect(158, 118, 354, 282, 58, teal_light)
    # Face screen.
    c.rounded_rect(178, 140, 334, 266, 40, (236, 251, 249))

    # Big sparkly eyes.
    for ex in (222, 290):
        c.circle(ex, 196, 24, (255, 255, 255))
        c.circle(ex, 198, 13, dark)
        c.circle(ex - 4, 192, 5, (255, 255, 255))
    # Rosy cheeks.
    c.blend_circle(198, 232, 13, (255, 158, 158), 0.85)
    c.blend_circle(314, 232, 13, (255, 158, 158), 0.85)
    # Happy open smile.
    c.arc(256, 216, 26, 0.15 * math.pi, 0.85 * math.pi, 7, dark)

    # Coffee cup held up beside the body, in the robot's right hand.
    cup_x0, cup_y0, cup_x1, cup_y1 = 356, 316, 436, 392
    c.rounded_rect(cup_x0, cup_y0, cup_x1, cup_y1, 12, cream)
    c.rect(cup_x0 + 4, cup_y0 + 4, cup_x1 - 4, cup_y0 + 26, coffee)
    c.rounded_rect(cup_x0, cup_y0 + 34, cup_x1, cup_y0 + 48, 6, teal)
    # Cup handle.
    c.arc(440, 354, 16, -0.5 * math.pi, 0.5 * math.pi, 8, cream)
    # Saucer.
    c.ellipse(396, 398, 52, 9, teal_dark)
    # Steam curls rising from the coffee.
    for sx in (376, 396, 416):
        for k in range(40):
            t = k / 39
            x = round(sx + 7 * math.sin(t * 3.2 + sx))
            y = round(312 - t * 52)
            c.blend_circle(x, y, 4, (255, 255, 255), 0.55 * (1 - t * 0.6))

    # Little hand on the cup.
    c.circle(360, 352, 12, teal_light)

    return c


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        start = y * stride
        raw += canvas.px[start:start + stride]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    canvas = draw()
    size = write_png(canvas, OUT)
    print(f"Wrote {OUT}: {W}x{H} PNG, {size} bytes")


if __name__ == "__main__":
    main()
