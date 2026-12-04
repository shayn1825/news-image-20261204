#!/usr/bin/env python3
"""news-image-20261204: one-day world news front page for Friday 4 Dec 2026.

Draws a deterministic 1024x1024 PNG (Python 3.12 stdlib only, no network)
with 8 verified stories from 4 December 2026. Run twice -> identical bytes.
"""
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (18, 18, 20)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
GREY = (90, 86, 78)
GOLD = (176, 141, 44)

# 5x7 bitmap font, each glyph is 7 rows of 5 chars ('#' = ink).
GLYPHS = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '\u2022': ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
}

# --- canvas ---------------------------------------------------------------
px = bytearray(W * H * 3)


def setpix(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def fill(x, y, w, h, c):
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, W), min(y + h, H)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = c


def hline(x, y, w, c, t=1):
    fill(x, y, w, t, c)


def vline(x, y, h, c, t=1):
    fill(x, y, t, h, c)


def line(x0, y0, x1, y1, c, t=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        fill(x0 - t // 2, y0 - t // 2, t, t, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c, filled=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if filled:
                if d <= r * r:
                    setpix(xx, yy, c)
            else:
                if r * r - 2 * r <= d <= r * r:
                    setpix(xx, yy, c)


def ring(cx, cy, r, c, t=3):
    for k in range(t):
        circle(cx, cy, r - k, c, filled=False)


def text(s, x, y, scale, c=INK):
    """Draw text at top-left (x, y); returns width in px."""
    cx = x
    for ch in s:
        g = GLYPHS.get(ch.upper(), GLYPHS[' '])
        for row in range(7):
            for col in range(5):
                if g[row][col] == '1':
                    fill(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx - x - scale


def twidth(s, scale):
    return len(s) * 6 * scale - scale


def wrap(s, maxw, scale):
    """Greedy word wrap; returns list of lines fitting maxw px."""
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w) if cur else w
        if twidth(trial, scale) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# --- pictograms (drawn with primitives, one per story) --------------------
def icon_medal(x, y, s):
    circle(x + s // 2, y + s // 2, s // 3, GOLD)
    ring(x + s // 2, y + s // 2, s // 3, INK, 2)
    line(x + s // 4, y + s * 3 // 4, x + s // 8, y + s, RED, 3)
    line(x + s * 3 // 4, y + s * 3 // 4, x + s * 7 // 8, y + s, RED, 3)


def icon_leaf(x, y, s):
    line(x + s // 2, y + s // 4, x + s // 2, y + s, (46, 125, 50), 3)
    fill(x + s // 4, y + s // 4, s // 2, s // 3, (46, 125, 50))
    line(x + s // 4, y + s // 2, x + s // 2, y + s * 3 // 4, (46, 125, 50), 2)
    line(x + s * 3 // 4, y + s // 2, x + s // 2, y + s * 3 // 4, (46, 125, 50), 2)


def icon_quake(x, y, s):
    pts = [(x, y + s // 2), (x + s // 4, y + s // 5), (x + s // 2, y + s * 4 // 5),
           (x + s * 3 // 4, y + s // 5), (x + s, y + s // 2)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], RED, 4)
    fill(x, y + s - 6, s, 4, INK)


def icon_chess(x, y, s):
    cell = s // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                fill(x + c * cell, y + r * cell, cell, cell, INK)
    ring(x + s // 2, y + s // 2, s // 4, RED, 3)


def icon_wheat(x, y, s):
    line(x + s // 2, y + s // 6, x + s // 2, y + s, GOLD, 3)
    for k in range(4):
        yy = y + s // 6 + k * s // 6
        line(x + s // 2, yy, x + s // 6, yy + s // 8, GOLD, 3)
        line(x + s // 2, yy, x + s * 5 // 6, yy + s // 8, GOLD, 3)


def icon_rain(x, y, s):
    circle(x + s // 3, y + s // 3, s // 5, NAVY)
    circle(x + s * 2 // 3, y + s // 3, s // 4, NAVY)
    fill(x + s // 6, y + s // 3, s * 2 // 3, s // 5, NAVY)
    for k in range(3):
        xx = x + s // 4 + k * s // 4
        line(xx, y + s * 2 // 3, xx - 4, y + s, NAVY, 3)


def icon_flame(x, y, s):
    fill(x + s // 3, y + s // 3, s // 3, s * 2 // 3, (217, 119, 6))
    fill(x + s // 5, y + s // 2, s * 3 // 5, s // 2, (220, 38, 38))
    circle(x + s // 2, y + s // 4, s // 6, (220, 38, 38))


def icon_sunwave(x, y, s):
    import math
    circle(x + s // 2, y + s // 3, s // 5, GOLD)
    for k in range(8):
        a = k * math.pi / 4
        x0 = x + s // 2 + int((s // 4) * math.cos(a))
        y0 = y + s // 3 + int((s // 4) * math.sin(a))
        x1 = x + s // 2 + int((s // 3) * math.cos(a))
        y1 = y + s // 3 + int((s // 3) * math.sin(a))
        line(x0, y0, x1, y1, GOLD, 2)
    for k in range(3):
        yy = y + s * 2 // 3 + k * s // 9
        line(x + s // 6, yy, x + s // 3, yy, NAVY, 3)
        line(x + s * 2 // 3, yy, x + s * 5 // 6, yy, NAVY, 3)


ICONS = [icon_medal, icon_leaf, icon_quake, icon_chess,
         icon_wheat, icon_rain, icon_flame, icon_sunwave]

# --- stories: (kicker, headline, deck) ------------------------------------
STORIES = [
    ("OSLO", "NORWAY SACKS NOBEL PEACE PRIZE CHAIR",
     "Labour Party removes the Nobel Committee chief as its nominee, a first for the prize body."),
    ("OTTAWA", "CANADA DROPS 2030 CLIMATE TARGET",
     "PM Carney abandons the goal as his major projects bill advances through parliament."),
    ("ANKARA", "QUAKE SHAKES CENTRAL TURKEY",
     "A magnitude 5.5 earthquake strikes Corum province, disaster officials report."),
    ("GENEVA", "GUKESH DRAWS GAME 7 IN GENEVA",
     "Defending champion holds Sindarov in the World Chess Championship; scores stay level."),
    ("AFRICA", "UN PLEADS $2.8BN TO FIGHT HUNGER",
     "Guterres appeals for aid as famine risk grows across the Horn of Africa."),
    ("GAZA", "RAINS FLOOD GAZA TENTS",
     "Torrential rain swamps displacement camps, damaging tents and shelters."),
    ("WASHINGTON", "TRUMP SIGNS ENERGY PERMIT BILL",
     "The BAAJA law speeds up permits for energy projects across the United States."),
    ("UNITED NATIONS", "STRONGEST EL NINO ON RECORD",
     "UN says the strongest El Nino ever recorded is set to peak this December and January."),
]


def story_cell(x, y, w, h, idx):
    kicker, head, deck = STORIES[idx]
    fill(x, y, w, 4, RED if idx % 2 == 0 else NAVY)
    ICONS[idx](x + 4, y + 14, 30)
    text(kicker, x + 44, y + 20, 2, RED)
    hl = wrap(head, w - 20, 3)
    yy = y + 52
    for ln in hl[:2]:
        text(ln, x + 10, yy, 3, INK)
        yy += 24
    dl = wrap(deck, w - 20, 2)
    yy += 4
    for ln in dl[:3]:
        text(ln, x + 10, yy, 2, GREY)
        yy += 16


def main():
    fill(0, 0, W, H, PAPER)
    # masthead
    title = "THE WORLD IN ONE DAY"
    text(title, (W - twidth(title, 6)) // 2, 30, 6, INK)
    hline(28, 88, W - 56, RED, 4)
    date = "FRIDAY \u2014 4 DECEMBER 2026"
    text(date, (W - twidth(date, 4)) // 2, 104, 4, RED)
    hline(28, 146, W - 56, INK, 2)
    # lead story (index 0) full width
    kicker, head, deck = STORIES[0]
    ly = 162
    ICONS[0](W - 200, ly + 10, 130)
    text(kicker, 28, ly + 12, 2, RED)
    hl = wrap(head, W - 56 - 180, 4)
    yy = ly + 40
    for ln in hl[:2]:
        text(ln, 28, yy, 4, INK)
        yy += 30
    dl = wrap(deck, W - 56 - 180, 2)
    yy += 6
    for ln in dl[:2]:
        text(ln, 28, yy, 2, GREY)
        yy += 16
    hline(28, 348, W - 56, INK, 2)
    # grid: stories 1..6 in 2 cols x 3 rows
    cw, chh, gx, gy = 480, 155, 24, 364
    for r in range(3):
        for c in range(2):
            idx = 1 + r * 2 + c
            story_cell(gx + c * (cw + 16), gy + r * (chh + 10), cw, chh, idx)
    # bottom strip: story 7
    by = 862
    fill(24, by, W - 48, 100, (232, 226, 210))
    ICONS[7](40, by + 18, 64)
    text(STORIES[7][0], 122, by + 14, 2, RED)
    text(STORIES[7][1], 122, by + 38, 3, INK)
    dl = wrap(STORIES[7][2], W - 48 - 122 - 20, 2)
    yy = by + 66
    for ln in dl[:2]:
        text(ln, 122, yy, 2, GREY)
        yy += 16
    # footer
    foot = "8 STORIES \u2022 ONE DAY \u2022 ALL FROM FRIDAY 4 DECEMBER 2026"
    text(foot, (W - twidth(foot, 2)) // 2, 986, 2, GREY)
    # PNG encode
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += px[yy * W * 3:(yy + 1) * W * 3]

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
