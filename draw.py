#!/usr/bin/env python3
"""Draw the news-image-20261128 entry: a newspaper front page summing up
Saturday 28 November 2026. Pure Python standard library, fully deterministic:
no clock, no randomness, no network, no external files. Writes entry.png."""

import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 242, 230)
INK = (25, 25, 25)
RED = (168, 31, 38)
BLUE = (29, 78, 137)
ORANGE = (214, 106, 0)
GREEN = (44, 122, 63)
GREY = (110, 105, 95)
LIGHT = (255, 255, 255)

# ---------------------------------------------------------------- canvas ----

buf = bytearray(PAPER[0] for _ in range(W * H * 3))
for _i in range(W * H):
    buf[_i * 3 + 1] = PAPER[1]
    buf[_i * 3 + 2] = PAPER[2]


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            px(xx, yy, c)


def hline(x0, x1, y, c, t=1):
    for yy in range(y, y + t):
        for xx in range(x0, x1 + 1):
            px(xx, yy, c)


def vline(x, y0, y1, c, t=1):
    for xx in range(x, x + t):
        for yy in range(y0, y1 + 1):
            px(xx, yy, c)


def line(x0, y0, x1, y1, c, t=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        for a in range(t):
            for b in range(t):
                px(x + a, y + b, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def circle(cx, cy, r, c, fill=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
            if fill:
                if d <= r * r:
                    px(xx, yy, c)
            else:
                if r * r - 2 * r <= d <= r * r:
                    px(xx, yy, c)


def ring(cx, cy, r, c, t=3):
    for k in range(t):
        circle(cx, cy, r - k, c, fill=False)


def triangle(x0, y0, x1, y1, x2, y2, c):
    ymin = min(y0, y1, y2)
    ymax = max(y0, y1, y2)
    for yy in range(ymin, ymax + 1):
        xs = []
        for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2), (x2, y2, x0, y0)):
            if ay == by:
                continue
            if (yy - ay) * (yy - by) <= 0 and ay != by:
                t = (yy - ay) / (by - ay)
                xs.append(ax + t * (bx - ax))
        if len(xs) >= 2:
            for xx in range(int(min(xs)), int(max(xs)) + 1):
                px(xx, yy, c)


# ------------------------------------------------------------- bitmap font --

# Each glyph: 7 rows of 5 cells, '#' = ink. Hand-drawn for this entry.
FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    '0': (" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ',': ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    '.': ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    '-': ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    ':': ("     ", " ##  ", "     ", " ##  ", "     ", " ##  ", "     "),
    "'": ("  #  ", "  #  ", "     ", "     ", "     ", "     ", "     "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '#':
                    rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale


def draw_centered(y, s, scale, c, x0=0, x1=W):
    draw_text(x0 + (x1 - x0 - text_w(s, scale)) // 2, y, s, scale, c)


# --------------------------------------------------------------- pictograms --

def burst(cx, cy, r, c1, c2):
    """Spiky explosion star."""
    import math
    pts = []
    for k in range(24):
        ang = k * math.pi / 12
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + int(rr * math.cos(ang)), cy + int(rr * math.sin(ang))))
    for k in range(24):
        triangle(cx, cy, pts[k][0], pts[k][1], pts[(k + 1) % 24][0], pts[(k + 1) % 24][1], c1)
    circle(cx, cy, int(r * 0.45), c2)


def school(cx, cy, s, c):
    """Small schoolhouse: walls, roof, door, windows, flag."""
    w = 110 * s // 2
    h = 64 * s // 2
    rect(cx - w // 2, cy - h // 2, w, h, c)
    triangle(cx - w // 2 - 8, cy - h // 2, cx + w // 2 + 8, cy - h // 2,
             cx, cy - h // 2 - 30, RED)
    rect(cx - 10, cy + h // 2 - 26, 20, 26, PAPER)
    rect(cx - 10, cy + h // 2 - 26, 20, 26, INK)  # door frame redrawn below
    rect(cx - 8, cy + h // 2 - 24, 16, 24, (60, 60, 60))
    for wx in (-34, 22):
        rect(cx + wx, cy - 14, 18, 16, PAPER)
        vline(cx + wx + 9, cy - 14, cy + 2, INK)
        hline(cx + wx, cx + wx + 17, cy - 6, INK)
    vline(cx, cy - h // 2 - 58, cy - h // 2 - 30, INK, 3)
    triangle(cx + 3, cy - h // 2 - 58, cx + 3, cy - h // 2 - 44, cx + 22, cy - h // 2 - 51, RED)


def drone(cx, cy, s):
    """Quadcopter drone with four rotors."""
    body = 34 * s // 2
    rect(cx - body // 2, cy - 10, body, 20, INK)
    circle(cx, cy, 5, RED)
    for dx, dy in ((-46, -26), (46, -26), (-46, 26), (46, 26)):
        line(cx, cy, cx + dx, cy + dy, INK, 4)
        ring(cx + dx, cy + dy, 16, INK, 3)
        hline(cx + dx - 22, cx + dx + 22, cy + dy, INK, 3)
    for dx in (-70, 70):
        for dy in (-40, 40):
            circle(cx + dx, cy + dy, 2, GREY)


def jet(cx, cy, s, c):
    """Simple jet silhouette, side view, flying right."""
    rect(cx - 70, cy - 6, 118, 12, c)
    triangle(cx + 48, cy - 6, cx + 48, cy + 6, cx + 78, cy, c)
    triangle(cx - 8, cy + 6, cx + 30, cy + 6, cx + 2, cy + 40, c)
    triangle(cx - 70, cy - 6, cx - 50, cy - 6, cx - 70, cy - 34, c)
    triangle(cx + 20, cy - 6, cx + 38, cy - 6, cx + 30, cy - 16, c)


def ballot_box(cx, cy, s, c):
    """Ballot box with a paper slip going in."""
    w = 90 * s // 2
    h = 64 * s // 2
    rect(cx - w // 2, cy - h // 2 + 14, w, h, c)
    hline(cx - w // 2, cx + w // 2 - 1, cy - h // 2 + 14, INK, 4)
    # Paper slip sliding into the slot, overlapping the box top.
    rect(cx - 14, cy - h // 2 - 14, 28, 34, PAPER)
    rect(cx - 14, cy - h // 2 - 14, 28, 34, INK)
    rect(cx - 11, cy - h // 2 - 11, 22, 28, PAPER)
    line(cx - 6, cy - h // 2, cx + 6, cy - h // 2, INK, 2)
    line(cx - 6, cy - h // 2 + 7, cx + 6, cy - h // 2 + 7, INK, 2)


def big_check(cx, cy, r):
    ring(cx, cy, r, GREEN, 6)
    line(cx - r // 2, cy, cx - r // 8, cy + r // 2, GREEN, 10)
    line(cx - r // 8, cy + r // 2, cx + r // 2, cy - r // 2, GREEN, 10)


# ------------------------------------------------------------------ layout --

# Outer double border
rect(8, 8, W - 16, H - 16, INK)
rect(11, 11, W - 22, H - 22, PAPER)
rect(14, 14, W - 28, H - 28, INK)
rect(17, 17, W - 34, H - 34, PAPER)

# Masthead
circle(120, 62, 30, BLUE)
for k in range(-2, 3):
    line(120 - 30, 62 + k * 12, 120 + 30, 62 + k * 12, PAPER, 2)
for k in range(-1, 2):
    line(120 + k * 16, 32, 120 + k * 16, 92, PAPER, 2)
circle(904, 62, 30, RED)
for k in range(-2, 3):
    line(904 - 30, 62 + k * 12, 904 + 30, 62 + k * 12, PAPER, 2)
draw_centered(30, "THE WORLD IN ONE DAY", 6, INK)
hline(24, 999, 100, INK, 3)

# Date band
rect(24, 108, 976, 44, RED)
draw_centered(118, "SATURDAY 28 NOVEMBER 2026", 4, LIGHT)


def panel(x, y, w, h, tag, head1, head2, sub1, sub2, pic):
    rect(x, y, w, h, INK)
    rect(x + 2, y + 2, w - 4, h - 4, PAPER)
    draw_text(x + 20, y + 18, tag, 2, RED)
    hline(x + 20, x + w - 20, y + 40, INK, 2)
    draw_text(x + 20, y + 56, head1, 4, INK)
    draw_text(x + 20, y + 94, head2, 4, INK)
    draw_text(x + 20, y + 142, sub1, 2, INK)
    draw_text(x + 20, y + 164, sub2, 2, INK)
    hline(x + 20, x + w - 20, y + 192, GREY, 1)
    pic(x + w // 2, y + 286)


def pic_school(cx, cy):
    school(cx - 90, cy + 6, 2, INK)
    burst(cx + 105, cy - 10, 62, ORANGE, RED)
    draw_centered(cy + 66, "KUNAR - AFGHANISTAN", 2, GREY, cx - 220, cx + 220)


def pic_drone(cx, cy):
    for ddx, ddy in ((-150, -52), (150, -58), (170, 30)):
        circle(cx + ddx, cy + ddy, 12, (220, 220, 210))
    drone(cx, cy - 6, 2)
    for k in range(5):
        px(cx - 190 + k * 8, cy + 52 + (k % 2) * 4, GREY)
    draw_centered(cy + 66, "MOSCOW - KYIV - BLACK SEA", 2, GREY, cx - 220, cx + 220)


def pic_taiwan(cx, cy):
    jet(cx + 40, cy - 56, 1, BLUE)
    ballot_box(cx - 40, cy + 14, 2, INK)
    draw_centered(cy + 66, "TAIPEI - TAIWAN STRAIT", 2, GREY, cx - 220, cx + 220)


def pic_victoria(cx, cy):
    big_check(cx - 60, cy - 6, 52)
    ballot_box(cx + 95, cy + 16, 2, INK)
    draw_centered(cy + 66, "MELBOURNE - VICTORIA", 2, GREY, cx - 220, cx + 220)


panel(24, 164, 476, 380, "AFGHANISTAN",
      "SCHOOL BLAST", "KILLS 7",
      "EXPLOSIVES DEPOT BLOWS UP IN KUNAR", "NEARLY 100 HURT", pic_school)
panel(524, 164, 476, 380, "UKRAINE WAR",
      "RECORD DRONE", "NIGHT",
      "MOSCOW SAYS 1246 DRONES DOWNED", "KYIV OFFERS SEA TRUCE", pic_drone)
panel(24, 560, 476, 380, "TAIWAN",
      "TAIWAN VOTES", "AS JETS FLY",
      "LOCAL POLLS AND NUCLEAR VOTE AS", "33 WARPLANES CIRCLE THE ISLAND", pic_taiwan)
panel(524, 560, 476, 380, "AUSTRALIA",
      "VICTORIA", "CHANGES HANDS",
      "LIBERALS WIN LANDSLIDE AFTER", "12 YEARS - WILSON TO LEAD", pic_victoria)

# Bottom ticker
hline(24, 999, 952, INK, 3)
draw_centered(964, "ALSO TODAY - GERMANY PASSES RECORD 556 BN EURO BUDGET", 2, INK)
draw_centered(986, "KENYA CULT LEADER GUILTY OF 123 DEATHS - UGANDA MRNA EBOLA TRIAL", 2, INK)

# -------------------------------------------------------------------- png ----

def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


raw = bytearray()
for yy in range(H):
    raw.append(0)
    raw.extend(buf[yy * W * 3:(yy + 1) * W * 3])

png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")

with open("entry.png", "wb") as f:
    f.write(png)
print("wrote entry.png", len(png), "bytes")
