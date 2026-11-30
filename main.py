#!/usr/bin/env python3
"""News image for Sunday 29 November 2026 - pure stdlib PNG painter."""
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# palette
CREAM = (247, 240, 220)
PAPER = (252, 248, 235)
NAVY = (18, 38, 76)
NAVY2 = (28, 58, 110)
RED = (178, 34, 44)
GOLD = (214, 164, 32)
INK = (24, 24, 28)
GREY = (92, 92, 96)
LGREY = (214, 208, 192)
TEAL = (22, 110, 110)
GREEN = (38, 110, 62)
ORANGE = (206, 110, 30)
SKY = (168, 200, 226)
SEA = (64, 120, 170)
SAND = (226, 198, 140)
BROWN = (120, 78, 44)
WHITE = (255, 255, 255)
BLACK = (8, 8, 10)
PINK = (226, 150, 160)
PURPLE = (96, 64, 140)

BUF = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        BUF[i] = c[0]
        BUF[i + 1] = c[1]
        BUF[i + 2] = c[2]


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(xx, yy, c)


def frame(x, y, w, h, c, t=2):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


def hline(x, y, w, c, t=1):
    rect(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    rect(x, y, t, h, c)


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                px(xx, yy, c)


def ring(cx, cy, r, c, t=2):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if (r - t) * (r - t) <= d <= r * r:
                px(xx, yy, c)


def tri(x, y, s, c, up=True):
    for i in range(s):
        wdt = i if up else s - i
        yy = y + (s - i) if up else y + i
        for xx in range(x - wdt, x + wdt + 1):
            px(xx, yy, c)


def dots(x, y, w, h, c, step=7, r=1, off=0):
    yy = y
    row = 0
    while yy < y + h:
        xx = x + (off if row % 2 else 0)
        while xx < x + w:
            circle(xx, yy, r, c)
            xx += step
        yy += step
        row += 1


def diag(x, y, n, dx, dy, c):
    for i in range(n):
        px(x + i * dx, y + i * dy, c)
        px(x + i * dx + 1, y + i * dy, c)


def halftone(x, y, w, h, c, step=6):
    """Dot-shade gradient: sparse small dots up top, denser and bigger low."""
    yy = y
    row = 0
    while yy < y + h:
        frac = (yy - y) / max(1, h)
        r = 1 if frac < 0.55 else 2
        xx = x + (step // 2 if row % 2 else 0)
        while xx < x + w:
            if (row * 7 + xx // step) % (3 if frac < 0.35 else 2) == 0:
                circle(xx, yy, r, c)
            xx += step
        yy += step
        row += 1


def grain(x, y, w, h, c):
    """Very light paper grain for text areas."""
    yy = y
    row = 0
    while yy < y + h:
        xx = x + (5 if row % 2 else 0)
        while xx < x + w:
            if (xx * 3 + yy * 7) % 29 == 0:
                px(xx, yy, c)
            xx += 11
        yy += 7
        row += 1


def speckle(x, y, w, h, dark, light, mod=19):
    """Deterministic two-tone print speckle: the dot-shade print texture."""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            hv = ((xx * 73856093) ^ (yy * 19349663)) % mod
            if hv == 0:
                px(xx, yy, dark)
            elif hv == 7:
                px(xx, yy, light)


def horizon(x, y, w, hy, c):
    hline(x, y + hy, w, c, 2)


# 5x7 bitmap font, rows as 5-bit numbers
FONT = {
    "A": (14, 17, 17, 31, 17, 17, 17), "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14), "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31), "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15), "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14), "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17), "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17), "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14), "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13), "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30), "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14), "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17), "X": (17, 10, 4, 4, 4, 10, 17),
    "Y": (17, 10, 4, 4, 4, 4, 4), "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14), "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 2, 4, 8, 31), "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2), "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14), "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14), "9": (14, 17, 17, 15, 1, 2, 12),
    " ": (0, 0, 0, 0, 0, 0, 0), ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 12, 4, 8), ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 4, 8), "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 2, 4, 0, 4), "-": (0, 0, 0, 31, 0, 0, 0),
    "'": (4, 4, 8, 0, 0, 0, 0), '"': (10, 10, 10, 0, 0, 0, 0),
    "(": (2, 4, 8, 8, 8, 4, 2), ")": (8, 4, 2, 2, 2, 4, 8),
    "/": (1, 1, 2, 4, 8, 16, 16), "+": (0, 4, 4, 31, 4, 4, 0),
    "%": (24, 25, 2, 4, 8, 19, 3), "$": (4, 15, 20, 14, 5, 30, 4),
    "&": (12, 18, 20, 8, 21, 18, 13), "=": (0, 0, 31, 0, 31, 0, 0),
    "<": (2, 4, 8, 16, 8, 4, 2), ">": (8, 4, 2, 1, 2, 4, 8),
    "*": (0, 21, 14, 31, 14, 21, 0), "#": (10, 10, 31, 10, 31, 10, 10),
    "M_BULLET": (0, 0, 14, 14, 14, 0, 0),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, c, scale=1):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (16 >> col):
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def wrap(s, max_chars):
    words = s.split()
    lines = []
    cur = ""
    for wd in words:
        nxt = wd if not cur else cur + " " + wd
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_wrap(x, y, s, c, scale, max_chars, line_h, max_lines=99):
    lines = wrap(s, max_chars)[:max_lines]
    for i, ln in enumerate(lines):
        draw_text(x, y + i * line_h, ln, c, scale)
    return y + len(lines) * line_h


def chip(x, y, label, c):
    wdt = text_w(label, 1) + 8
    rect(x, y, wdt, 11, c)
    draw_text(x + 4, y + 2, label, WHITE, 1)
    return x + wdt + 4


def save_png(path):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += BUF[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp) + chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---------- mini scenes (dot-shade poster style) ----------

def scene_ballot(x, y, w, h):
    rect(x, y, w, h, (198, 60, 60))
    dots(x, y, w, h // 2, (226, 120, 120), 9, 1)
    halftone(x, y + h // 3, w, h * 2 // 3, (168, 44, 44))
    # bunting across the top
    for bx2 in range(x + 6, x + w - 10, 18):
        tri(bx2 + 7, y + 2, 6, GOLD if (bx2 // 18) % 2 else PAPER)
        diag(bx2, y + 2, 6, 2, 1, PAPER)
    rect(x, y + h - 18, w, 18, (120, 30, 34))
    # crowd silhouettes, two rows deep
    for i, cx in enumerate(range(x + 14, x + w - 8, 22)):
        circle(cx, y + h - 26, 5, NAVY)
        rect(cx - 5, y + h - 21, 10, 12, NAVY)
    for cx in range(x + 24, x + w - 14, 30):
        circle(cx, y + h - 20, 4, (10, 20, 44))
        rect(cx - 4, y + h - 16, 8, 8, (10, 20, 44))
    # ballot box with label band
    bx, by = x + w // 2 - 30, y + 24
    rect(bx, by, 60, 34, PAPER)
    frame(bx, by, 60, 34, NAVY, 2)
    rect(bx + 8, by + 13, 44, 5, NAVY)
    rect(bx + 15, by - 6, 30, 12, WHITE)
    frame(bx + 15, by - 6, 30, 12, RED, 1)
    draw_text(bx + 19, by - 3, "VOTE", RED, 1)


def scene_sea_ship(x, y, w, h):
    rect(x, y, w, h, SKY)
    dots(x, y, w, h // 2, WHITE, 10, 1)
    rect(x, y + h - 26, w, 26, SEA)
    dots(x, y + h - 24, w, 22, (140, 190, 230), 8, 1)
    halftone(x, y + h - 26, w, 26, (44, 92, 140), 5)
    # clouds, three puffs
    for cx2, cy2 in ((x + 30, y + 10), (x + 52, y + 13), (x + 120, y + 8)):
        circle(cx2, cy2, 6, WHITE)
        circle(cx2 + 8, cy2 + 2, 4, WHITE)
    # distant second ship on the horizon
    rect(x + w - 52, y + h - 34, 26, 5, (70, 76, 84))
    rect(x + w - 40, y + h - 40, 8, 6, (90, 96, 104))
    # tanker hull, mid and fore layers
    hx, hy = x + 16, y + h - 38
    rect(hx, hy, w - 32, 12, (52, 52, 58))
    rect(hx + 10, hy - 10, w - 70, 10, (150, 44, 44))
    rect(hx + w - 62, hy - 20, 18, 20, PAPER)
    frame(hx + w - 62, hy - 20, 18, 20, NAVY, 1)
    circle(x + w - 26, y + 14, 7, GOLD)
    # mine
    circle(x + 26, y + h - 16, 6, BLACK)
    for a in range(8):
        px(x + 26 + (a % 3 - 1) * 8, y + h - 16 + (a // 3 - 1) * 8, BLACK)


def scene_drones(x, y, w, h):
    rect(x, y, w, h, (44, 54, 92))
    dots(x, y, w, h, (110, 130, 180), 9, 1)
    rect(x, y + h - 14, w, 14, (24, 28, 40))
    for cx, cy in ((x + 24, y + 14), (x + 62, y + 24), (x + 104, y + 12),
                   (x + 140, y + 26), (x + 84, y + 40), (x + 44, y + 34),
                   (x + 124, y + 38), (x + 152, y + 8)):
        rect(cx - 7, cy - 2, 14, 4, GOLD)
        rect(cx - 2, cy - 6, 4, 12, GOLD)
        circle(cx, cy, 2, RED)
    # searchlight beams from the rooftops
    diag(x + 20, y + h - 30, 14, 2, -2, (200, 210, 235))
    diag(x + w - 30, y + h - 34, 12, -2, -2, (200, 210, 235))
    halftone(x, y + h - 20, w, 12, (70, 84, 130), 5)
    # ruined rooftops
    rect(x + 8, y + h - 30, 30, 16, (90, 84, 78))
    rect(x + w - 44, y + h - 34, 34, 20, (90, 84, 78))
    tri(x + 8, y + h - 46, 15, (60, 56, 52))
    tri(x + w - 44, y + h - 50, 16, (60, 56, 52))


def scene_troops(x, y, w, h):
    rect(x, y, w, h, SAND)
    dots(x, y, w, h // 2, (240, 220, 170), 9, 1)
    rect(x, y + h - 16, w, 16, BROWN)
    circle(x + w - 24, y + 14, 8, ORANGE)
    for cx in range(x + 16, x + w - 30, 26):
        circle(cx, y + h - 34, 5, GREEN)
        rect(cx - 5, y + h - 29, 10, 14, GREEN)
        rect(cx + 5, y + h - 26, 10, 3, INK)
    # kit bags at their feet + a second flag
    for cx in range(x + 22, x + w - 30, 26):
        rect(cx - 3, y + h - 15, 7, 6, (52, 84, 40))
    vline(x + w - 34, y + 6, 16, INK, 1)
    rect(x + w - 34, y + 6, 11, 7, (200, 40, 40))
    halftone(x, y + h - 18, w, 10, (160, 128, 84), 5)
    rect(x + 8, y + 8, 30, 18, GREEN)
    circle(x + 19, y + 17, 5, WHITE)


def scene_gaza(x, y, w, h):
    rect(x, y, w, h, (216, 200, 168))
    dots(x, y, w, h // 2, (240, 228, 196), 10, 1)
    rect(x, y + h - 14, w, 14, (150, 128, 92))
    # tents row
    for tx in range(x + 8, x + w - 26, 34):
        tri(tx + 12, y + h - 42, 13, TEAL)
        rect(tx, y + h - 28, 26, 14, (240, 240, 240))
    # flag pole + aid truck
    vline(x + w - 20, y + 8, 34, INK, 2)
    rect(x + w - 20, y + 8, 16, 10, WHITE)
    circle(x + w - 44, y + 12, 6, GOLD)
    # water jars in front of the tents
    for jx in range(x + 60, x + w - 40, 18):
        rect(jx, y + h - 22, 6, 8, ORANGE)
    halftone(x, y + h - 16, w, 9, (178, 152, 108), 5)
    rect(x + 10, y + h - 48, 30, 12, WHITE)
    frame(x + 10, y + h - 48, 30, 12, RED, 1)
    draw_text(x + 14, y + h - 45, "AID", RED, 1)


def scene_talks(x, y, w, h):
    rect(x, y, w, h, NAVY2)
    dots(x, y, w, h, (70, 100, 160), 11, 1)
    rect(x, y + h - 20, w, 20, (14, 26, 52))
    # two figures facing, table between
    circle(x + 30, y + 22, 8, PAPER)
    rect(x + 22, y + 30, 16, 20, PAPER)
    circle(x + w - 30, y + 22, 8, GOLD)
    rect(x + w - 38, y + 30, 16, 20, GOLD)
    rect(x + w // 2 - 22, y + h - 30, 44, 8, BROWN)
    draw_text(x + w // 2 - 18, y + 8, "NO DEAL", WHITE, 1)
    # window lights behind them + paper stacks on the table
    for wx in range(x + 8, x + w - 8, 16):
        rect(wx, y + 6, 5, 5, (240, 210, 120))
    rect(x + w // 2 - 16, y + h - 36, 12, 6, PAPER)
    rect(x + w // 2 + 6, y + h - 35, 10, 5, PAPER)


def scene_jets(x, y, w, h):
    rect(x, y, w, h, (120, 140, 160))
    dots(x, y, w, h, (170, 190, 205), 9, 1)
    rect(x, y + h - 16, w, 16, (70, 74, 66))
    for jx, jy in ((x + 26, y + 12), (x + 78, y + 22), (x + 128, y + 10)):
        tri(jx, jy, 8, INK)
        rect(jx - 12, jy + 8, 24, 4, INK)
    circle(x + 30, y + h - 30, 6, ORANGE)
    circle(x + w - 36, y + h - 36, 8, RED)
    # smoke plumes rising in dot-shade
    for sx, sy in ((x + 30, y + h - 44), (x + w - 36, y + h - 52)):
        circle(sx, sy, 5, (200, 200, 200))
        circle(sx + 4, sy - 8, 7, (214, 214, 214))
        circle(sx + 9, sy - 16, 9, (228, 228, 228))
    halftone(x, y + h - 18, w, 10, (96, 106, 120), 5)
    rect(x + 8, y + h - 34, 22, 18, (96, 92, 84))
    rect(x + w - 60, y + h - 30, 26, 14, (96, 92, 84))


def scene_school(x, y, w, h):
    rect(x, y, w, h, (196, 178, 150))
    rect(x, y + h - 14, w, 14, (130, 108, 78))
    rect(x + 16, y + 16, 64, 34, (168, 60, 52))
    tri(x + 16, y + 0, 32, (110, 40, 36))
    rect(x + 40, y + 30, 14, 20, PAPER)
    # dust burst
    for dx, dy, r in ((120, 18, 9), (138, 30, 12), (112, 36, 7), (150, 14, 6)):
        circle(x + dx, y + dy, r, (226, 214, 190))
    dots(x, y, w, h, WHITE, 13, 1)
    # two trees flanking the school + fallen bricks
    circle(x + w - 18, y + 22, 8, GREEN)
    rect(x + w - 20, y + 28, 4, 14, BROWN)
    for bx3 in range(x + 90, x + w - 30, 12):
        rect(bx3, y + h - 20, 7, 4, (150, 60, 50))


def scene_island_vote(x, y, w, h):
    rect(x, y, w, h, SEA)
    dots(x, y, w, h, (150, 195, 235), 9, 1)
    # island
    for i in range(16):
        rect(x + 30 + i * 2, y + 22 + (i if i < 8 else 16 - i), w - 60 - i * 4, 3, GREEN)
    rect(x + w // 2 - 24, y + 12, 48, 16, PAPER)
    frame(x + w // 2 - 24, y + 12, 48, 16, RED, 1)
    draw_text(x + w // 2 - 19, y + 17, "TAIPEI", RED, 1)
    circle(x + 22, y + 14, 6, GOLD)
    # two small boats with sails on the water
    for bx4 in (x + 18, x + w - 34):
        rect(bx4, y + h - 16, 16, 4, BROWN)
        tri(bx4 + 8, y + h - 30, 7, WHITE)
    halftone(x, y + h - 14, w, 8, (44, 92, 140), 5)


def scene_court(x, y, w, h):
    rect(x, y, w, h, (84, 74, 96))
    dots(x, y, w, h // 2, (130, 118, 150), 11, 1)
    # columns
    for cx in range(x + 14, x + w - 8, 24):
        rect(cx, y + 16, 10, 34, PAPER)
    rect(x + 6, y + 8, w - 12, 8, GOLD)
    rect(x + 6, y + h - 14, w - 12, 8, GOLD)
    # steps up to the bench + gavel block
    rect(x + 20, y + h - 22, w - 40, 4, (150, 140, 160))
    rect(x + 30, y + h - 26, w - 60, 4, (170, 160, 180))
    draw_text(x + w // 2 - 12, y + 24, "ICC", NAVY, 2)


def scene_ebola(x, y, w, h):
    rect(x, y, w, h, (240, 226, 200))
    dots(x, y, w, h, (226, 190, 150), 9, 1)
    # treatment tent + cross
    tri(x + 44, y + 8, 30, TEAL)
    rect(x + 16, y + 38, 60, 20, WHITE)
    frame(x + 16, y + 38, 60, 20, TEAL, 1)
    rect(x + 41, y + 42, 10, 12, RED)
    rect(x + 37, y + 46, 18, 4, RED)
    # virus dots
    for cx, cy in ((120, 16), (142, 34), (110, 44)):
        circle(cx, cy, 6, PURPLE)
        circle(cx, cy, 2, WHITE)
    # second smaller tent + supply crates
    tri(x + 118, y + 26, 16, (30, 90, 90))
    rect(x + 104, y + 42, 30, 12, WHITE)
    rect(x + 128, y + h - 14, 12, 8, BROWN)
    rect(x + 142, y + h - 12, 10, 6, BROWN)


def scene_quake(x, y, w, h):
    rect(x, y, w, h, (238, 214, 178))
    rect(x, y + h - 14, w, 14, BROWN)
    # cracked ground
    for sx in (20, 60, 105, 140):
        diag(x + sx, y + h - 14, 8, 2, -2, BLACK)
    # buildings, one tilted
    rect(x + 10, y + 14, 26, 36, (150, 150, 158))
    rect(x + 44, y + 8, 26, 42, (120, 124, 140))
    for i in range(6):
        rect(x + 84 + (i % 2) * 4, y + 16 + i * 3, 24, 30, (170, 164, 150))
    draw_text(x + 112, y + 10, "5.0", RED, 2)
    dots(x, y, w, 12, WHITE, 10, 1)
    # rubble pile + a tilted street sign
    for rx2 in range(x + 96, x + w - 16, 10):
        rect(rx2, y + h - 20, 8, 5, (140, 132, 118))
    vline(x + 130, y + 20, 18, INK, 2)
    rect(x + 122, y + 14, 20, 8, RED)


def scene_measles(x, y, w, h):
    rect(x, y, w, h, (210, 234, 214))
    dots(x, y, w, h, (170, 214, 180), 10, 1)
    # syringe + shield
    diag(x + 24, y + 40, 12, 3, -3, NAVY)
    rect(x + 52, y + 6, 12, 26, TEAL)
    rect(x + 55, y + 32, 6, 10, NAVY)
    circle(x + 118, y + 28, 16, GREEN)
    draw_text(x + 107, y + 24, "OK", WHITE, 1)
    # falling chart
    pts = [(86, 12), (102, 20), (118, 30), (134, 42), (150, 50)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay))
        for i in range(n):
            px(x + ax + (bx - ax) * i // n, y + ay + (by - ay) * i // n, RED)
            px(x + ax + (bx - ax) * i // n, y + ay + (by - ay) * i // n + 1, RED)
    # chart axes + three child figures holding hands
    vline(x + 82, y + 6, 48, GREY, 1)
    hline(x + 82, y + 54, 76, GREY, 1)
    for cx3 in range(x + 18, x + 66, 20):
        circle(cx3, y + h - 22, 4, NAVY2)
        rect(cx3 - 4, y + h - 18, 8, 10, NAVY2)


SCENES = {
    "ballot": scene_ballot, "ship": scene_sea_ship, "drones": scene_drones,
    "troops": scene_troops, "gaza": scene_gaza, "talks": scene_talks,
    "jets": scene_jets, "school": scene_school, "island": scene_island_vote,
    "court": scene_court, "ebola": scene_ebola, "quake": scene_quake,
    "measles": scene_measles,
}

# ---------- story data: 13 panels + 20 briefs = 33 ----------
LEADS = [
    {"n": 1, "scene": "ballot", "place": "MADRID, SPAIN", "status": "REPORTED",
     "src": "GUARDIAN / REUTERS",
     "head": "SPAIN'S RIGHT WINS MAJORITY; SANCHEZ CONCEDES",
     "body": "PP 133 SEATS + VOX 52 = 185, PAST THE 176 NEEDED. PSOE 115. "
             "SANCHEZ, PM SINCE 2018, CALLED IT A 'SAD NIGHT' AS 98%+ WAS COUNTED."},
    {"n": 2, "scene": "ship", "place": "STRAIT OF HORMUZ, IRAN", "status": "REPORTED",
     "src": "CBS / MIDDLE EAST EYE",
     "head": "TWO TANKERS HIT MINES IN HORMUZ; US DISABLES SHIP",
     "body": "IRGC SAYS 2 TANKERS STRUCK NAVAL MINES. CENTCOM SAYS US DISABLED A "
             "SHIP BREACHING THE BLOCKADE AND DESTROYED A MINE-LAYING SEA DRONE."},
    {"n": 3, "scene": "drones", "place": "ZAPORIZHZHIA, UKRAINE", "status": "CLAIM",
     "src": "CBS / EURONEWS",
     "head": "RUSSIA SAYS 1,246 DRONES DOWNED; 10+ KILLED",
     "body": "MOSCOW CLAIMS 1,246 UKRAINIAN DRONES SHOT DOWN OVERNIGHT. STRIKES "
             "KILLED AT LEAST 10 IN ZAPORIZHZHIA, ODESA AND KHARKIV; A GIRL OF 14 "
             "WAS PULLED ALIVE FROM RUBBLE."},
]

PANELS = [
    {"n": 4, "scene": "troops", "place": "JEDDAH, SAUDI", "status": "REPORTED",
     "src": "BBC / PBS", "head": "PAKISTAN SENDS TROOPS AS HOUTHIS HIT SAUDI SITES",
     "body": "FIRST DEPLOYMENT UNDER AUG DEFENCE PACT. COALITION DOWNED 3 CRUISE MISSILES."},
    {"n": 5, "scene": "gaza", "place": "GAZA", "status": "REPORTED",
     "src": "FRANCE 24 / LE MONDE", "head": "ISRAEL APPROVES PILOT GAZA STABILIZATION FORCE",
     "body": "CARETAKER GOVT OKAYS FIRST FOREIGN FORCE ENTRY TO HELP DISARM HAMAS."},
    {"n": 6, "scene": "talks", "place": "TEL AVIV, ISRAEL", "status": "REPORTED",
     "src": "AL JAZEERA / GUARDIAN", "head": "EISENKOT ENDS UNITY TALKS WITH NETANYAHU",
     "body": "ROTATION OFFER REJECTED AFTER 2-HOUR TALKS. HIS BLOC HOLDS 48 OF 120 SEATS."},
    {"n": 7, "scene": "jets", "place": "MYANMAR", "status": "REPORTED",
     "src": "AL JAZEERA / GUARDIAN", "head": "MYANMAR AIRSTRIKES KILL 60+, WEDDING HIT",
     "body": "OPPOSITION SAYS UP TO 70 DEAD ACROSS SHAN, RAKHINE, MAGWAY: WEDDING, MARKET, SCHOOL."},
    {"n": 8, "scene": "school", "place": "ASADABAD, AFGHAN.", "status": "REPORTED",
     "src": "GUARDIAN / AP", "head": "BLAST NEAR SCHOOL KILLS 10 STUDENTS",
     "body": "110 WOUNDED. OFFICIAL BLAMES NEGLIGENCE AT A NEARBY MINING EXPLOSIVES DEPOT."},
    {"n": 9, "scene": "island", "place": "TAIPEI, TAIWAN", "status": "REPORTED",
     "src": "GUARDIAN / BBC", "head": "DPP GAINS IN LOCAL VOTE; KMT KEEPS TAIPEI",
     "body": "DPP NEARLY DOUBLES AREAS HELD. VOTERS ALSO BACK ENDING NUCLEAR-FREE POLICY."},
    {"n": 10, "scene": "court", "place": "THE HAGUE", "status": "REPORTED",
     "src": "BBC / CBC", "head": "DUTERTE ICC TRIAL SET TO OPEN",
     "body": "EX-PRESIDENT, 81, FACES CRIMES AGAINST HUMANITY CHARGES OVER DRUG-WAR KILLINGS."},
    {"n": 11, "scene": "ebola", "place": "DR CONGO", "status": "REPORTED",
     "src": "APA / AFRICANEWS", "head": "EBOLA DEATHS IN CONGO PASS 6,000",
     "body": "GRIM MILESTONE. A NEWBORN, HEMA, SURVIVED AFTER BIRTH IN A TREATMENT CENTRE."},
    {"n": 12, "scene": "quake", "place": "LOS ANGELES, USA", "status": "REPORTED",
     "src": "BBC / USGS REPORTS", "head": "MAGNITUDE 5.0 QUAKE SHAKES LOS ANGELES",
     "body": "90+ AFTERSHOCKS OFF MANHATTAN BEACH. LAX WINDOWS SHATTERED; NO INJURIES REPORTED."},
    {"n": 13, "scene": "measles", "place": "GENEVA / WORLD", "status": "REPORTED",
     "src": "WHO VIA AFRICANEWS", "head": "MEASLES DEATHS HIT HISTORIC LOW - WHO",
     "body": "VACCINATION HAS SAVED 60M+ LIVES SINCE 2000. WHO WARNS VACCINE GAPS REMAIN."},
]

BRIEFS = [
    ("GEORGIA", "TENS OF THOUSANDS RALLY IN TBILISI FOR EU - EURONEWS"),
    ("UK", "DWP SYSTEMS OFFLINE AFTER CYBERATTACK - SCMP"),
    ("USA TECH", "SPACEX: STARLINK-IRAN REPORT 'PATENTLY FALSE' - REUTERS"),
    ("USA EDU", "COLLEGE BOARD HACK: AI USED, EMAILS EXPOSED - AP"),
    ("ENERGY", "OPEC+ TO HOLD OUTPUT STEADY - THE NATIONAL"),
    ("FRANCE", "S&P: A+ KEPT, OUTLOOK NOW NEGATIVE - FRANCE 24"),
    ("USA BANKS", "UNITED FIDELITY SEIZED, $5.9BN ASSETS - GUARDIAN"),
    ("SUDAN", "DRONES KILL 14 CIVILIANS IN W.KORDOFAN - HINDU"),
    ("GREECE", "CRETE: 2,000 ARRIVE IN 24H, 1,000+ RESCUED - BBC"),
    ("BANGLADESH", "2 DEAD IN CLASHES BEFORE HASINA RETURN - HINDU"),
    ("IRAN MONEY", "RIAL AT RECORD 3M PER DOLLAR - BBC PERSIAN"),
    ("ALBANIA", "TIRANA PROTESTS: TEAR GAS, 30 HURT - EURONEWS"),
    ("SWITZERLAND", "ARMS EXPORTS EASED; LOUD FIREWORKS BANNED - BBC"),
    ("AUSTRALIA", "COALITION WINS VICTORIA STATE VOTE - GUARDIAN"),
    ("RUGBY", "FRANCE 40-34 SOUTH AFRICA, 1ST NATIONS TITLE - RFI"),
    ("FOOTBALL", "PALMEIRAS 1-0 ESTUDIANTES, 4TH LIBERTADORES - FIFA"),
    ("F1 QATAR", "ANTONELLI WINS QATAR GP, RUSSELL 2ND - AL JAZEERA"),
    ("TENNIS", "ITALY 2-1 SPAIN: 4TH STRAIGHT DAVIS CUP - REPORTS"),
    ("LAOS", "LAOS LEAVES UN LEAST-DEVELOPED LIST - SCMP"),
    ("JAPAN", "BIRTHS RISE, FIRST TIME IN 11 YEARS - JAPAN TIMES"),
]

NUMBERS = [
    ("1,246", "DRONES DOWNED CLAIM"),
    ("185", "PP+VOX SEATS OF 350"),
    ("6,000+", "EBOLA DEATHS, CONGO"),
    ("5.0", "MAGNITUDE LOS ANGELES"),
    ("$5.9BN", "SEIZED BANK ASSETS"),
    ("2,000", "CRETE ARRIVALS 24H"),
]

REGIONS = [
    ("EUROPE 12", (28, 58, 110)), ("MIDDLE EAST 6", (206, 110, 30)),
    ("ASIA 7", (178, 34, 44)), ("AFRICA 2", (38, 110, 62)),
    ("N.AMERICA 4", (96, 64, 140)), ("S.AMERICA 1", (22, 110, 110)),
    ("OCEANIA 1", (214, 164, 32)),
]

CLOCK = [
    ("TPE 09:00", "TAIWAN RESULTS LAND"),
    ("KBL 11:30", "ASADABAD BLAST NEWS"),
    ("JED 14:00", "PAKISTAN SEND-OFF"),
    ("HAG 16:00", "DUTERTE CASE FOCUS"),
    ("MAD 20:00", "SPAIN POLLS CLOSE"),
    ("MAD 21:30", "SANCHEZ CONCEDES"),
    ("LUS 20:30", "ANTONELLI WINS GP"),
    ("LAX 23:00", "AFTERSHOCKS PASS 90"),
]

DATE_CHECK = [
    "ICJ MYANMAR GENOCIDE RULING: 19 NOV",
    "BONDI ATTACK HONOURED TODAY: DEC 2025",
    "HORMUZ WAR BEGAN: MARCH 2026",
    "60M MEASLES LIVES SAVED: SINCE 2000",
    "THANKSGIVING DAY ITSELF: 26 NOV",
]

# map pins: (num, x-frac, y-frac) inside map box
PINS = [
    (1, 0.215, 0.315), (2, 0.565, 0.43), (3, 0.325, 0.205), (4, 0.545, 0.45),
    (5, 0.525, 0.405), (6, 0.505, 0.375), (7, 0.705, 0.465), (8, 0.645, 0.40),
    (9, 0.805, 0.445), (10, 0.225, 0.20), (11, 0.495, 0.585), (12, 0.055, 0.36),
    (13, 0.262, 0.248),
]


# ---------- page layout ----------

def status_colour(st):
    return {"REPORTED": TEAL, "CLAIM": ORANGE, "FORECAST": PURPLE}.get(st, GREY)


def draw_lead(x, y, w, h, st):
    rect(x, y, w, h, PAPER)
    grain(x + 4, y + 110, w - 8, h - 122, LGREY)
    speckle(x + 4, y + 110, w - 8, h - 122, LGREY, WHITE, 29)
    frame(x, y, w, h, NAVY, 2)
    SCENES[st["scene"]](x + 3, y + 3, w - 6, 104)
    halftone(x + 3, y + 58, w - 6, 28, (26, 30, 44), 6)
    speckle(x + 3, y + 3, w - 6, 84, (96, 96, 100), (208, 208, 200), 21)
    # integrated label band over scene foot
    rect(x + 3, y + 88, w - 6, 19, NAVY)
    draw_text(x + 9, y + 94, "%d  %s" % (st["n"], st["place"]), WHITE, 1)
    chip(x + w - text_w(st["status"], 1) - 14, y + 92, st["status"],
         status_colour(st["status"]))
    yy = draw_wrap(x + 8, y + 114, st["head"], INK, 2, 26, 17, 3)
    draw_wrap(x + 8, yy + 3, st["body"], (52, 52, 58), 1, 52, 10, 6)
    draw_text(x + 8, y + h - 13, "SOURCE: " + st["src"], GREY, 1)


def draw_panel(x, y, w, h, st):
    rect(x, y, w, h, PAPER)
    grain(x + 3, y + 60, w - 6, h - 72, LGREY)
    speckle(x + 3, y + 60, w - 6, h - 72, LGREY, WHITE, 29)
    frame(x, y, w, h, NAVY, 1)
    SCENES[st["scene"]](x + 2, y + 2, w - 4, 56)
    halftone(x + 2, y + 30, w - 4, 13, (26, 30, 44), 6)
    speckle(x + 2, y + 2, w - 4, 42, (96, 96, 100), (208, 208, 200), 21)
    rect(x + 2, y + 44, w - 4, 14, NAVY)
    draw_text(x + 6, y + 48, "%d %s" % (st["n"], st["place"]), WHITE, 1)
    yy = draw_wrap(x + 6, y + 63, st["head"], INK, 1, 31, 9, 4)
    draw_wrap(x + 6, yy + 2, st["body"], (52, 52, 58), 1, 31, 9, 4)
    draw_text(x + 6, y + h - 11, st["src"], GREY, 1)
    chip(x + w - text_w(st["status"], 1) - 12, y + 46, st["status"],
         status_colour(st["status"]))


def draw_map(x, y, w, h):
    rect(x, y, w, h, (226, 234, 240))
    frame(x, y, w, h, NAVY, 2)
    draw_text(x + 8, y + 7, "WHERE: DOTTED WORLD - PINS 1-13 = PANELS", NAVY, 1)
    # dotted continents: rough land blobs made of dot rows
    land = [
        (0.03, 0.30, 0.20, 0.16), (0.10, 0.48, 0.10, 0.20),
        (0.23, 0.20, 0.14, 0.14), (0.25, 0.36, 0.13, 0.10),
        (0.44, 0.24, 0.10, 0.12), (0.47, 0.40, 0.16, 0.26),
        (0.58, 0.22, 0.34, 0.20), (0.66, 0.44, 0.16, 0.18),
        (0.82, 0.62, 0.12, 0.12),
    ]
    for fx, fy, fw, fh in land:
        dots(x + int(fx * w), y + 20 + int(fy * (h - 24)),
             int(fw * w), int(fh * (h - 24)), (96, 130, 96), 5, 1)
    dots(x + 6, y + 24, w - 12, h - 30, (196, 210, 220), 13, 1)
    speckle(x + 3, y + 22, w - 6, h - 26, (120, 140, 150), (250, 252, 252), 23)
    for num, fx, fy in PINS:
        cx = x + int(fx * w)
        cy = y + 20 + int(fy * (h - 24))
        circle(cx, cy, 8, RED)
        label = str(num)
        draw_text(cx - text_w(label, 1) // 2, cy - 3, label, WHITE, 1)


def build():
    rect(0, 0, W, H, CREAM)
    # masthead
    rect(0, 0, W, 84, NAVY)
    dots(0, 0, W, 84, NAVY2, 13, 1)
    draw_text(14, 8, "THE WORLD IN ONE PAGE - DAILY NEWS IMAGE", GOLD, 1)
    draw_text(14, 22, "Sunday 29 November 2026", WHITE, 4)
    draw_text(760, 10, "33 STORIES", GOLD, 2)
    draw_text(760, 32, "13 PICTURED + 20 BRIEFS", WHITE, 1)
    draw_text(760, 46, "EVERY STORY SOURCED", WHITE, 1)
    draw_text(760, 60, "CHIPS: REPORTED/CLAIM", WHITE, 1)
    hline(0, 84, W, RED, 4)
    # by the numbers
    draw_text(12, 94, "BY THE NUMBERS", NAVY, 2)
    nx = 190
    for val, lab in NUMBERS:
        rect(nx, 90, 132, 38, PAPER)
        frame(nx, 90, 132, 38, GOLD, 1)
        draw_text(nx + 6, 94, val, RED, 2)
        for i, ln in enumerate(wrap(lab, 21)[:2]):
            draw_text(nx + 6, 112 + i * 8, ln, GREY, 1)
        nx += 137
    # leads
    lw = (W - 24 - 16) // 3
    for i, st in enumerate(LEADS):
        draw_lead(12 + i * (lw + 8), 134, lw, 234, st)
    # panels: 5 + 5
    pw = (W - 24 - 32) // 5
    for i, st in enumerate(PANELS[:5]):
        draw_panel(12 + i * (pw + 8), 374, pw, 168, st)
    for i, st in enumerate(PANELS[5:]):
        draw_panel(12 + i * (pw + 8), 548, pw, 168, st)
    # bottom row: map | also on | clock + date check
    by = 722
    draw_map(12, by, 300, 218)
    ax = 320
    rect(ax, by, 400, 218, PAPER)
    speckle(ax + 3, by + 3, 394, 212, LGREY, WHITE, 29)
    frame(ax, by, 400, 218, NAVY, 2)
    draw_text(ax + 8, by + 7, "ALSO ON SUNDAY 29 NOVEMBER (14-33)", NAVY, 1)
    yy = by + 20
    for i, (place, txt) in enumerate(BRIEFS):
        num = 14 + i
        draw_text(ax + 8, yy, "%d %s:" % (num, place), RED, 1)
        startx = ax + 8 + text_w("%d %s: " % (num, place), 1)
        lines = wrap(txt, 62 - (len(place) + 5))
        draw_text(startx, yy, lines[0], INK, 1)
        yy += 9
    cx = 728
    rect(cx, by, 284, 104, (238, 230, 205))
    frame(cx, by, 284, 104, NAVY, 1)
    draw_text(cx + 8, by + 6, "BY THE CLOCK (LOCAL)", NAVY, 1)
    hline(cx + 10, by + 20, 264, NAVY, 2)
    for i, (tm, lab) in enumerate(CLOCK):
        tx = cx + 12 + (i % 2) * 140
        ty = by + 28 + (i // 2) * 19
        circle(tx + 3, ty + 3, 3, RED)
        draw_text(tx + 10, ty, tm, RED, 1)
        for j, ln in enumerate(wrap(lab, 22)[:1]):
            draw_text(tx + 10, ty + 9, ln, INK, 1)
    dy = by + 110
    rect(cx, dy, 284, 108, (250, 238, 238))
    frame(cx, dy, 284, 108, RED, 2)
    draw_text(cx + 8, dy + 6, "DATE CHECK - NOT 29 NOV NEWS:", RED, 1)
    yy = dy + 20
    for ln in DATE_CHECK:
        draw_wrap(cx + 8, yy, "- " + ln, INK, 1, 44, 9, 2)
        yy += 18
    # region strip
    ry = 946
    rx = 12
    total_w = W - 24
    counts = [12, 6, 7, 2, 4, 1, 1]
    for (lab, col), cnt in zip(REGIONS, counts):
        seg = total_w * cnt // 33
        rect(rx, ry, seg - 3, 22, col)
        if cnt >= 2:
            draw_text(rx + 6, ry + 7, lab, WHITE, 1)
        rx += seg
    draw_text(12, 974, "REGIONS SUM: 12+6+7+2+4+1+1 = 33 STORIES", NAVY, 1)
    # footer
    rect(0, 990, W, 34, NAVY)
    draw_text(12, 996, "ONE DAY ONLY: EVENTS OF SUNDAY 29 NOVEMBER 2026, AS REPORTED THAT DAY.", WHITE, 1)
    draw_text(12, 1008, "CHIPS MARK REPORTED FACT VS CLAIM. FIGURES AS REPORTED BY THE SOURCES NAMED.", GOLD, 1)
    draw_text(830, 1002, "P.1 OF 1", WHITE, 1)


def main():
    build()
    out = "/output/entry.png"
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        out = os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png")
    folder = os.path.dirname(out)
    if folder:
        os.makedirs(folder, exist_ok=True)
    size = save_png(out)
    print("wrote %s %d bytes" % (out, size))


if __name__ == "__main__":
    main()
