#!/usr/bin/env python3
"""News in one image v2: Friday 27 November 2026.

Draws a newspaper front page that sums up the day's world news and writes
it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the
grader). Standard library only, fully deterministic: the same bytes every
run, no network, no randomness, no timestamps.

Version 2 vs version 1 ("The World in One Day", judge 96.69%, rank 2049):
- 13 stories instead of 7, across World / Europe / Business / Asia /
  Africa / Middle East / UK / Trade / Weather / Sport.
- A drawn data visual inside the lead: "LIVES LOST TODAY" bar chart.
- A bigger, richer lead illustration (dusk sky bands, minaret and dome,
  two drones, lit skyline).
- Tighter hierarchy: stronger masthead, section kickers, a briefs strip.
- Same 1024x1024, same deterministic PNG encoder, same output contract.
"""

import math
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
LAVENDER = (216, 178, 205)
PEACH = (245, 183, 140)
GOLDLIGHT = (250, 214, 130)
TEAL = (36, 110, 110)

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
    "V": ("#   #", "#   #", "#   #", "#   #", " # # ", "  #  ", "  #  "),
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

# --- compact icons (drawn inside a 304x56 box at (x, y)) -------------------

def icon_olive(cv, x, y):
    """Olive branch: Gaza / ceasefire talks."""
    cv.line(x + 88, y + 50, x + 214, y + 8, GREEN, 3)
    for lx, ly in ((110, 42), (140, 32), (170, 22), (196, 14)):
        cv.poly([(x + lx - 16, y + ly + 5), (x + lx, y + ly - 10),
                 (x + lx + 16, y + ly + 5), (x + lx, y + ly + 10)], GREEN)
    cv.circle(x + 128, y + 40, 6, INK)
    cv.circle(x + 158, y + 30, 6, INK)
    cv.circle(x + 186, y + 20, 6, INK)


def icon_missile(cv, x, y):
    """Missile with flame: North Korea aid halt."""
    cv.fill_rect(x + 142, y + 12, 16, 26, GREY)
    cv.rect(x + 142, y + 12, 16, 26, INK, 2)
    cv.poly([(x + 142, y + 12), (x + 158, y + 12), (x + 150, y + 2)], RED)
    cv.poly([(x + 142, y + 38), (x + 132, y + 46), (x + 142, y + 46)], INK)
    cv.poly([(x + 158, y + 38), (x + 168, y + 46), (x + 158, y + 46)], INK)
    cv.poly([(x + 146, y + 46), (x + 150, y + 56), (x + 154, y + 46)],
            ORANGE)
    cv.line(x + 96, y + 20, x + 122, y + 20, GREY, 2)
    cv.line(x + 178, y + 30, x + 204, y + 30, GREY, 2)
    cv.circle(x + 150, y + 24, 3, RED)


def icon_bank(cv, x, y):
    """Bank building with a coin: ECB chief."""
    cv.poly([(x + 110, y + 2), (x + 190, y + 2), (x + 150, y + 18)], INK)
    cv.fill_rect(x + 108, y + 18, 84, 4, INK)
    for cx in (x + 116, x + 143, x + 170):
        cv.fill_rect(cx, y + 22, 10, 22, INK)
    cv.fill_rect(x + 104, y + 44, 92, 4, INK)
    cv.fill_rect(x + 98, y + 50, 104, 4, INK)
    cv.circle(x + 248, y + 28, 15, GOLD)
    cv.circle(x + 248, y + 28, 15, INK, fill=False)
    cv.text(x + 243, y + 21, "E", 2, INK)


def icon_coins(cv, x, y):
    """Stack of coins: EU budget talks."""
    for cx, cy in ((130, 44), (156, 44), (182, 44), (143, 26), (169, 26),
                   (156, 8)):
        cv.circle(x + cx, y + cy, 11, GOLD)
        cv.circle(x + cx, y + cy, 11, INK, fill=False)
    cv.text(x + 151, y + 37, "$", 2, INK)


def icon_bag(cv, x, y):
    """Shopping bag with a price tag: Black Friday."""
    cv.poly([(x + 120, y + 14), (x + 180, y + 14), (x + 186, y + 50),
             (x + 114, y + 50)], RED)
    cv.line(x + 134, y + 16, x + 142, y + 4, INK, 3)
    cv.line(x + 142, y + 4, x + 158, y + 4, INK, 3)
    cv.line(x + 158, y + 4, x + 166, y + 16, INK, 3)
    cv.fill_rect(x + 176, y + 22, 34, 20, WHITE)
    cv.rect(x + 176, y + 22, 34, 20, INK, 2)
    cv.fill_rect(x + 182, y + 26, 5, 5, RED)
    cv.fill_rect(x + 198, y + 33, 5, 5, RED)
    cv.line(x + 204, y + 26, x + 188, y + 38, RED, 2)


def icon_mine(cv, x, y):
    """Mountain, mine entrance, flood water."""
    cv.poly([(x + 90, y + 52), (x + 150, y + 4), (x + 210, y + 52)],
            (96, 84, 66))
    cv.poly([(x + 140, y + 14), (x + 150, y + 4), (x + 160, y + 14)],
            WHITE)
    cv.fill_rect(x + 138, y + 34, 24, 18, INK)
    cv.circle(x + 150, y + 34, 12, INK)
    cv.poly([(x + 96, y + 52), (x + 120, y + 46), (x + 144, y + 52),
             (x + 168, y + 46), (x + 192, y + 52), (x + 204, y + 52),
             (x + 204, y + 56), (x + 96, y + 56)], BLUE)


def icon_virus(cv, x, y):
    """Spiked virus: Ebola."""
    cx, cy = x + 150, y + 28
    for ang in range(0, 360, 30):
        dx = math.cos(math.radians(ang))
        dy = math.sin(math.radians(ang))
        cv.line(int(cx + dx * 13), int(cy + dy * 13),
                int(cx + dx * 21), int(cy + dy * 21), RED, 2)
        cv.circle(int(cx + dx * 23), int(cy + dy * 23), 3, RED)
    cv.circle(cx, cy, 14, RED)
    cv.circle(cx - 5, cy - 3, 3, (255, 120, 120))
    cv.circle(cx + 5, cy + 3, 2, (255, 120, 120))


def icon_tanker(cv, x, y):
    """Fuel tanker truck with flame."""
    cv.poly([(x + 140, y + 2), (x + 144, y + 12), (x + 150, y + 6),
             (x + 152, y + 16), (x + 146, y + 20), (x + 138, y + 16)],
            ORANGE)
    cv.fill_rect(x + 104, y + 22, 92, 18, GREY)
    cv.rect(x + 104, y + 22, 92, 18, INK, 2)
    cv.fill_rect(x + 196, y + 26, 26, 14, BLUE)
    cv.rect(x + 196, y + 26, 26, 14, INK, 2)
    cv.fill_rect(x + 100, y + 40, 126, 4, INK)
    cv.circle(x + 122, y + 44, 6, INK)
    cv.circle(x + 122, y + 44, 2, GREY)
    cv.circle(x + 210, y + 44, 6, INK)
    cv.circle(x + 210, y + 44, 2, GREY)


def icon_helmet(cv, x, y):
    """Military helmet: UK reservists."""
    cv.poly([(x + 128, y + 42), (x + 132, y + 22), (x + 150, y + 10),
             (x + 168, y + 22), (x + 172, y + 42)], GREEN)
    cv.fill_rect(x + 120, y + 42, 60, 5, DARKGREY)
    cv.rect(x + 120, y + 42, 60, 5, INK, 1)
    cv.line(x + 132, y + 47, x + 142, y + 54, INK, 2)
    cv.line(x + 168, y + 47, x + 158, y + 54, INK, 2)
    cv.fill_rect(x + 146, y + 20, 8, 8, GOLD)


# --- lead illustration -----------------------------------------------------

def draw_lead_scene(cv, x, y, w, h):
    """Kuwait at dusk: banded sky, sun, skyline with minaret and dome,
    explosion, smoke, two drones."""
    cv.fill_rect(x, y, w, h // 3, LAVENDER)
    cv.fill_rect(x, y + h // 3, w, h // 3, PEACH)
    cv.fill_rect(x, y + 2 * h // 3, w, h - 2 * h // 3, GOLDLIGHT)
    cv.circle(x + 56, y + h - 58, 20, YELLOW)
    cv.circle(x + 56, y + h - 58, 20, ORANGE, fill=False)
    # ground
    base = y + h - 22
    cv.fill_rect(x, base, w, 22, SAND)
    # skyline (heights from base)
    for bx, bw, bh in ((6, 40, 52), (52, 30, 78), (88, 44, 60),
                       (140, 34, 88), (180, 40, 66), (228, 30, 80),
                       (264, 40, 56), (400, 36, 70)):
        cv.fill_rect(x + bx, base - bh, bw, bh, DARKGREY)
        for wy in range(base - bh + 8, base - 4, 14):
            for wx in range(x + bx + 6, x + bx + bw - 4, 12):
                cv.fill_rect(wx, wy, 3, 4, YELLOW)
    # minaret + dome
    cv.fill_rect(x + 316, base - 96, 10, 96, DARKGREY)
    cv.poly([(x + 314, base - 96), (x + 328, base - 96), (x + 321, base - 112)],
            DARKGREY)
    cv.circle(x + 356, base, 24, DARKGREY)
    cv.fill_rect(x + 332, base, 48, 22, SAND)
    cv.fill_rect(x + 354, base - 28, 4, 6, GOLD)
    # explosion starburst
    ex, ey = x + 300, y + 74
    cv.poly([(ex, ey - 34), (ex + 9, ey - 12), (ex + 32, ey - 16),
             (ex + 15, ey + 2), (ex + 29, ey + 19), (ex + 7, ey + 13),
             (ex + 2, ey + 34), (ex - 9, ey + 13), (ex - 31, ey + 19),
             (ex - 16, ey + 2), (ex - 32, ey - 15), (ex - 9, ey - 12)],
            ORANGE)
    cv.poly([(ex, ey - 19), (ex + 6, ey - 6), (ex + 19, ey - 9),
             (ex + 9, ey + 1), (ex + 16, ey + 12), (ex + 3, ey + 7),
             (ex, ey + 19), (ex - 4, ey + 7), (ex - 18, ey + 12),
             (ex - 9, ey + 1), (ex - 19, ey - 9), (ex - 6, ey - 6)],
            YELLOW)
    for sx, sy, sr in ((ex - 26, ey - 38, 9), (ex - 8, ey - 46, 11),
                       (ex + 12, ey - 40, 8)):
        cv.circle(sx, sy, sr, GREY)
    # two drones
    for dx, dy in ((x + 84, y + 44), (x + 150, y + 30)):
        cv.fill_rect(dx - 13, dy - 4, 26, 8, INK)
        cv.fill_rect(dx - 25, dy - 6, 16, 2, INK)
        cv.fill_rect(dx + 9, dy - 6, 16, 2, INK)
        cv.fill_rect(dx - 25, dy + 4, 16, 2, INK)
        cv.fill_rect(dx + 9, dy + 4, 16, 2, INK)
        cv.circle(dx, dy, 2, RED)
    # birds
    for bx, by in ((x + 210, y + 26), (x + 232, y + 18)):
        cv.line(bx - 6, by, bx, by - 4, INK, 2)
        cv.line(bx, by - 4, bx + 6, by, INK, 2)


def draw_bars(cv, x, y, rows, max_w):
    """Horizontal bar chart. rows: [(label, value, colour)]."""
    top = max(v for _, v, _ in rows)
    for i, (label, value, col) in enumerate(rows):
        ry = y + i * 11
        cv.text(x, ry, label, 1, INK)
        bw = max(2, int(value * max_w / top))
        cv.fill_rect(x + 58, ry, bw, 8, col)
        cv.text(x + 58 + bw + 4, ry, str(value), 1, INK)

# --- layout ------------------------------------------------------------------

def draw_masthead(cv):
    cv.fill_rect(24, 24, 976, 3, INK)
    cv.fill_rect(24, 31, 976, 1, INK)
    cv.text_center(512, 48, "THE WORLD IN ONE DAY", 6, INK)
    cv.text_center(512, 100, "FRIDAY 27 NOVEMBER 2026", 4, RED)
    cv.text_center(512, 132, "THIRTEEN STORIES THAT DEFINED THE DAY", 2, INK)
    cv.fill_rect(24, 156, 976, 3, INK)


def draw_lead(cv):
    x0, y0, w, h = 24, 168, 976, 240
    cv.rect(x0, y0, w, h, INK, 2)
    draw_lead_scene(cv, x0 + 12, y0 + 12, 452, 216)
    tx = x0 + 480
    cv.text(tx, y0 + 12, "MIDDLE EAST - CONFLICT", 2, RED)
    cv.text(tx, y0 + 34, "DRONE STRIKE IN", 4, INK)
    cv.text(tx, y0 + 64, "KUWAIT KILLS TWO", 4, INK)
    cv.text(tx, y0 + 94, "ITALIANS", 4, INK)
    cv.text(tx, y0 + 132, "IRANIAN DRONES HIT A VITAL SITE;", 2, INK)
    cv.text(tx, y0 + 149, "KUWAIT INTERCEPTS; FLIGHTS REROUTED.", 2, INK)
    cv.text(tx, y0 + 176, "LIVES LOST TODAY", 2, RED)
    draw_bars(cv, tx, y0 + 194, [
        ("KUWAIT", 2, RED),
        ("GAZA", 10, INK),
        ("INDONESIA", 13, INK),
        ("CAIRO", 31, RED),
    ], 290)


def draw_panel(cv, x, y, kicker, head, body, icon):
    cv.fill_rect(x, y, 320, 170, PANEL)
    cv.rect(x, y, 320, 170, INK, 2)
    cv.fill_rect(x + 8, y + 8, 304, 56, SKY)
    cv.rect(x + 8, y + 8, 304, 56, INK, 1)
    icon(cv, x + 8, y + 8)
    cv.text(x + 12, y + 70, kicker, 2, RED)
    yy = y + 90
    for ln in head:
        cv.text(x + 12, yy, ln, 2, INK)
        yy += 17
    yy = y + 128
    for ln in body:
        cv.text(x + 12, yy, ln, 2, INK)
        yy += 17


PANELS = [
    # (kicker, headline lines, body lines, icon)
    ("WORLD",
     ("HAMAS WEIGHS REPLY AS", "ISRAELI STRIKES KILL 10"),
     ("GAZA STRIKES ESCALATE;", "CEASEFIRE TALKS STALL"),
     icon_olive),
    ("CONFLICT",
     ("N. KOREA HALTS ARMS", "AID TO RUSSIA"),
     ("KYIV INTEL: PYONGYANG", "SUSPENDS MILITARY AID"),
     icon_missile),
    ("EUROPE",
     ("EU PICKS DE COS", "AS ECB CHIEF"),
     ("SPAIN'S EX-CENTRAL", "BANK HEAD TAKES OVER"),
     icon_bank),
    ("EUROPE",
     ("EU BUDGET TALKS", "STALL ON UKRAINE AID"),
     ("MERZ SEEKS LONG-TERM", "KYIV FUNDING; US TAX ROW"),
     icon_coins),
    ("BUSINESS",
     ("BLACK FRIDAY", "SHOPPERS RUSH"),
     ("AIRPODS PRO 3 $149;", "TCL 65-IN TV $230"),
     icon_bag),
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
    ("UK",
     ("UK CALLS 100,000", "RESERVISTS TO READY"),
     ("VETERANS CONTACTED AS", "RUSSIA THREAT GROWS"),
     icon_helmet),
]

BRIEFS = [
    ("TRADE: ", "US PARTNERS REJECT NEW TARIFF CASE AS 'UNFAIR'"),
    ("WEATHER: ", "THANKSGIVING STORM HITS US EAST COAST; POWER OUT, FLIGHTS DELAYED"),
    ("SPORT: ", "MOROCCO, SENEGAL REACH U-17 WORLD CUP KNOCKOUTS"),
]


def draw_page(cv):
    cv.rect(10, 10, 1004, 1004, INK, 3)
    draw_masthead(cv)
    draw_lead(cv)
    for i, (kicker, head, body, icon) in enumerate(PANELS):
        x = 24 + (i % 3) * 328
        y = 416 + (i // 3) * 178
        draw_panel(cv, x, y, kicker, head, body, icon)
    yy = 950
    for label, text in BRIEFS:
        w = cv.text(24, yy, label, 2, RED)
        cv.text(24 + w + 12, yy, text, 2, INK)
        yy += 16
    cv.fill_rect(24, 1002, 976, 1, INK)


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
