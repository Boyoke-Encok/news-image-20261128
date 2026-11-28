#!/usr/bin/env python3
"""Draw the 28 November 2026 world-news poster (1024x1024 PNG).

Pure Python standard library only: no Pillow, no numpy, no network.
The poster is a newspaper front page: a navy masthead with the date,
then six story cards in a 2x3 grid, each with its own pictogram,
headline, short body and source line. Run it twice and the output
bytes are identical.

Usage:
    python3 news-image-20261128-draw.py [output-path]
"""

import hashlib
import struct
import sys
import zlib

# ---------------------------------------------------------------- canvas

WIDTH = 1024
HEIGHT = 1024

CREAM = (250, 244, 230)
PAPER = (253, 251, 246)
INK = (24, 28, 40)
NAVY = (18, 32, 62)
GOLD = (214, 164, 32)
RED = (178, 44, 36)
MUTED = (84, 88, 102)


class Sheet:
    """A plain RGB pixel buffer with rectangle and text helpers."""

    def __init__(self, width, height, base):
        self.width = width
        self.height = height
        self.pixels = bytearray(bytes(base) * (width * height))

    def dot(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            at = (y * self.width + x) * 3
            self.pixels[at:at + 3] = bytes(colour)

    def block(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            at = (yy * self.width + x0) * 3
            self.pixels[at:at + len(row)] = row

    def frame(self, x, y, w, h, colour, thick=2):
        self.block(x, y, w, thick, colour)
        self.block(x, y + h - thick, w, thick, colour)
        self.block(x, y, thick, h, colour)
        self.block(x + w - thick, y, thick, h, colour)

    def disc(self, cx, cy, rx, ry, colour):
        for yy in range(cy - ry, cy + ry + 1):
            dy = (yy - cy) / ry
            span = int(rx * (1.0 - dy * dy) ** 0.5)
            self.block(cx - span, yy, span * 2 + 1, 1, colour)

    def triangle(self, apex_x, apex_y, half_base, height, colour):
        for step in range(height):
            half = int(half_base * step / max(1, height - 1))
            self.block(apex_x - half, apex_y + step, half * 2 + 1, 1, colour)


# ------------------------------------------------------------- bitmap font

# Every glyph is 7 rows of 5 cells, '#' inked. A small hand-drawn
# 5x7 face: capitals, digits and the punctuation the poster needs.
GLYPHS = {
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "],
    "G": [" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "],
    "H": ["#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "I": [" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "J": ["  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "],
    "K": ["#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"],
    "L": ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "],
    "Q": [" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "],
    "W": ["#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"],
    "X": ["#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"],
    "Y": ["#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "],
    "Z": ["#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"],
    "0": [" ### ", "#  ##", "# # #", "##  #", "#   #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "2": [" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"],
    "3": ["#### ", "    #", "    #", " ### ", "    #", "    #", "#### "],
    "4": ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "],
    "5": ["#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "],
    "6": [" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "],
    "7": ["#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "],
    "8": [" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "],
    "9": [" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "],
    " ": ["     ", "     ", "     ", "     ", "     ", "     ", "     "],
    ".": ["     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "],
    ",": ["     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "],
    "-": ["     ", "     ", "     ", " ### ", "     ", "     ", "     "],
    ":": ["     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "],
    ";": ["     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "],
    "'": ["  #  ", "  #  ", "  #  ", "     ", "     ", "     ", "     "],
    "/": ["    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "],
    "(": ["   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "],
    ")": [" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "],
    "&": [" ##  ", "#  # ", "# #  ", " #   ", "# # #", "#  # ", " ## #"],
    "%": ["##  #", "## # ", "   # ", "  #  ", " #   ", "# ###", "#  ##"],
    "+": ["     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "],
    "!": ["  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "],
    "?": [" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "],
}

CELL_W = 5
CELL_H = 7


def measure(text, scale):
    """Pixel width of text at the given scale, one cell gap per glyph."""
    return len(text) * (CELL_W + 1) * scale - scale


def put_text(sheet, x, y, text, scale, colour):
    """Draw text left-aligned at (x, y); returns the x just past it."""
    cursor = x
    for ch in text:
        rows = GLYPHS.get(ch)
        if rows is None:
            cursor += (CELL_W + 1) * scale
            continue
        for ry, row in enumerate(rows):
            for rx, cell in enumerate(row):
                if cell == "#":
                    sheet.block(cursor + rx * scale, y + ry * scale,
                                scale, scale, colour)
        cursor += (CELL_W + 1) * scale
    return cursor


def centred(sheet, cx, y, text, scale, colour):
    put_text(sheet, cx - measure(text, scale) // 2, y, text, scale, colour)


def wrap_lines(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    lines = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if measure(trial, scale) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


# --------------------------------------------------------------- pictograms

def pic_blast(sheet, x, y, size):
    """Explosion burst: layered diamonds in hot colours on dark slate."""
    cx, cy = x + size // 2, y + size // 2
    sheet.block(x, y, size, size, (38, 44, 58))
    for half, colour in ((40, (196, 52, 28)), (30, (232, 122, 24)),
                         (20, (244, 196, 48)), (10, (250, 240, 180))):
        for step in range(-half, half + 1):
            wide = half - abs(step)
            sheet.block(cx - wide, cy + step, wide * 2 + 1, 1, colour)
            sheet.block(cx + step, cy - wide, 1, wide * 2 + 1, colour)
    sheet.disc(cx, cy, 5, 5, (250, 240, 180))


def pic_ballot(sheet, x, y, size):
    """Ballot box with a checked slip above it."""
    sheet.block(x, y, size, size, (222, 232, 240))
    sheet.block(x + 22, y + 14, 52, 34, (252, 252, 250))
    sheet.frame(x + 22, y + 14, 52, 34, INK, 2)
    # red tick on the slip, drawn as a diagonal check mark
    for step in range(3):
        sheet.block(x + 30 + step * 4, y + 30 + step * 4, 4, 4, RED)
    for step in range(5):
        sheet.block(x + 42 + step * 4, y + 38 - step * 4, 4, 4, RED)
    sheet.block(x + 18, y + 56, 60, 30, (44, 84, 128))
    sheet.frame(x + 18, y + 56, 60, 30, INK, 2)
    sheet.block(x + 36, y + 52, 24, 5, INK)
    put_text(sheet, x + 28, y + 66, "VOTE", 2, (252, 252, 250))


def pic_cross(sheet, x, y, size):
    """Red cross on a pale field, the aid-workers' emblem."""
    sheet.block(x, y, size, size, (240, 236, 224))
    cx, cy = x + size // 2, y + size // 2
    sheet.block(cx - 12, cy - 34, 24, 68, RED)
    sheet.block(cx - 34, cy - 12, 68, 24, RED)


def pic_parliament(sheet, x, y, size):
    """A columned parliament house under a triangular roof."""
    sheet.block(x, y, size, size, (226, 228, 238))
    cx = x + size // 2
    sheet.triangle(cx, y + 12, 34, 18, GOLD)
    sheet.block(x + 16, y + 32, 64, 4, INK)
    for i in range(4):
        px = x + 20 + i * 16
        sheet.block(px, y + 38, 8, 40, INK)
    sheet.block(x + 14, y + 80, 68, 5, INK)


def pic_scales(sheet, x, y, size):
    """Scales of justice: post, beam, two hanging pans, base."""
    sheet.block(x, y, size, size, (238, 234, 214))
    cx, cy = x + size // 2, y + size // 2
    sheet.block(cx - 2, y + 16, 4, 58, (150, 118, 32))
    sheet.block(cx - 30, y + 18, 60, 4, (150, 118, 32))
    sheet.disc(cx, y + 18, 5, 5, (150, 118, 32))
    for sign in (-1, 1):
        px = cx + sign * 28
        sheet.block(px, y + 22, 2, 20, (150, 118, 32))
        sheet.triangle(px + 1, y + 42, 14, 12, (196, 158, 48))
    sheet.block(cx - 16, y + 74, 32, 5, (150, 118, 32))


def pic_rugby(sheet, x, y, size):
    """A rugby ball with a white band and laces, on grass green."""
    sheet.block(x, y, size, size, (214, 228, 196))
    cx, cy = x + size // 2, y + size // 2
    sheet.disc(cx, cy, 36, 22, (122, 84, 52))
    sheet.block(cx - 36, cy - 5, 72, 10, (248, 248, 244))
    sheet.block(cx - 2, cy - 12, 4, 24, (60, 40, 28))
    for off in (-8, -4, 0, 4, 8):
        sheet.block(cx - 8 + off, cy - 2, 16, 2, (60, 40, 28))
    sheet.block(x + 10, y + size - 12, size - 20, 4, (96, 140, 72))


# ------------------------------------------------------------------ stories

STORIES = [
    {
        "num": "01", "place": "AFGHANISTAN", "band": (176, 72, 32),
        "pic": pic_blast,
        "head": "SCHOOL BLAST KILLS 7 IN KUNAR",
        "body": "MINING-EXPLOSIVES DEPOT BESIDE A SCHOOL IN ASADABAD BLOWS UP; 99 HURT",
        "src": "SOURCE: REUTERS - 28 NOV",
    },
    {
        "num": "02", "place": "TAIWAN", "band": (52, 96, 140),
        "pic": pic_ballot,
        "head": "TAIWAN VOTES AS CHINA SENDS JETS",
        "body": "LOCAL POLLS AND NUCLEAR VOTE; 33 WARPLANES, 8 SHIPS NEAR ISLAND",
        "src": "SOURCE: REUTERS - 28 NOV",
    },
    {
        "num": "03", "place": "GAZA", "band": (0, 128, 128),
        "pic": pic_cross,
        "head": "ISRAELI STRIKE KILLS TWO MSF STAFF",
        "body": "TWO AID WORKERS KILLED OUTSIDE A GAZA CITY CLINIC",
        "src": "SOURCE: GUARDIAN, MSF - 28 NOV",
    },
    {
        "num": "04", "place": "AUSTRALIA", "band": (110, 80, 160),
        "pic": pic_parliament,
        "head": "VICTORIA ENDS 12 YEARS OF LABOR RULE",
        "body": "LIBERALS WIN LANDSLIDE; JESS WILSON TO BE PREMIER",
        "src": "SOURCE: AP - 28 NOV",
    },
    {
        "num": "05", "place": "KENYA", "band": (120, 120, 40),
        "pic": pic_scales,
        "head": "CULT LEADER GUILTY OF 123 DEATHS",
        "body": "PAUL MACKENZIE; SHAKAHOLA FAST-TO-DEATH CULT",
        "src": "SOURCE: AP - 28 NOV",
    },
    {
        "num": "06", "place": "SPORT", "band": (30, 45, 80),
        "pic": pic_rugby,
        "head": "ALL BLACKS BEAT ENGLAND 26-8",
        "body": "NEW ZEALAND TAKE THIRD PLACE AT TWICKENHAM",
        "src": "SOURCE: REUTERS - 28 NOV",
    },
]


def draw_card(sheet, story, x, y, w, h):
    sheet.block(x, y, w, h, PAPER)
    sheet.frame(x, y, w, h, NAVY, 3)
    # header band: number + place
    sheet.block(x + 3, y + 3, w - 6, 34, story["band"])
    put_text(sheet, x + 14, y + 11, story["num"] + "  " + story["place"],
             2, (255, 255, 255))
    # pictogram on the left, headline beside it
    pic_x, pic_y = x + 14, y + 50
    sheet.frame(pic_x, pic_y, 96, 96, NAVY, 2)
    story["pic"](sheet, pic_x + 2, pic_y + 2, 92)
    head_lines = wrap_lines(story["head"], w - 138, 3)
    hy = pic_y + 4
    for line in head_lines:
        put_text(sheet, pic_x + 110, hy, line, 3, INK)
        hy += 26
    # body text under the pictogram row
    by = y + 158
    for line in wrap_lines(story["body"], w - 28, 2):
        put_text(sheet, x + 14, by, line, 2, INK)
        by += 18
    # source line pinned near the card's foot
    put_text(sheet, x + 14, y + h - 24, story["src"], 2, MUTED)


def build_poster():
    sheet = Sheet(WIDTH, HEIGHT, CREAM)
    # masthead
    sheet.block(28, 28, WIDTH - 56, 142, NAVY)
    centred(sheet, WIDTH // 2, 48, "THE WORLD IN ONE DAY", 6, (255, 255, 255))
    centred(sheet, WIDTH // 2, 108, "SATURDAY, 28 NOVEMBER 2026", 4, GOLD)
    sheet.block(28, 174, WIDTH - 56, 4, GOLD)
    # strapline
    centred(sheet, WIDTH // 2, 196, "SIX STORIES FROM AROUND THE WORLD",
            2, RED)
    # story grid: two columns, three rows
    card_w = (WIDTH - 56 - 16) // 2
    card_h = 232
    for i, story in enumerate(STORIES):
        col = i % 2
        row = i // 2
        x = 28 + col * (card_w + 16)
        y = 224 + row * (card_h + 14)
        draw_card(sheet, story, x, y, card_w, card_h)
    # footer
    centred(sheet, WIDTH // 2, 962,
            "SOURCES: REUTERS - AP - GUARDIAN - MSF", 2, MUTED)
    centred(sheet, WIDTH // 2, 984,
            "ALL EVENTS FROM SATURDAY 28 NOVEMBER 2026", 2, MUTED)
    return sheet


# --------------------------------------------------------------------- PNG

def chunk(kind, payload):
    out = struct.pack(">I", len(payload)) + kind + payload
    out += struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    return out


def encode_png(sheet):
    raw = bytearray()
    for yy in range(sheet.height):
        raw.append(0)  # filter: none
        start = yy * sheet.width * 3
        raw += sheet.pixels[start:start + sheet.width * 3]
    ihdr = struct.pack(">IIBBBBB", sheet.width, sheet.height,
                       8, 2, 0, 0, 0)  # 8-bit, truecolour
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += chunk(b"IEND", b"")
    return data


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    png = encode_png(build_poster())
    with open(target, "wb") as fh:
        fh.write(png)
    digest = hashlib.sha256(png).hexdigest()
    print(f"wrote {target}: {WIDTH}x{HEIGHT}, {len(png)} bytes, "
          f"sha256 {digest}")


if __name__ == "__main__":
    main()
