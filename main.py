#!/usr/bin/env python3
"""News in one image: Friday 27 November 2026.

Draws a newspaper front page that sums up the day's world news and writes
it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the
grader). Standard library only, fully deterministic: the same bytes every
run, no network, no randomness, no timestamps.
"""

import os
import struct
import sys
import zlib
from binascii import crc32
from math import sqrt

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (247, 243, 232)
PANEL = (252, 250, 244)
INK = (20, 20, 20)
RED = (176, 30, 36)
BLUE = (29, 78, 137)
SKY = (210, 230, 240)
TINT = (238, 232, 216)
ORANGE = (232, 138, 37)
YELLOW = (245, 196, 66)
GREEN = (46, 125, 50)
GOLD = (201, 162, 39)
SAND = (222, 200, 150)
GREY = (120, 120, 118)
DARKGREY = (70, 70, 72)
WHITE = (255, 255, 255)

# --- 5x7 bitmap font (7 rows of 5 cells each) ------------------------------
FONT = {
    "A": (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "B": ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    "C": (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    "D": ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    "E": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    "F": ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    "G": (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    "H": ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    "J": ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    "K": ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    "L": ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    "M": ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    "N": ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    "O": (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "P": ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    "Q": (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    "R": ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    "S": (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    "T": ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    "U": ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    "V": ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    "W": ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    "X": ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    "Y": ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    "Z": ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    "0": (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    "1": ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    "2": (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    "3": ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    "4": ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    "5": ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    "6": (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    "7": ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    "8": (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    "9": (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    " ": ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    ".": ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ",": ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ":": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ";": ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "!": ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    "?": (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    "-": ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    "/": ("    #", "   # ", "   # ", "  #  ", "  #  ", " #   ", "#    "),
    "%": ("#   #", "#  # ", "   # ", "  #  ", " #   ", "#  ##", "#  ##"),
    "$": ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    "(": ("   ##", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   ##"),
    ")": ("##   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", "##   "),
    "&": (" ##  ", "#  # ", "#  # ", " #   ", "# # #", "#  # ", " ## #"),
    "+": ("     ", "  #  ", "  #  ", " ### ", "  #  ", "  #  ", "     "),
    "=": ("     ", "     ", " ### ", "     ", " ### ", "     ", "     "),
    "'": ("  #  ", "  #  ", "  #  ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", " # # ", "     ", "     ", "     ", "     "),
}


class Canvas:
    """An RGB pixel buffer with tiny vector drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        self.buf[0::3] = bytes([r]) * (w * h)
        self.buf[1::3] = bytes([g]) * (w * h)
        self.buf[2::3] = bytes([b]) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = c
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        if fill:
            for dy in range(-r, r + 1):
                dx = int(sqrt(r * r - dy * dy))
                self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)
        else:
            for a in range(360):
                import math
                x = cx + int(r * math.cos(math.radians(a)))
                y = cy + int(r * math.sin(math.radians(a)))
                self.set(x, y, c)

    def poly(self, pts, c):
        """Filled polygon via scanline fill (pts: list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, c)

    # --- text ---------------------------------------------------------------
    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "#":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += 6 * scale
        return cx - x - scale  # drawn width

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)


def png_bytes(cv):
    """Encode the canvas as a deterministic PNG (filter 0, fixed zlib)."""
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# --- icons -------------------------------------------------------------------

def icon_bag(cv, x, y, w, h):
    """Shopping bag with a price tag: Black Friday."""
    cv.poly([(x + 105, y + 34), (x + 195, y + 34), (x + 205, y + 92),
             (x + 95, y + 92)], RED)
    cv.line(x + 132, y + 36, x + 142, y + 12, INK, 3)
    cv.line(x + 142, y + 12, x + 168, y + 12, INK, 3)
    cv.line(x + 168, y + 12, x + 178, y + 36, INK, 3)
    cv.fill_rect(x + 178, y + 52, 44, 30, WHITE)
    cv.rect(x + 178, y + 52, 44, 30, INK, 2)
    # hand-drawn percent sign: two dots and a diagonal slash
    cv.fill_rect(x + 186, y + 58, 6, 6, RED)
    cv.fill_rect(x + 206, y + 70, 6, 6, RED)
    cv.line(x + 212, y + 58, x + 192, y + 76, RED, 3)


def icon_flags(cv, x, y, w, h):
    """Two flags on poles: diplomacy."""
    cv.line(x + 70, y + 12, x + 70, y + 96, INK, 3)
    cv.line(x + 230, y + 12, x + 230, y + 96, INK, 3)
    # US flag: stripes + canton
    fx, fy = x + 74, y + 14
    for i in range(7):
        cv.fill_rect(fx, fy + i * 6, 76, 6, RED if i % 2 == 0 else WHITE)
    cv.fill_rect(fx, fy, 32, 24, BLUE)
    for r in range(3):
        for c in range(4):
            cv.fill_rect(fx + 4 + c * 8, fy + 4 + r * 8, 2, 2, WHITE)
    # Russian flag: white / blue / red bands
    fx = x + 150
    cv.fill_rect(fx, fy, 76, 14, WHITE)
    cv.fill_rect(fx, fy + 14, 76, 14, BLUE)
    cv.fill_rect(fx, fy + 28, 76, 14, RED)
    cv.rect(x + 74, y + 14, 76, 42, INK, 1)
    cv.rect(x + 150, y + 14, 76, 42, INK, 1)
    cv.fill_rect(x + 20, y + 96, 260, 3, INK)


def icon_bank(cv, x, y, w, h):
    """Bank building with a coin: ECB."""
    cv.poly([(x + 110, y + 10), (x + 190, y + 10), (x + 150, y + 34)], INK)
    cv.fill_rect(x + 108, y + 36, 84, 5, INK)
    for cx in (x + 116, x + 143, x + 170):
        cv.fill_rect(cx, y + 44, 12, 40, INK)
    cv.fill_rect(x + 104, y + 86, 92, 5, INK)
    cv.fill_rect(x + 98, y + 93, 104, 4, INK)
    cv.circle(x + 248, y + 62, 26, GOLD)
    cv.circle(x + 248, y + 62, 26, INK, fill=False)
    cv.circle(x + 248, y + 62, 20, GOLD)
    cv.text(x + 243, y + 52, "E", 3, INK)


def icon_mine(cv, x, y, w, h):
    """Mountain, mine entrance, flood water."""
    cv.poly([(x + 60, y + 96), (x + 150, y + 8), (x + 240, y + 96)], (96, 84, 66))
    cv.poly([(x + 138, y + 20), (x + 150, y + 8), (x + 162, y + 20)], WHITE)
    cv.fill_rect(x + 132, y + 66, 36, 30, INK)
    cv.circle(x + 150, y + 66, 18, INK)
    cv.poly([(x + 20, y + 96), (x + 60, y + 84), (x + 100, y + 96),
             (x + 140, y + 84), (x + 180, y + 96), (x + 220, y + 84),
             (x + 260, y + 96), (x + 280, y + 96), (x + 280, y + 104),
             (x + 20, y + 104)], BLUE)


def icon_virus(cv, x, y, w, h):
    """Spiked virus: Ebola."""
    cx, cy = x + 150, y + 52
    for ang in range(0, 360, 30):
        import math
        dx = math.cos(math.radians(ang))
        dy = math.sin(math.radians(ang))
        cv.line(int(cx + dx * 24), int(cy + dy * 24),
                int(cx + dx * 40), int(cy + dy * 40), RED, 3)
        cv.circle(int(cx + dx * 43), int(cy + dy * 43), 4, RED)
    cv.circle(cx, cy, 26, RED)
    cv.circle(cx - 8, cy - 6, 5, (255, 120, 120))
    cv.circle(cx + 9, cy + 4, 4, (255, 120, 120))
    cv.circle(cx - 2, cy + 10, 3, (255, 120, 120))


def icon_tanker(cv, x, y, w, h):
    """Fuel tanker truck with flame."""
    # flame
    cv.poly([(x + 136, y + 4), (x + 142, y + 22), (x + 154, y + 8),
             (x + 158, y + 28), (x + 166, y + 20), (x + 162, y + 40),
             (x + 150, y + 46), (x + 136, y + 46), (x + 122, y + 40),
             (x + 118, y + 26), (x + 128, y + 18)], ORANGE)
    cv.poly([(x + 136, y + 24), (x + 142, y + 32), (x + 148, y + 24),
             (x + 150, y + 38), (x + 132, y + 38)], YELLOW)
    # tank
    cv.fill_rect(x + 96, y + 48, 118, 34, GREY)
    cv.rect(x + 96, y + 48, 118, 34, INK, 2)
    cv.fill_rect(x + 214, y + 56, 44, 26, BLUE)
    cv.rect(x + 214, y + 56, 44, 26, INK, 2)
    cv.fill_rect(x + 96, y + 82, 162, 6, INK)
    cv.circle(x + 122, y + 88, 10, INK)
    cv.circle(x + 122, y + 88, 4, GREY)
    cv.circle(x + 236, y + 88, 10, INK)
    cv.circle(x + 236, y + 88, 4, GREY)
    cv.line(x + 30, y + 98, x + 276, y + 98, INK, 2)


def draw_kuwait_scene(cv, x, y, w, h):
    """Lead art: drone and blast over a city skyline at dusk."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.circle(x + 52, y + 44, 22, YELLOW)
    cv.circle(x + 52, y + 44, 22, ORANGE, fill=False)
    # skyline
    cv.fill_rect(x, y + h - 30, w, 30, SAND)
    for bx, bw, bh in ((8, 46, 64), (62, 34, 96), (104, 52, 74),
                       (164, 40, 110), (212, 46, 82), (266, 36, 98),
                       (310, 44, 66), (362, 30, 88)):
        cv.fill_rect(x + bx, y + h - 30 - bh, bw, bh, DARKGREY)
        for wy in range(y + h - 30 - bh + 8, y + h - 34, 16):
            for wx in range(x + bx + 7, x + bx + bw - 5, 14):
                cv.fill_rect(wx, wy, 4, 5, YELLOW)
    # explosion starburst
    ex, ey = x + 300, y + 92
    cv.poly([(ex, ey - 46), (ex + 12, ey - 16), (ex + 44, ey - 22),
             (ex + 20, ey + 2), (ex + 40, ey + 26), (ex + 10, ey + 18),
             (ex + 2, ey + 46), (ex - 12, ey + 18), (ex - 42, ey + 26),
             (ex - 22, ey + 2), (ex - 44, ey - 20), (ex - 12, ey - 16)],
            ORANGE)
    cv.poly([(ex, ey - 26), (ex + 8, ey - 8), (ex + 26, ey - 12),
             (ex + 12, ey + 2), (ex + 22, ey + 16), (ex + 4, ey + 10),
             (ex, ey + 26), (ex - 6, ey + 10), (ex - 24, ey + 16),
             (ex - 12, ey + 2), (ex - 26, ey - 12), (ex - 8, ey - 8)],
            YELLOW)
    # smoke
    for sx, sy, sr in ((ex - 34, ey - 52, 12), (ex - 12, ey - 62, 15),
                       (ex + 14, ey - 54, 11)):
        cv.circle(sx, sy, sr, GREY)
    # drone
    dx, dy = x + 92, y + 56
    cv.fill_rect(dx - 18, dy - 5, 36, 10, INK)
    cv.fill_rect(dx - 34, dy - 8, 22, 3, INK)
    cv.fill_rect(dx + 12, dy - 8, 22, 3, INK)
    cv.fill_rect(dx - 34, dy + 5, 22, 3, INK)
    cv.fill_rect(dx + 12, dy + 5, 22, 3, INK)
    cv.line(dx - 12, dy + 5, dx - 8, dy + 16, INK, 2)
    cv.line(dx + 12, dy + 5, dx + 8, dy + 16, INK, 2)
    cv.circle(dx, dy, 3, RED)


# --- layout ------------------------------------------------------------------

def draw_masthead(cv):
    cv.fill_rect(24, 24, 976, 3, INK)
    cv.fill_rect(24, 31, 976, 1, INK)
    cv.text_center(512, 48, "THE WORLD IN ONE DAY", 6, INK)
    cv.text_center(512, 100, "FRIDAY 27 NOVEMBER 2026", 4, RED)
    cv.text_center(512, 132, "SEVEN STORIES THAT DEFINED THE DAY", 2, INK)
    cv.fill_rect(24, 156, 976, 3, INK)


def draw_lead(cv):
    x0, y0, w, h = 24, 168, 976, 284
    cv.rect(x0, y0, w, h, INK, 2)
    draw_kuwait_scene(cv, x0 + 12, y0 + 12, 400, 260)
    tx = x0 + 432
    cv.text(tx, y0 + 22, "MIDDLE EAST - CONFLICT", 2, RED)
    cv.text(tx, y0 + 48, "DRONE STRIKE IN", 4, INK)
    cv.text(tx, y0 + 80, "KUWAIT KILLS TWO", 4, INK)
    cv.text(tx, y0 + 112, "ITALIANS", 4, INK)
    body = ("IRANIAN DRONES KILL",
            "TWO ITALIANS IN KUWAIT.",
            "KUWAIT INTERCEPTS THE",
            "STRIKE; FLIGHTS REROUTED.")
    yy = y0 + 162
    for ln in body:
        cv.text(tx, yy, ln, 2, INK)
        yy += 18


def draw_panel(cv, x, y, kicker, head, body, icon):
    cv.fill_rect(x, y, 320, 256, PANEL)
    cv.rect(x, y, 320, 256, INK, 2)
    cv.fill_rect(x + 10, y + 10, 300, 104, SKY)
    cv.rect(x + 10, y + 10, 300, 104, INK, 1)
    icon(cv, x + 10, y + 10, 300, 104)
    cv.text(x + 12, y + 124, kicker, 2, RED)
    yy = y + 146
    for ln in head:
        cv.text(x + 12, yy, ln, 3, INK)
        yy += 24
    yy += 4
    for ln in body:
        cv.text(x + 12, yy, ln, 2, INK)
        yy += 17


PANELS = [
    # (kicker, headline lines, body lines, icon)
    ("BUSINESS",
     ("BLACK FRIDAY", "SHOPPERS RUSH"),
     ("US STORES PACKED AS", "SALES SEASON OPENS"),
     icon_bag),
    ("DIPLOMACY",
     ("TRUMP TO PUTIN:", "END THE WAR"),
     ("US PRESIDENT URGES", "MOSCOW TO PULL BACK", "ACROSS EUROPE"),
     icon_flags),
    ("EUROPE",
     ("EU PICKS DE COS", "AS ECB CHIEF"),
     ("SPAIN'S EX-CENTRAL", "BANK HEAD TAKES OVER"),
     icon_bank),
    ("ASIA",
     ("13 DEAD IN", "INDONESIA MINE"),
     ("GOLD MINE FLOODS;", "13 MORE ARE MISSING"),
     icon_mine),
    ("AFRICA",
     ("EBOLA IN CONGO", "PASSES 12,000"),
     ("CASES RISE AS FIGHTING", "DISRUPTS AID EFFORTS"),
     icon_virus),
    ("MIDDLE EAST",
     ("CAIRO TANKER", "FIRE KILLS 31"),
     ("FUEL TANKER OVERTURNS", "AND IGNITES IN GIZA"),
     icon_tanker),
]


def draw_page(cv):
    cv.rect(10, 10, 1004, 1004, INK, 3)
    draw_masthead(cv)
    draw_lead(cv)
    for i, (kicker, head, body, icon) in enumerate(PANELS):
        x = 24 + (i % 3) * 328
        y = 460 + (i // 3) * 264
        draw_panel(cv, x, y, kicker, head, body, icon)
    cv.fill_rect(24, 988, 976, 1, INK)
    cv.text_center(512, 994, "ALL STORIES FIRST REPORTED ON FRIDAY 27 NOVEMBER 2026",
                   2, INK)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    data = png_bytes(cv)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}", file=sys.stderr)


if __name__ == "__main__":
    main()
