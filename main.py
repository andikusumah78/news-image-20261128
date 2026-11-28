#!/usr/bin/env python3
"""Draw a one-page newspaper front page summing up the world news of
Saturday 28 November 2026, and write it as a 1024x1024 PNG.

Pure standard library only. No network, no clock, no randomness, so the
bytes are identical on every run.
"""

import os
import struct
import zlib

PAGE_W = 1024
PAGE_H = 1024
PAPER = 255
INK = 0
SHADE = 232

# ---------------------------------------------------------------------------
# 5x7 bitmap font.
#
# Each glyph is seven rows; every row is one integer whose five low bits
# are the pixels, leftmost pixel in bit 4. A set bit is ink.
# ---------------------------------------------------------------------------
GLYPHS = {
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
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    "g": (0x0E, 0x11, 0x11, 0x1E, 0x10, 0x11, 0x0E),
    "h": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    "q": (0x00, 0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1C, 0x08, 0x08, 0x08, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0A, 0x04, 0x08),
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
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    "-": (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
}


def glyph_rows(ch):
    try:
        return GLYPHS[ch]
    except KeyError:
        raise ValueError("no glyph for character %r" % ch)


class Sheet:
    """A grayscale pixel page with tiny drawing helpers."""

    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.px = bytearray([PAPER] * (width * height))

    def dot(self, x, y, val=INK):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = val

    def fill(self, x, y, w, h, val):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = yy * self.w
            for xx in range(x0, x1):
                self.px[base + xx] = val

    def hline(self, x, y, w, val=INK, thick=1):
        self.fill(x, y, w, thick, val)

    def vline(self, x, y, h, val=INK, thick=1):
        self.fill(x, y, thick, h, val)

    def frame(self, x, y, w, h, val=INK, thick=2):
        self.hline(x, y, w, val, thick)
        self.hline(x, y + h - thick, w, val, thick)
        self.vline(x, y, h, val, thick)
        self.vline(x + w - thick, y, h, val, thick)

    def line(self, x0, y0, x1, y1, val=INK, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.fill(x - thick // 2, y - thick // 2, thick, thick, val)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, val=INK, thick=2):
        import math
        steps = max(24, r * 6)
        prev = None
        for i in range(steps + 1):
            ang = 2.0 * math.pi * i / steps
            pt = (cx + int(round(r * math.cos(ang))),
                  cy + int(round(r * math.sin(ang))))
            if prev is not None:
                self.line(prev[0], prev[1], pt[0], pt[1], val, thick)
            prev = pt

    # -- text -------------------------------------------------------------
    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def put_text(self, x, y, s, scale, val=INK):
        cx = x
        for ch in s:
            rows = glyph_rows(ch)
            for r, bits in enumerate(rows):
                for c in range(5):
                    if bits & (1 << (4 - c)):
                        self.fill(cx + c * scale, y + r * scale,
                                  scale, scale, val)
            cx += 6 * scale
        return cx

    def put_centred(self, cx, y, s, scale, val=INK):
        w = self.text_width(s, scale)
        return self.put_text(cx - w // 2, y, s, scale, val)

    def wrap(self, s, max_chars):
        lines = []
        for para in s.split("\n"):
            words = para.split(" ")
            cur = ""
            for word in words:
                trial = word if not cur else cur + " " + word
                if len(trial) <= max_chars:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    cur = word
            if cur:
                lines.append(cur)
        return lines


# ---------------------------------------------------------------------------
# Small drawn icons (all line art, no images).
# ---------------------------------------------------------------------------

def icon_drone(pg, x, y, s):
    pg.frame(x, y, s, s, INK, 2)
    cx, cy = x + s // 2, y + s // 2
    pg.line(x + 8, y + 8, cx - 8, cy - 8, INK, 2)
    pg.line(x + s - 8, y + 8, cx + 8, cy - 8, INK, 2)
    pg.line(x + 8, y + s - 8, cx - 8, cy + 8, INK, 2)
    pg.line(x + s - 8, y + s - 8, cx + 8, cy + 8, INK, 2)
    pg.circle(x + 8, y + 8, 6, INK, 2)
    pg.circle(x + s - 8, y + 8, 6, INK, 2)
    pg.circle(x + 8, y + s - 8, 6, INK, 2)
    pg.circle(x + s - 8, y + s - 8, 6, INK, 2)
    pg.fill(cx - 10, cy - 6, 20, 12, INK)
    pg.fill(cx - 4, cy + 6, 8, 6, INK)


def icon_missile(pg, x, y, s):
    pg.frame(x, y, s, s, INK, 2)
    pg.line(x + 14, y + s - 14, x + s - 20, y + 16, INK, 4)
    pg.line(x + s - 20, y + 16, x + s - 10, y + 12, INK, 3)
    pg.line(x + s - 20, y + 16, x + s - 14, y + 26, INK, 3)
    pg.line(x + 14, y + s - 14, x + 24, y + s - 12, INK, 3)
    pg.line(x + 14, y + s - 14, x + 12, y + s - 24, INK, 3)
    pg.line(x + 14, y + s - 14, x + 6, y + s - 6, INK, 2)
    pg.line(x + 6, y + s - 6, x + 14, y + s - 2, INK, 2)
    pg.line(x + 6, y + s - 6, x + 2, y + s - 14, INK, 2)


def icon_cross(pg, x, y, s):
    pg.frame(x, y, s, s, INK, 2)
    cx, cy = x + s // 2, y + s // 2
    pg.fill(cx - 6, cy - 18, 12, 36, INK)
    pg.fill(cx - 18, cy - 6, 36, 12, INK)


def icon_ballot(pg, x, y, s):
    pg.frame(x, y, s, s, INK, 2)
    pg.frame(x + 12, y + 34, s - 24, 18, INK, 2)
    pg.hline(x + 20, y + 34, s - 40, INK, 3)
    pg.line(x + 20, y + 26, x + 28, y + 12, INK, 2)
    pg.line(x + 28, y + 12, x + 38, y + 12, INK, 2)
    pg.line(x + 38, y + 12, x + 46, y + 26, INK, 2)
    pg.line(x + 22, y + 44, x + 28, y + 50, INK, 2)
    pg.line(x + 28, y + 50, x + 42, y + 38, INK, 2)


def icon_check(pg, x, y, s):
    pg.frame(x, y, s, s, INK, 2)
    pg.circle(x + s // 2, y + s // 2, 20, INK, 3)
    pg.line(x + 18, y + 34, x + 28, y + 44, INK, 3)
    pg.line(x + 28, y + 44, x + 48, y + 22, INK, 3)


def icon_bars(pg, x, y, s):
    pg.frame(x, y, s, s, INK, 2)
    pg.hline(x + 8, y + s - 10, s - 16, INK, 3)
    pg.fill(x + 12, y + 40, 10, s - 50, INK)
    pg.fill(x + 27, y + 28, 10, s - 38, INK)
    pg.fill(x + 42, y + 16, 10, s - 26, INK)


def icon_burst(pg, cx, cy):
    import math
    outer = 52
    inner = 20
    points = []
    spikes = 12
    for i in range(spikes * 2):
        r = outer if i % 2 == 0 else inner
        ang = math.pi * i / spikes
        points.append((cx + int(round(r * math.cos(ang))),
                       cy + int(round(r * math.sin(ang)))))
    for i, pt in enumerate(points):
        nxt = points[(i + 1) % len(points)]
        pg.line(pt[0], pt[1], nxt[0], nxt[1], INK, 3)
        pg.line(cx, cy, pt[0], pt[1], INK, 1)
    pg.circle(cx, cy, 12, INK, 3)


# ---------------------------------------------------------------------------
# The day's stories, in my own words.
# ---------------------------------------------------------------------------

LEAD_KICKER = "LEAD STORY - KUNAR, AFGHANISTAN"
LEAD_HEAD = ["SCHOOL BLAST KILLS 10,", "110 HURT IN KUNAR"]
LEAD_BODY = (
    "An explosion beside a middle school in Asadabad killed at least 10 people "
    "and hurt more than 110, most of them children, officials said on Saturday.\n"
    "Early reports blame carelessness at a depot holding mining explosives next "
    "to the school. The blast struck at about 10 in the morning, and the injured "
    "were rushed to hospital."
)

BOXES = [
    ("UKRAINE", "RECORD DRONE NIGHT",
     "Russia says it downed 1,246 Ukrainian drones. Ukraine stopped 141 of 162 "
     "Russian drones.", icon_drone),
    ("SAUDI ARABIA", "MISSILE AT RIYADH STOPPED",
     "Saudi defences shot down a Houthi cruise missile aimed at Riyadh, the "
     "third in 72 hours.", icon_missile),
    ("GAZA", "TWO MSF STAFF KILLED",
     "An Israeli strike killed two MSF watchmen at a Gaza City clinic. MSF has "
     "lost 17 staff.", icon_cross),
    ("AUSTRALIA", "VICTORIA TURNS BLUE",
     "Conservatives swept Victoria, ending 12 years of Labor rule. Jess Wilson, "
     "36, is premier.", icon_ballot),
    ("TAIWAN", "TAIWAN VOTES AS CHINA WATCHES",
     "Taiwan voted in local polls and on nuclear power, as China sent 33 "
     "warplanes nearby.", icon_check),
    ("GERMANY", "RECORD BUDGET PASSES",
     "Germany passed a record 556 billion euro budget for 2027, with 210.4 "
     "billion in new debt.", icon_bars),
]

ALSO_TODAY = (
    "S&P cuts France's outlook to negative. Spain votes on Sunday in a snap "
    "election, with the conservatives ahead in the polls. Eight migrants die "
    "trying to reach the Canary Islands."
)

FOOTER = "Sources: Reuters, AP, AFP, CNN, MSF, ABC. Drawn by code. No photos."


def kicker_tag(pg, x, y, label, scale=2):
    w = pg.text_width(label, scale) + 14
    pg.fill(x, y, w, 20, INK)
    pg.put_text(x + 7, y + 3, label, scale, PAPER)


def build_page():
    pg = Sheet(PAGE_W, PAGE_H)
    left = 32
    right = 992
    width = right - left

    # Masthead.
    pg.put_centred(PAGE_W // 2, 26, "THE WORLD TODAY", 7)
    pg.hline(left, 86, width, INK, 3)
    pg.hline(left, 92, width, INK, 1)
    pg.put_centred(PAGE_W // 2, 102, "SATURDAY 28 NOVEMBER 2026", 3)
    pg.put_text(left, 106, "EST. 2026", 2)
    pg.put_text(right - pg.text_width("ONE DAY, ONE PAGE", 2), 106,
                "ONE DAY, ONE PAGE", 2)
    pg.hline(left, 130, width, INK, 3)

    # Lead story.
    kicker_tag(pg, left, 144, LEAD_KICKER)
    y = 176
    for line in LEAD_HEAD:
        pg.put_text(left, y, line, 4)
        y += 34
    icon_burst(pg, 880, 192)
    body_lines = pg.wrap(LEAD_BODY, 80)
    y = 252
    for i, line in enumerate(body_lines):
        if i == 2:
            y += 10
        pg.put_text(left, y, line, 2)
        y += 18
    pg.hline(left, 366, width, INK, 2)

    # Section label.
    pg.put_text(left, 382, "AROUND THE WORLD", 3)
    pg.hline(left, 408, width, INK, 1)

    # Grid of six boxed stories: two columns, three rows.
    box_w = 472
    box_h = 150
    gap_x = 16
    gap_y = 10
    top = 420
    for idx, (kicker, head, body, draw_icon) in enumerate(BOXES):
        col = idx % 2
        row = idx // 2
        bx = left + col * (box_w + gap_x)
        by = top + row * (box_h + gap_y)
        pg.fill(bx, by, box_w, box_h, SHADE)
        pg.frame(bx, by, box_w, box_h, INK, 2)
        draw_icon(pg, bx + 12, by + 14, 64)
        tx = bx + 88
        kicker_tag(pg, tx, by + 14, kicker)
        pg.put_text(tx, by + 42, head, 2)
        wrapped = pg.wrap(body, 31)
        yy = by + 68
        for line in wrapped:
            pg.put_text(tx, yy, line, 2)
            yy += 18

    # Also today.
    ay = top + 3 * box_h + 2 * gap_y + 14
    kicker_tag(pg, left, ay, "ALSO TODAY")
    also_lines = pg.wrap(ALSO_TODAY, 80)
    y = ay + 30
    for line in also_lines:
        pg.put_text(left, y, line, 2)
        y += 18

    # Footer.
    pg.hline(left, y + 8, width, INK, 1)
    pg.put_text(left, y + 18, FOOTER, 2)
    return pg


# ---------------------------------------------------------------------------
# PNG encoding (grayscale, 8 bit, filter 0 on every scanline).
# ---------------------------------------------------------------------------

def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(pg):
    raw = bytearray()
    for yy in range(pg.h):
        raw.append(0)
        raw += pg.px[yy * pg.w:(yy + 1) * pg.w]
    ihdr = struct.pack(">IIBBBBB", pg.w, pg.h, 8, 0, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output/entry.png")
    if out_dir.endswith(".png"):
        out_path = out_dir
        folder = os.path.dirname(out_path)
    else:
        out_path = os.path.join(out_dir, "entry.png")
        folder = out_dir
    if folder:
        os.makedirs(folder, exist_ok=True)
    data = encode_png(build_page())
    with open(out_path, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
