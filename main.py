#!/usr/bin/env python3
"""news-image-20261206: sum up Sunday 6 December 2026's world news in one
1024x1024 PNG newspaper front page. Python 3.13 standard library only.
No network, no randomness, no time: two runs write byte-identical output.

Layout: masthead, one lead story (Reko Diq mine attack, Pakistan), a
right rail (Fujian tunnel fire; F-16 crash near Hormuz), a middle row
(Waltz, Bitcoin, US jobs, House seats) and a bottom row (chess, football).
Every story card names its source and the date 6 December 2026.
"""
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
PAPER2 = (238, 231, 210)
INK = (20, 20, 20)
GREY = (90, 88, 80)
RED = (176, 32, 32)
DARKRED = (130, 20, 20)
BLUE = (30, 78, 140)
SKY = (168, 205, 235)
SEA = (46, 110, 150)
GOLD = (212, 160, 32)
GREEN = (46, 130, 62)
DARKGREEN = (28, 88, 44)
ORANGE = (232, 116, 24)
BROWN = (122, 84, 52)
TAN = (196, 164, 120)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (240, 200, 60)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits, '1' = ink. Authored for this entry.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}


def char_advance(scale):
    return 5 * scale + max(1, scale // 2)


def text_width(text, scale):
    return len(text) * char_advance(scale)


def wrap_text(text, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    adv = char_advance(scale)
    limit = max(1, max_w // adv)
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            trial = w if not cur else cur + " " + w
            if len(trial) <= limit or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = c
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x0, x1, y, c, t=1):
        self.fill_rect(min(x0, x1), y, abs(x1 - x0) + 1, t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.fill_rect(x, min(y0, y1), t, abs(y1 - y0) + 1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - half, cy + dy, half * 2 + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            inner = int(max(0, (r - t) * (r - t) - dy * dy) ** 0.5) if abs(dy) < r - t else 0
            self.fill_rect(cx - half, cy + dy, half - inner, 1, c)
            self.fill_rect(cx + inner, cy + dy, half - inner + 1, 1, c)

    def triangle(self, p1, p2, p3, c):
        pts = sorted([p1, p2, p3], key=lambda p: p[1])
        (x1, y1), (x2, y2), (x3, y3) = pts
        if y1 == y3:
            return
        def interp(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(y1, y3 + 1):
            if y < y2:
                xa = interp(x1, y1, x2, y2, y)
                xb = interp(x1, y1, x3, y3, y)
            else:
                xa = interp(x2, y2, x3, y3, y)
                xb = interp(x1, y1, x3, y3, y)
            self.hline(int(min(xa, xb)), int(max(xa, xb)), y, c)

    def text(self, x, y, s, scale, c):
        adv = char_advance(scale)
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += adv
        return cx

    def text_centred(self, cx, y, s, scale, c):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c)

    def para(self, x, y, s, scale, c, max_w, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        for line in wrap_text(s, scale, max_w):
            self.text(x, y, line, scale, c)
            y += leading
        return y


# ------------------------------------------------------------- PNG writer
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------------ scenes
def scene_mine(c, x, y, w, h):
    """Reko Diq copper mine: desert mountains, headframe, blast, smoke."""
    c.fill_rect(x, y, w, h, SKY)
    c.circle(x + int(w * 0.82), y + 22, 16, YELLOW)
    c.triangle((x, y + h), (x + int(w * 0.30), y + int(h * 0.28)),
               (x + int(w * 0.58), y + h), (168, 140, 108))
    c.triangle((x + int(w * 0.45), y + h), (x + int(w * 0.72), y + int(h * 0.18)),
               (x + w, y + h), (140, 112, 84))
    c.fill_rect(x, y + int(h * 0.78), w, int(h * 0.22), (196, 158, 104))
    # mine headframe tower
    tx = x + int(w * 0.20)
    ty = y + int(h * 0.30)
    c.fill_rect(tx, ty, 8, int(h * 0.52), INK)
    c.fill_rect(tx + 44, ty, 8, int(h * 0.52), INK)
    c.line(tx, ty, tx + 52, ty, INK, 4)
    c.line(tx, ty + 18, tx + 52, ty + 52, INK, 3)
    c.line(tx + 52, ty + 18, tx, ty + 52, INK, 3)
    c.triangle((tx - 6, ty), (tx + 26, ty - 22), (tx + 58, ty), INK)
    # mine buildings
    c.fill_rect(x + int(w * 0.58), y + int(h * 0.60), 90, int(h * 0.20), BROWN)
    c.fill_rect(x + int(w * 0.58) + 100, y + int(h * 0.66), 70, int(h * 0.14), TAN)
    c.fill_rect(x + int(w * 0.58) + 12, y + int(h * 0.64), 14, 14, YELLOW)
    c.fill_rect(x + int(w * 0.58) + 40, y + int(h * 0.64), 14, 14, YELLOW)
    # blast burst + smoke over the pit
    bx, by = x + int(w * 0.44), y + int(h * 0.52)
    c.circle(bx, by, 26, ORANGE)
    c.circle(bx - 18, by + 8, 16, YELLOW)
    c.circle(bx + 18, by + 6, 16, RED)
    c.triangle((bx - 34, by + 14), (bx, by - 34), (bx + 34, by + 14), YELLOW)
    c.circle(bx - 8, by - 34, 14, (120, 116, 110))
    c.circle(bx + 14, by - 44, 17, (140, 136, 130))
    c.circle(bx + 34, by - 30, 12, (120, 116, 110))
    # haul truck
    c.fill_rect(x + int(w * 0.76), y + int(h * 0.72), 64, 18, (60, 60, 60))
    c.circle(x + int(w * 0.76) + 12, y + int(h * 0.72) + 20, 7, BLACK)
    c.circle(x + int(w * 0.76) + 50, y + int(h * 0.72) + 20, 7, BLACK)
    c.rect(x, y, w, h, INK, 2)


def scene_tunnel(c, x, y, w, h):
    """Highway tunnel at night: portal frame, lorry, flames, smoke."""
    c.fill_rect(x, y, w, h, (24, 24, 30))
    c.fill_rect(x, y + int(h * 0.62), w, h - int(h * 0.62), (52, 52, 56))
    # portal frame: two pillars and a top beam
    c.fill_rect(x + 8, y + 4, 14, int(h * 0.62), (96, 96, 102))
    c.fill_rect(x + w - 22, y + 4, 14, int(h * 0.62), (96, 96, 102))
    c.fill_rect(x + 8, y + 4, w - 16, 8, (96, 96, 102))
    # lorry inside the tunnel
    lx = x + int(w * 0.28)
    ly = y + int(h * 0.44)
    c.fill_rect(lx, ly, 64, 16, (150, 40, 30))
    c.fill_rect(lx + 64, ly + 4, 18, 12, (120, 30, 24))
    c.circle(lx + 12, ly + 17, 4, BLACK)
    c.circle(lx + 50, ly + 17, 4, BLACK)
    c.circle(lx + 74, ly + 17, 4, BLACK)
    # flames
    fx = lx + 30
    c.triangle((fx - 18, ly + 2), (fx - 4, ly - 14), (fx + 8, ly + 2), ORANGE)
    c.triangle((fx + 2, ly + 2), (fx + 16, ly - 10), (fx + 26, ly + 2), YELLOW)
    c.triangle((fx - 8, ly + 2), (fx + 6, ly - 6), (fx + 18, ly + 2), RED)
    # smoke curling out of the mouth
    c.circle(x + int(w * 0.78), y + 12, 6, (120, 116, 110))
    c.circle(x + int(w * 0.86), y + 9, 7, (140, 136, 130))
    # road dashes
    for i in range(4):
        c.fill_rect(x + 12 + i * 52, y + int(h * 0.82), 26, 4, YELLOW)
    c.rect(x, y, w, h, INK, 2)


def scene_jet(c, x, y, w, h):
    """F-16 over the sea near Hormuz: jet, parachute, rescue ship."""
    c.fill_rect(x, y, w, h, SKY)
    c.fill_rect(x, y + int(h * 0.66), w, int(h * 0.34), SEA)
    c.fill_rect(x, y + int(h * 0.66), w, 3, WHITE)
    for i in range(5):
        c.hline(x + 10 + i * 46, x + 34 + i * 46, y + int(h * 0.80), WHITE, 2)
    # jet silhouette
    jx, jy = x + int(w * 0.42), y + int(h * 0.36)
    c.triangle((jx, jy), (jx + 74, jy + 10), (jx, jy + 20), (70, 70, 78))
    c.triangle((jx + 30, jy + 2), (jx + 46, jy - 12), (jx + 52, jy + 8), (70, 70, 78))
    c.triangle((jx + 30, jy + 18), (jx + 46, jy + 30), (jx + 52, jy + 12), (70, 70, 78))
    c.triangle((jx + 66, jy + 6), (jx + 88, jy + 10), (jx + 66, jy + 14), ORANGE)
    # parachute + pilot
    px, py = x + int(w * 0.78), y + int(h * 0.46)
    c.triangle((px - 24, py), (px, py - 20), (px + 24, py), RED)
    c.line(px - 24, py, px, py + 18, INK, 2)
    c.line(px + 24, py, px, py + 18, INK, 2)
    c.circle(px, py + 24, 5, INK)
    # rescue ship
    sx = x + 16
    sy = y + int(h * 0.76)
    c.fill_rect(sx, sy, 74, 14, (200, 200, 200))
    c.triangle((sx + 74, sy), (sx + 88, sy), (sx + 74, sy + 14), (200, 200, 200))
    c.fill_rect(sx + 18, sy - 16, 30, 16, (160, 160, 160))
    c.fill_rect(sx + 28, sy - 26, 4, 10, INK)
    c.rect(x, y, w, h, INK, 2)


def scene_whitehouse(c, x, y, w, h):
    """White House front: columns, dome, flag, podium mic."""
    c.fill_rect(x, y, w, h, SKY)
    c.fill_rect(x, y + int(h * 0.72), w, int(h * 0.28), GREEN)
    bx = x + int(w * 0.16)
    by = y + int(h * 0.38)
    bw = int(w * 0.68)
    c.fill_rect(bx, by, bw, int(h * 0.42), WHITE)
    c.rect(bx, by, bw, int(h * 0.42), INK, 2)
    c.triangle((bx - 6, by), (bx + bw // 2, by - 18), (bx + bw + 6, by), WHITE)
    c.circle(bx + bw // 2, by - 18, 8, WHITE)
    for i in range(5):
        cx = bx + 12 + i * (bw - 24) // 4
        c.fill_rect(cx, by + 8, 8, int(h * 0.30), (210, 210, 205))
    c.fill_rect(bx + bw // 2 - 14, by + int(h * 0.24), 28, int(h * 0.18), INK)
    # podium with microphones
    c.fill_rect(x + int(w * 0.10), y + int(h * 0.80), 54, 13, (90, 60, 40))
    c.line(x + int(w * 0.10) + 14, y + int(h * 0.80), x + int(w * 0.10) + 20,
           y + int(h * 0.80) - 10, INK, 2)
    c.circle(x + int(w * 0.10) + 20, y + int(h * 0.80) - 12, 3, INK)
    c.rect(x, y, w, h, INK, 2)


def scene_bitcoin(c, x, y, w, h):
    """Bitcoin coin falling: gold coin, red down chart."""
    c.fill_rect(x, y, w, h, (24, 26, 40))
    cx, cy = x + int(w * 0.30), y + h // 2
    c.circle(cx, cy, 34, GOLD)
    c.ring(cx, cy, 34, (160, 110, 10), 3)
    c.text(cx - 11, cy - 17, "B", 5, (120, 80, 0))
    # falling chart
    pts = [(x + int(w * 0.52), y + 14), (x + int(w * 0.64), y + 26),
           (x + int(w * 0.72), y + 22), (x + int(w * 0.82), y + 44),
           (x + int(w * 0.94), y + 62)]
    for a, b in zip(pts, pts[1:]):
        c.line(a[0], a[1], b[0], b[1], (230, 60, 60), 4)
    ax, ay = pts[-1]
    c.triangle((ax - 12, ay - 4), (ax + 2, ay - 2), (ax - 4, ay + 12), (230, 60, 60))
    c.text(x + int(w * 0.56), y + h - 24, "-50%", 3, (230, 60, 60))
    c.rect(x, y, w, h, INK, 2)


def scene_jobs(c, x, y, w, h):
    """Jobs: falling bars and the 4% unemployment figure."""
    c.fill_rect(x, y, w, h, PAPER2)
    base = y + h - 10
    heights = [34, 28, 22, 16, 10]
    for i, ht in enumerate(heights):
        bx = x + 12 + i * 26
        col = BLUE if i < 3 else RED
        c.fill_rect(bx, base - ht, 18, ht, col)
    c.line(x + 8, base, x + w - 8, base, INK, 3)
    c.text(x + int(w * 0.66), y + 8, "4%", 5, RED)
    c.text(x + int(w * 0.60), y + 46, "jobless", 2, INK)
    c.rect(x, y, w, h, INK, 2)


def scene_capitol(c, x, y, w, h):
    """US Capitol dome and the 258-seat figure."""
    c.fill_rect(x, y, w, h, SKY)
    c.fill_rect(x, y + int(h * 0.74), w, int(h * 0.26), GREEN)
    bx = x + int(w * 0.10)
    by = y + int(h * 0.50)
    bw = int(w * 0.80)
    c.fill_rect(bx, by, bw, int(h * 0.32), WHITE)
    c.rect(bx, by, bw, int(h * 0.32), INK, 2)
    cx = bx + bw // 2
    c.circle(cx, by - 4, 18, WHITE)
    c.fill_rect(cx - 2, by - 26, 4, 10, WHITE)
    for i in range(4):
        colx = bx + 10 + i * (bw - 20) // 3
        c.fill_rect(colx, by + 6, 7, int(h * 0.26) - 2, (210, 210, 205))
    c.rect(x, y, w, h, INK, 2)


def scene_chess(c, x, y, w, h):
    """Chess board mid-game, game 8 drawn."""
    c.fill_rect(x, y, w, h, TAN)
    bs = min(w, h) - 16
    ox, oy = x + (w - bs) // 2, y + (h - bs) // 2
    sq = bs // 8
    for r in range(8):
        for col in range(8):
            colr = WHITE if (r + col) % 2 == 0 else (60, 40, 30)
            c.fill_rect(ox + col * sq, oy + r * sq, sq, sq, colr)
    # a few pieces: white king, black king, pawns
    c.circle(ox + 4 * sq + sq // 2, oy + 7 * sq + sq // 2, sq // 2 - 2, WHITE)
    c.circle(ox + 4 * sq + sq // 2, oy + 0 * sq + sq // 2, sq // 2 - 2, BLACK)
    c.circle(ox + 3 * sq + sq // 2, oy + 6 * sq + sq // 2, sq // 3, WHITE)
    c.circle(ox + 5 * sq + sq // 2, oy + 1 * sq + sq // 2, sq // 3, BLACK)
    c.circle(ox + 2 * sq + sq // 2, oy + 3 * sq + sq // 2, sq // 3, WHITE)
    c.circle(ox + 5 * sq + sq // 2, oy + 4 * sq + sq // 2, sq // 3, BLACK)
    c.rect(ox, oy, sq * 8, sq * 8, INK, 2)
    c.rect(x, y, w, h, INK, 2)


def scene_football(c, x, y, w, h):
    """Football pitch, ball in the net, 3-0 scoreboard."""
    c.fill_rect(x, y, w, h, GREEN)
    for i in range(5):
        c.fill_rect(x, y + i * (h // 5), w, 3, (255, 255, 255))
    c.fill_rect(x + int(w * 0.55), y, 3, h, WHITE)
    # goal + ball
    c.rect(x + 8, y + int(h * 0.30), 34, 44, WHITE, 3)
    c.circle(x + 60, y + int(h * 0.62), 10, WHITE)
    c.circle(x + 60, y + int(h * 0.62), 3, INK)
    # scoreboard
    c.fill_rect(x + int(w * 0.56), y + 8, int(w * 0.40), 30, INK)
    c.text(x + int(w * 0.56) + 8, y + 13, "3-0", 3, WHITE)
    c.rect(x, y, w, h, INK, 2)


# ------------------------------------------------------------------ layout
def card(c, x, y, w, h):
    c.fill_rect(x, y, w, h, (253, 249, 239))
    c.rect(x, y, w, h, INK, 2)


def kicker(c, x, y, s):
    c.text(x, y, s, 2, RED)


def source_line(c, x, y, s):
    c.text(x, y, s, 2, RED)


def masthead(c):
    c.fill_rect(0, 0, W, 112, PAPER)
    c.hline(20, W - 20, 8, INK, 3)
    c.text_centred(W // 2, 18, "THE WORLD TODAY", 7, INK)
    c.text_centred(W // 2, 76, "SUNDAY, 6 DECEMBER 2026", 3, RED)
    c.hline(20, W - 20, 104, INK, 3)


def lead_card(c):
    x, y, w, h = 20, 120, 632, 350
    card(c, x, y, w, h)
    kicker(c, x + 16, y + 12, "LEAD STORY - PAKISTAN")
    hy = c.para(x + 16, y + 34, "MILITANTS STORM COPPER MINE IN PAKISTAN",
                4, INK, w - 32, leading=32)
    scene_mine(c, x + 16, y + 106, w - 32, 118)
    c.para(x + 16, y + 236,
           "Gunmen stormed the Reko Diq copper mine in Balochistan. "
           "Five people were killed and about 30 staff were taken "
           "hostage, including Australian nationals.",
           2, INK, w - 32, leading=18)
    source_line(c, x + 16, y + 306, "Source: Reuters - 6 December 2026")
    return hy


def rail_card(c, x, y, w, h, scene, headline, body, sources):
    card(c, x, y, w, h)
    scene(c, x + 10, y + 8, w - 20, 46)
    c.para(x + 10, y + 60, headline, 3, INK, w - 20, leading=22)
    c.para(x + 10, y + 108, body, 2, INK, w - 20, leading=15)
    sy = y + h - 18 * len(sources) + 2
    for s in sources:
        source_line(c, x + 10, sy, s)
        sy += 18


def mid_card(c, x, y, w, h, scene, headline, body, src1, src2):
    card(c, x, y, w, h)
    scene(c, x + 10, y + 8, w - 20, 64)
    hy = c.para(x + 10, y + 80, headline, 3, INK, w - 20, leading=23)
    c.para(x + 10, hy + 6, body, 2, INK, w - 20, leading=17)
    source_line(c, x + 10, y + h - 38, src1)
    source_line(c, x + 10, y + h - 20, src2)


def bottom_card(c, x, y, w, h, scene, kick, headline, body, src1, src2):
    card(c, x, y, w, h)
    scene(c, x + 10, y + 10, 168, h - 90)
    tx = x + 192
    tw = w - 192 - 12
    kicker(c, tx, y + 14, kick)
    hy = c.para(tx, y + 36, headline, 3, INK, tw, leading=23)
    c.para(tx, hy + 8, body, 2, INK, tw, leading=17)
    source_line(c, tx, y + h - 40, src1)
    source_line(c, tx, y + h - 22, src2)


def build():
    c = Canvas(W, H, PAPER)
    masthead(c)
    lead_card(c)
    rail_card(c, 668, 120, 336, 160, scene_tunnel,
              "26 KILLED IN TUNNEL FIRE IN CHINA",
              "A lorry caught fire in the Jikeng tunnel in Fujian.",
              ["Xinhua - 6 December 2026"])
    rail_card(c, 668, 288, 336, 182, scene_jet,
              "F-16 CRASHES NEAR STRAIT OF HORMUZ",
              "Pilot rescued; Iran seized an unmanned US vessel.",
              ["US Central Command", "6 December 2026"])
    mid_y, mid_h, mid_w = 482, 248, 237
    mid_card(c, 20, mid_y, mid_w, mid_h, scene_whitehouse,
             "WALTZ NAMED PRESS SECRETARY",
             "Announced Friday on Truth Social. Starts 1 Jan 2027.",
             "Reuters / AP", "6 December 2026")
    mid_card(c, 269, mid_y, mid_w, mid_h, scene_bitcoin,
             "BITCOIN BELOW $41,000",
             "Halved in a month on AI encryption fears.",
             "Market reports", "6 December 2026")
    mid_card(c, 518, mid_y, mid_w, mid_h, scene_jobs,
             "US LOSES 6,000 JOBS",
             "Unemployment fell to 4%.",
             "US Labour Dept.", "6 December 2026")
    mid_card(c, 767, mid_y, mid_w, mid_h, scene_capitol,
             "DEMOCRATS WIN 258 SEATS",
             "Largest majority since 1992, results show.",
             "Election results", "6 December 2026")
    bottom_card(c, 20, 742, 484, 230, scene_chess, "WORLD CHESS",
                "GUKESH DRAWS GAME 8 WITH SINDAROV",
                "World Chess Championship stays level after game 8.",
                "Chess reports", "6 December 2026")
    bottom_card(c, 520, 742, 484, 230, scene_football, "SPORT",
                "CHELSEA BEAT LIVERPOOL 3-0",
                "Chelsea won 3-0 at home in the Premier League.",
                "Sports reports", "6 December 2026")
    c.hline(20, W - 20, 982, INK, 2)
    c.text_centred(W // 2, 992,
                   "All stories first reported on Sunday 6 December 2026",
                   2, GREY)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    size = write_png(build(), dst)
    print(f"wrote {dst} ({size} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
