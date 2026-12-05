"""THE WORLD - Sunday 6 December 2026, one newspaper front page as a PNG.

Pure Python standard library. Draws a 1024x1024 front page with a 5x7
bitmap font and a hand-rolled PNG encoder, then writes /output/entry.png.
All news is baked into this file: the program runs with no network.

Stories (all verified against live reporting before the build):
  LEAD   Israel: Eisenkot's mandate to form a government expires
         Sunday 6 December 2026 (The Guardian, The Media Line).
  WALL ST Nasdaq / NYSE Arca open 23-hour trading at 9pm ET on
         Sunday 6 December 2026 (Nasdaq, Reuters).
  GAMBIA Gambians voted Saturday; marble-ballot results are due
         Sunday night (Reuters, AP).
  CRYPTO Bitcoin near $44,322 early Sunday, after Friday's slide
         below $50,000 (CoinGecko, 6 December 2026).
  Earlier this week (clearly labelled background, each with its
  own date): Buffett dies 1 Dec; F-16 down 4 Dec; China tunnel
  fire kills 26 on 5 Dec.
"""

import os
import struct
import zlib
from pathlib import Path

W = 1024
H = 1024

PAPER = (250, 246, 236)
INK = (24, 24, 24)
RED = (176, 30, 30)
BLUE = (70, 90, 110)
OCHRE = (198, 158, 58)
SKY = (214, 228, 238)
PALE = (232, 228, 220)
GREEN = (46, 110, 62)

# 5x7 bitmap font: each glyph is 7 rows, each row a 5-bit value (bit 4 = left).
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x10, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    "g": (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x1E, 0x10, 0x10),
    "q": (0x00, 0x00, 0x0D, 0x13, 0x0F, 0x01, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    "·": (0x00, 0x00, 0x00, 0x0C, 0x0C, 0x00, 0x00),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d2 <= r * r:
                        self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c, filled=True):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                v = ((xx - cx) ** 2) / (rx * rx) + ((yy - cy) ** 2) / (ry * ry)
                if filled:
                    if v <= 1.0:
                        self.set(xx, yy, c)
                else:
                    if 0.85 <= v <= 1.0:
                        self.set(xx, yy, c)

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def draw_char(self, x, y, ch, scale, c):
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT["?"]
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    self.fill(x + col * scale, y + row * scale, scale, scale, c)

    def draw_text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            self.draw_char(cx, y, ch, scale, c)
            cx += 6 * scale
        return cx

    def draw_text_center(self, x, y, w, s, scale, c):
        tw = self.text_width(s, scale)
        self.draw_text(x + max(0, (w - tw) // 2), y, s, scale, c)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines."""
        lines = []
        for para in s.split("\n"):
            words = para.split(" ")
            cur = ""
            for word in words:
                trial = word if not cur else cur + " " + word
                if self.text_width(trial, scale) <= max_w or not cur:
                    cur = trial
                else:
                    lines.append(cur)
                    cur = word
            if cur:
                lines.append(cur)
        return lines

    def draw_para(self, x, y, s, scale, c, max_w, leading=None):
        if leading is None:
            leading = 7 * scale + 4
        for line in self.wrap(s, scale, max_w):
            self.draw_text(x, y, line, scale, c)
            y += leading
        return y


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", comp)
        + chunk(b"IEND", b"")
    )


# ---------------------------------------------------------------- scenes

def draw_parliament(cv, x, y, w, h):
    """Knesset-style columned building with a clock above it."""
    cv.fill(x, y, w, h, SKY)
    cx = x + w // 2
    # clock
    cv.circle(cx, y + 34, 26, PAPER)
    cv.circle(cx, y + 34, 26, INK, filled=False)
    cv.circle(cx, y + 34, 3, RED)
    cv.line(cx, y + 34, cx, y + 34 - 16, INK)
    cv.line(cx, y + 34, cx + 12, y + 34 + 4, INK)
    cv.draw_text_center(x, y + 66, w, "6 DEC", 2, RED)
    # pediment
    base_y = y + h - 18
    cv.line(x + 18, base_y - 52, cx, base_y - 84, INK)
    cv.line(cx, base_y - 84, x + w - 18, base_y - 52, INK)
    cv.fill(x + 18, base_y - 52, w - 36, 6, INK)
    # columns
    for i in range(5):
        col_x = x + 30 + i * ((w - 60 - 14) // 4)
        cv.fill(col_x, base_y - 46, 14, 46, INK)
    cv.fill(x + 14, base_y, w - 28, 8, INK)
    # flag
    cv.vline(x + w - 30, y + 8, 44, INK, 2)
    cv.fill(x + w - 30, y + 8, 22, 12, RED)


def draw_candles(cv, x, y, w, h):
    """Rising candlestick chart for the overnight-trading story."""
    cv.fill(x, y, w, h, PALE)
    cv.fill(x, y + h - 22, w, 2, INK)
    cv.fill(x, y, 2, h - 22, INK)
    vals = [14, 20, 17, 26, 23, 32, 28, 34]
    n = len(vals)
    step = w // n
    bw = step // 2
    for i, v in enumerate(vals):
        cx = x + i * step + step // 2
        top = y + h - 22 - v
        bot = y + h - 22 - max(6, v - 12)
        col = GREEN if i % 2 == 0 else RED
        cv.vline(cx, top - 6, (bot - top) + 12, INK, 1)
        cv.fill(cx - bw // 2, top, bw, bot - top, col)
    cv.draw_text(x + 6, y + 4, "9PM ET", 2, RED)


def draw_drum(cv, x, y, w, h):
    """A ballot drum with a marble dropping in (Gambia votes by marble)."""
    cv.fill(x, y, w, h, SKY)
    cx = x + w // 2
    # falling marble + motion lines
    cv.circle(cx, y + 12, 8, RED)
    cv.vline(cx - 16, y + 4, 10, INK, 1)
    cv.vline(cx + 16, y + 6, 10, INK, 1)
    # drum body
    top = y + 30
    cv.ellipse(cx, top, 74, 10, BLUE)
    cv.ellipse(cx, top, 74, 10, INK, filled=False)
    cv.fill(cx - 74, top, 148, h - 38, BLUE)
    cv.fill(cx - 74, top, 10, h - 38, RED)
    cv.fill(cx - 10, top, 10, h - 38, OCHRE)
    cv.fill(cx + 54, top, 10, h - 38, GREEN)
    cv.ellipse(cx, y + h - 8, 74, 10, INK)
    # marbles waiting
    for i, col in enumerate((RED, OCHRE, GREEN)):
        cv.circle(x + 26 + i * 22, y + h - 22, 8, col)


def draw_coin(cv, x, y, w, h):
    """A gold coin with a B, beside a price line that dips then steadies."""
    cx = x + 40
    cy = y + 38
    cv.circle(cx, cy, 30, OCHRE)
    cv.circle(cx, cy, 30, INK, filled=False)
    cv.circle(cx, cy, 24, OCHRE)
    cv.draw_text(cx - 15, cy - 21, "B", 6, INK)
    # price line: dip then flat, to the right of the coin
    pts = [(x + 88, y + h - 22), (x + 112, y + h - 36), (x + 136, y + h - 16),
           (x + 160, y + h - 30), (x + 184, y + h - 26), (x + w - 8, y + h - 26)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], RED)
        cv.line(a[0], a[1] + 1, b[0], b[1] + 1, RED)


# ---------------------------------------------------------------- page

def build_page():
    cv = Canvas(W, H, PAPER)
    # outer border
    cv.fill(14, 14, W - 28, 3, INK)
    cv.fill(14, H - 13, W - 28, 3, INK)
    cv.fill(14, 14, 3, H - 24, INK)
    cv.fill(W - 17, 14, 3, H - 24, INK)

    # masthead
    cv.draw_text_center(30, 34, W - 60, "THE WORLD", 9, INK)
    cv.draw_text(30, 118, "SUNDAY, 6 DECEMBER 2026", 2, INK)
    cv.draw_text(W - 30 - cv.text_width("ONE PAGE - WORLD NEWS", 2), 118,
                 "ONE PAGE - WORLD NEWS", 2, INK)
    cv.hline(30, 142, W - 60, INK, 3)
    cv.hline(30, 148, W - 60, INK, 1)

    # ---- LEAD: Eisenkot deadline
    cv.draw_text(30, 166, "ISRAEL - DEADLINE DAY", 2, RED)
    y = 188
    for line in cv.wrap("EISENKOT'S LAST DAY TO BUILD A GOVERNMENT", 4, W - 60):
        cv.draw_text(30, y, line, 4, INK)
        y += 34
    body = ("Gadi Eisenkot's mandate to form Israel's next government "
            "expires today, with his change bloc holding 48 of the 120 "
            "Knesset seats - 13 short of a majority. He can ask "
            "President Isaac Herzog for a 14-day extension, to 20 "
            "December, or the task may pass to another lawmaker.")
    cv.draw_para(30, 272, body, 2, INK, 590)
    draw_parliament(cv, 640, 268, 354, 172)
    cv.draw_text(30, 470, "Sources: The Guardian - The Media Line", 2, INK)
    cv.draw_text(W - 30 - cv.text_width("6 December 2026", 2), 470,
                 "6 December 2026", 2, INK)
    cv.hline(30, 500, W - 60, INK, 2)

    # ---- middle row: Nasdaq | Gambia
    # Nasdaq
    cv.draw_text(30, 518, "MARKETS - WALL STREET", 2, RED)
    y = 540
    for line in cv.wrap("WALL STREET GOES 23/5 TONIGHT", 3, 467):
        cv.draw_text(30, y, line, 3, INK)
        y += 27
    cv.draw_para(30, 600, "Nasdaq and NYSE Arca open overnight trading at "
                 "9pm ET tonight - 23 hours a day, five days a week.",
                 2, INK, 467)
    draw_candles(cv, 30, 668, 467, 62)
    cv.draw_text(30, 738, "Sources: Nasdaq - Reuters", 2, INK)
    cv.draw_text(497 - cv.text_width("6 Dec 2026", 2), 738,
                 "6 Dec 2026", 2, INK)
    # divider
    cv.vline(512, 518, 232, INK, 1)
    # Gambia
    cv.draw_text(527, 518, "AFRICA - THE GAMBIA", 2, RED)
    y = 540
    for line in cv.wrap("MARBLES COUNTED, RESULT DUE TONIGHT", 3, 467):
        cv.draw_text(527, y, line, 3, INK)
        y += 27
    cv.draw_para(527, 600, "Gambians voted on Saturday by marble ballot. "
                 "Incumbent Adama Barrow seeks a third term; results are "
                 "due tonight.", 2, INK, 467)
    draw_drum(cv, 527, 668, 467, 62)
    cv.draw_text(527, 738, "Sources: Reuters - AP", 2, INK)
    cv.draw_text(W - 30 - cv.text_width("6 Dec 2026", 2), 738,
                 "6 Dec 2026", 2, INK)
    cv.hline(30, 762, W - 60, INK, 2)

    # ---- bottom row: Bitcoin | Earlier this week
    cv.draw_text(30, 780, "CRYPTO - SUNDAY MARKETS", 2, RED)
    y = 802
    for line in cv.wrap("BITCOIN HOLDS AT $44,300", 3, 467):
        cv.draw_text(30, y, line, 3, INK)
        y += 27
    cv.draw_para(30, 832, "Bitcoin traded near $44,322 early today, down "
                 "10.6% in a day, after Friday's slide below $50,000.",
                 2, INK, 467)
    draw_coin(cv, 30, 892, 200, 76)
    cv.draw_text(250, 900, "BTC $44,322", 2, INK)
    cv.draw_text(250, 922, "ETH $1,353", 2, INK)
    cv.draw_text(250, 944, "SOL $57", 2, INK)
    cv.draw_text(30, 978, "Source: CoinGecko", 2, INK)
    cv.draw_text(497 - cv.text_width("6 December 2026", 2), 978,
                 "6 December 2026", 2, INK)
    # divider
    cv.vline(512, 780, 218, INK, 1)
    # background strip
    cv.draw_text(527, 780, "EARLIER THIS WEEK", 2, RED)
    items = [
        ("1 DEC - ", "Warren Buffett dies at 96, Berkshire Hathaway says."),
        ("4 DEC - ", "US F-16 goes down near the Strait of Hormuz; pilot rescued."),
        ("5 DEC - ", "China tunnel fire kills 26, state media reports."),
    ]
    y = 806
    for date, text in items:
        cv.fill(527, y + 3, 10, 10, RED)
        y = cv.draw_para(545, y, date + text, 2, INK, 449)
        y += 8
    cv.draw_text(527, 950, "Sources: Berkshire Hathaway - US Central", 2, INK)
    cv.draw_text(527, 968, "Command - Chinese state media", 2, INK)

    # footer
    cv.draw_text_center(30, 994, W - 60,
                         "THE WORLD - SUNDAY 6 DECEMBER 2026 - PAGE 1", 2, INK)
    return cv


def main():
    out = Path(os.environ.get("ENTRY_PNG", "/output/entry.png"))
    out.parent.mkdir(parents=True, exist_ok=True)
    data = png_bytes(build_page())
    out.write_bytes(data)
    print(f"wrote {out} ({len(data)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
