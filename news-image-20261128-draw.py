#!/usr/bin/env python3
"""Draw entry.png for the make.fun bounty news-image-20261128.

A newspaper-style poster summing up Saturday 28 November 2026's world news:
six stories, each with a pictogram, a headline and a one-line detail.

Pure Python standard library only (no Pillow, no numpy): the poster is
rasterised into a bytearray with an embedded 5x7 bitmap font and the PNG
is encoded by hand with zlib. Output is deterministic: running this script
twice produces byte-identical entry.png.
"""

import hashlib
import struct
import zlib

W = H = 1024

# ---------------------------------------------------------------- palette
PAPER = (245, 239, 227)   # warm newsprint
INK = (26, 26, 26)
NAVY = (22, 35, 63)
GOLD = (201, 162, 39)
RED = (179, 38, 30)
WHITE = (255, 255, 255)
GREY = (90, 90, 90)
CARD = (255, 255, 255)
ICON_BG = (239, 233, 218)
SLATE = (91, 107, 127)
ORANGE = (224, 123, 57)
BLUE = (46, 94, 140)
TEAL = (14, 124, 123)
OLIVE = (107, 124, 46)
PURPLE = (106, 76, 147)
RUST = (180, 85, 45)
BROWN = (138, 125, 107)
YELLOW = (232, 184, 75)

# ---------------------------------------------------------------- canvas
buf = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        base = (yy * W + x) * 3
        for xx in range(w):
            i = base + xx * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def fill(c):
    for i in range(0, len(buf), 3):
        buf[i], buf[i + 1], buf[i + 2] = c


# ---------------------------------------------------------------- 5x7 font
FONT = {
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
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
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
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color):
    for ci, ch in enumerate(s):
        glyph = FONT.get(ch)
        if glyph is None:
            continue
        cx = x + ci * 6 * scale
        for r in range(7):
            row = glyph[r]
            for cc in range(5):
                if row[cc] == '1':
                    rect(cx + cc * scale, y + r * scale, scale, scale, color)


def wrap(text, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- pictograms
# Each icon draws inside an 84x84 box whose top-left corner is (bx, by).

def icon_blast(bx, by):
    # explosion starburst: red outer star, orange core, grey smoke puffs
    star = [(-30, 3), (-24, 6), (-18, 10), (-12, 8), (-6, 15),
            (0, 19), (6, 15), (12, 8), (18, 10), (24, 6), (30, 3)]
    cx, cy = bx + 42, by + 44
    for dy, hw in star:
        rect(cx - hw, cy + dy - 3, hw * 2, 6, RED)
    core = [(-18, 2), (-12, 5), (-6, 9), (0, 12), (6, 9), (12, 5), (18, 2)]
    for dy, hw in core:
        rect(cx - hw, cy + dy - 3, hw * 2, 6, ORANGE)
    rect(cx - 4, cy - 4, 8, 8, YELLOW)
    rect(bx + 8, by + 8, 10, 8, SLATE)
    rect(bx + 66, by + 12, 8, 8, SLATE)
    rect(bx + 62, by + 68, 10, 6, SLATE)


def icon_ballot(bx, by):
    # ballot paper with a check mark dropping into a ballot box
    rect(bx + 28, by + 4, 28, 26, WHITE)
    rect(bx + 28, by + 4, 28, 2, INK)
    rect(bx + 28, by + 28, 28, 2, INK)
    rect(bx + 28, by + 4, 2, 26, INK)
    rect(bx + 54, by + 4, 2, 26, INK)
    # check mark in red
    rect(bx + 33, by + 16, 5, 8, RED)
    rect(bx + 38, by + 20, 5, 8, RED)
    rect(bx + 43, by + 10, 5, 12, RED)
    # ballot box
    rect(bx + 12, by + 34, 60, 42, BLUE)
    rect(bx + 12, by + 34, 60, 4, NAVY)
    rect(bx + 22, by + 30, 40, 6, NAVY)
    rect(bx + 12, by + 76, 60, 4, NAVY)
    draw_text(bx + 26, by + 48, "VOTE", 2, WHITE)


def icon_cross(bx, by):
    # medical cross: red cross on a white disc, for the MSF clinic story
    for dy, hw in [(-30, 8), (-24, 14), (-18, 20), (-12, 25), (-6, 28),
                   (0, 30), (6, 28), (12, 25), (18, 20), (24, 14), (30, 8)]:
        rect(bx + 42 - hw, by + 42 + dy - 3, hw * 2, 6, WHITE)
    rect(bx + 36, by + 14, 12, 56, RED)
    rect(bx + 14, by + 36, 56, 12, RED)


def icon_dome(bx, by):
    # parliament building: domed roof, columns and steps
    rect(bx + 38, by + 4, 8, 8, GOLD)
    rect(bx + 30, by + 12, 24, 6, GOLD)
    rect(bx + 22, by + 18, 40, 6, GOLD)
    rect(bx + 14, by + 24, 56, 6, NAVY)
    for cx0 in (16, 30, 44, 58):
        rect(bx + cx0, by + 32, 8, 30, NAVY)
    rect(bx + 10, by + 62, 64, 5, NAVY)
    rect(bx + 6, by + 68, 72, 5, GOLD)
    rect(bx + 2, by + 74, 80, 4, NAVY)


def icon_scales(bx, by):
    # scales of justice in gold on navy
    rect(bx + 40, by + 10, 4, 58, GOLD)
    rect(bx + 14, by + 14, 56, 4, GOLD)
    rect(bx + 38, by + 6, 8, 5, GOLD)
    for px0 in (12, 56):
        rect(bx + px0 + 2, by + 18, 2, 26, GOLD)
        rect(bx + px0 + 16, by + 18, 2, 26, GOLD)
        rect(bx + px0, by + 44, 20, 4, GOLD)
    rect(bx + 28, by + 68, 28, 6, GOLD)


def icon_rugby(bx, by):
    # rugby ball: brown oval with white stripes, on green ground
    rect(bx + 6, by + 66, 72, 6, OLIVE)
    for dy, hw in [(-24, 6), (-18, 16), (-12, 24), (-6, 29),
                   (0, 31), (6, 29), (12, 24), (18, 16), (24, 6)]:
        rect(bx + 42 - hw, by + 38 + dy - 3, hw * 2, 6, BROWN)
    # white end stripes
    for dy, hw in [(-22, 8), (-18, 13), (-14, 16)]:
        rect(bx + 42 - hw, by + 38 + dy - 3, hw * 2, 6, WHITE)
    for dy, hw in [(14, 16), (18, 13), (22, 8)]:
        rect(bx + 42 - hw, by + 38 + dy - 3, hw * 2, 6, WHITE)
    # laces
    rect(bx + 38, by + 32, 8, 4, WHITE)
    rect(bx + 38, by + 40, 8, 4, WHITE)


# ---------------------------------------------------------------- stories
# (tag, accent, icon fn, headline, detail, source line)
STORIES = [
    ("01 AFGHANISTAN", RUST, icon_blast,
     "SCHOOL BLAST KILLS 7 IN KUNAR",
     "MINING EXPLOSIVES DEPOT BESIDE SCHOOL BLOWS UP; 99 HURT",
     "SOURCE: REUTERS - 28 NOV"),
    ("02 TAIWAN", BLUE, icon_ballot,
     "TAIWAN VOTES AS CHINA SENDS JETS",
     "LOCAL POLLS AND NUCLEAR VOTE; 33 WARPLANES, 8 SHIPS NEAR ISLAND",
     "SOURCE: REUTERS - 28 NOV"),
    ("03 GAZA", TEAL, icon_cross,
     "ISRAELI STRIKE KILLS TWO MSF STAFF",
     "TWO AID WORKERS KILLED OUTSIDE GAZA CITY CLINIC",
     "SOURCE: GUARDIAN, MSF - 28 NOV"),
    ("04 AUSTRALIA", PURPLE, icon_dome,
     "VICTORIA ENDS 12 YEARS OF LABOR RULE",
     "LIBERALS WIN LANDSLIDE; JESS WILSON TO BE PREMIER",
     "SOURCE: AP - 28 NOV"),
    ("05 KENYA", OLIVE, icon_scales,
     "CULT LEADER GUILTY OF 123 DEATHS",
     "MACKENZIE TOLD FOLLOWERS TO FAST TO DEATH IN SHAKAHOLA",
     "SOURCE: AP - 28 NOV"),
    ("06 SPORT", NAVY, icon_rugby,
     "ALL BLACKS BEAT ENGLAND 26-8",
     "NEW ZEALAND TAKE THIRD PLACE AT TWICKENHAM",
     "SOURCE: REUTERS - 28 NOV"),
]


def draw_card(x0, y0, w, h, story):
    tag, accent, icon, headline, detail, source = story
    rect(x0, y0, w, h, CARD)
    # border
    rect(x0, y0, w, 3, NAVY)
    rect(x0, y0 + h - 3, w, 3, NAVY)
    rect(x0, y0, 3, h, NAVY)
    rect(x0 + w - 3, y0, 3, h, NAVY)
    # tag band
    rect(x0 + 3, y0 + 3, w - 6, 30, accent)
    draw_text(x0 + 14, y0 + 11, tag, 2, WHITE)
    # pictogram
    rect(x0 + 14, y0 + 44, 84, 84, ICON_BG)
    rect(x0 + 14, y0 + 44, 84, 2, INK)
    rect(x0 + 14, y0 + 126, 84, 2, INK)
    rect(x0 + 14, y0 + 44, 2, 84, INK)
    rect(x0 + 96, y0 + 44, 2, 84, INK)
    icon(x0 + 14, y0 + 44)
    # headline, wrapped, scale 3
    lines = wrap(headline, 3, w - 126)
    for i, line in enumerate(lines):
        draw_text(x0 + 112, y0 + 48 + i * 22, line, 3, INK)
    # detail, wrapped, scale 2
    dlines = wrap(detail, 2, w - 28)
    for i, line in enumerate(dlines):
        draw_text(x0 + 14, y0 + 142 + i * 15, line, 2, INK)
    # source line
    draw_text(x0 + 14, y0 + 204, source, 2, GREY)


def build():
    fill(PAPER)
    # masthead
    rect(28, 28, 968, 140, NAVY)
    title = "THE WORLD IN ONE DAY"
    draw_text((W - text_width(title, 5)) // 2, 48, title, 5, WHITE)
    date = "SATURDAY, 28 NOVEMBER 2026"
    draw_text((W - text_width(date, 4)) // 2, 106, date, 4, GOLD)
    rect(28, 168, 968, 4, GOLD)
    # kicker
    kicker = "SIX STORIES FROM AROUND THE WORLD"
    draw_text((W - text_width(kicker, 2)) // 2, 192, kicker, 2, RED)
    # story grid: 2 columns x 3 rows
    cell_w, cell_h = 476, 232
    for i, story in enumerate(STORIES):
        col, row = i % 2, i // 2
        x0 = 28 + col * (cell_w + 16)
        y0 = 222 + row * (cell_h + 14)
        draw_card(x0, y0, cell_w, cell_h, story)
    # footer
    foot1 = "SOURCES: REUTERS - AP - GUARDIAN - MSF - SKY SPORTS"
    draw_text((W - text_width(foot1, 2)) // 2, 958, foot1, 2, GREY)
    foot2 = "ALL EVENTS FROM SATURDAY 28 NOVEMBER 2026"
    draw_text((W - text_width(foot2, 2)) // 2, 980, foot2, 2, GREY)


# ---------------------------------------------------------------- PNG encode
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return png


if __name__ == "__main__":
    build()
    data = write_png("entry.png")
    print("entry.png: %d bytes" % len(data))
    print("sha256: %s" % hashlib.sha256(data).hexdigest())
