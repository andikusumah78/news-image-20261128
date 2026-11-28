"""Sum up 28 November 2026 world news in one image.

Pure-stdlib Python 3.13 program. It draws a newspaper front page
(1024x1024 PNG) with the day's biggest stories, verified against
multiple news sources for Saturday 28 November 2026, and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Stories pictured (all happened / first reported 28 Nov 2026):
  1. Blast at a mining-explosives depot beside a school in Asadabad,
     Kunar, Afghanistan: 7 students killed, up to 99 injured
  2. Russia claims 1,246 Ukrainian drones downed overnight (record
     claim, unverified); Kyiv offers a Black Sea ceasefire
  3. Saudi defences destroy a Houthi cruise missile aimed at Riyadh,
     third weapon type fired at the kingdom in 72 hours
  4. Israeli strike kills two MSF staff outside a clinic in Gaza City
  5. Liberals win a landslide in Victoria, ending 12 years of Labor;
     Jess Wilson to be first woman elected premier
  6. Taiwan votes in local elections and a nuclear referendum as
     China sends 33 warplanes and 8 warships around the island
Also today: Germany passes a record EUR 556bn budget; Kenya cult
leader Mackenzie guilty of 123 deaths; Peru helicopter crash kills 8;
Spain votes Sunday; COP31 talks collapse; Ukraine says its drones
sank the Russian warship Merkury off Libya; Wall St rallies.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

INK = (26, 26, 26)
PAPER = (250, 248, 242)
RED = (178, 34, 34)
GREY = (110, 110, 110)
WHITE = (255, 255, 255)
LIGHT = (232, 228, 218)

# ------------------------------------------------------------------ font
# 5x7 bitmap glyphs, drawn for this entry. '#' is ink, '.' is blank.
# Only the characters the page needs are defined.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": ("..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(b"\xff" * (W * H * 3))
for i in range(0, W * H * 3, 3):
    buf[i] = PAPER[0]
    buf[i + 1] = PAPER[1]
    buf[i + 2] = PAPER[2]


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o] = color[0]
        buf[o + 1] = color[1]
        buf[o + 2] = color[2]


def rect(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        buf[o:o + len(row)] = row


def hline(x, y, w, color, t=1):
    rect(x, y, w, t, color)


def vline(x, y, h, color, t=1):
    rect(x, y, t, h, color)


def disc(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


def ring(cx, cy, r, color, t=2):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        rect(cx - dx, cy + dy, t, 1, color)
        rect(cx + dx - t + 1, cy + dy, t, 1, color)


def line(x0, y0, x1, y1, color):
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        px(x0 + round(dx * i / steps), y0 + round(dy * i / steps), color)


# ------------------------------------------------------------------- text
def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "#":
                    rect(cx + gx * scale, y + gy * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(y, s, scale, color):
    draw_text((W - text_width(s, scale)) // 2, y, s, scale, color)


def wrap(s, max_chars):
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = word if not cur else cur + " " + word
    if cur:
        lines.append(cur)
    return lines


def paragraph(x, y, s, scale, color, max_chars, leading=4):
    for ln in wrap(s, max_chars):
        draw_text(x, y, ln, scale, color)
        y += 7 * scale + leading
    return y


# ------------------------------------------------------------------ icons
def icon_drone(x, y):
    line(x + 14, y + 14, x + 82, y + 82, INK)
    line(x + 82, y + 14, x + 14, y + 82, INK)
    for cx, cy in ((14, 14), (82, 14), (14, 82), (82, 82)):
        ring(x + cx, y + cy, 10, INK, 3)
    disc(x + 48, y + 48, 12, RED)
    rect(x + 38, y + 44, 20, 8, WHITE)


def icon_missile(x, y):
    rect(x + 42, y + 10, 12, 50, INK)
    line(x + 42, y + 10, x + 48, y + 0, INK)
    line(x + 54, y + 10, x + 48, y + 0, INK)
    rect(x + 45, y + 22, 6, 8, WHITE)
    rect(x + 32, y + 52, 10, 16, INK)
    rect(x + 54, y + 52, 10, 16, INK)
    line(x + 48, y + 60, x + 40, y + 88, RED)
    line(x + 48, y + 60, x + 48, y + 92, RED)
    line(x + 48, y + 60, x + 56, y + 88, RED)
    hline(x, y + 94, 96, INK, 3)


def icon_burst(x, y):
    for k in range(10):
        a = math.pi * k / 5 - math.pi / 2
        x1 = x + 48 + int(44 * math.cos(a))
        y1 = y + 48 + int(44 * math.sin(a))
        line(x + 48, y + 48, x1, y1, RED if k % 2 else INK)
    disc(x + 48, y + 48, 12, INK)
    disc(x + 48, y + 48, 6, RED)


def icon_parliament(x, y):
    for row in range(3):
        for col in range(6 - row):
            sx = x + 14 + col * 13 + row * 6
            sy = y + 18 + row * 24
            c = RED if (row == 2 and col >= 2) else INK
            rect(sx, sy, 10, 10, c)
    hline(x + 8, y + 90, 80, INK, 3)


# ------------------------------------------------------------------- page
M = 24
CW = W - 2 * M  # 976

# Masthead
draw_centered(20, "THE WORLD IN ONE DAY", 6, INK)
draw_centered(74, "SATURDAY 28 NOVEMBER 2026", 3, RED)
hline(M, 106, CW, INK, 4)
hline(M, 114, CW, INK, 2)

# Lead story
y = 128
draw_text(M, y, "ASADABAD, KUNAR - AFGHANISTAN", 2, RED)
y += 22
draw_text(M, y, "KUNAR BLAST KILLS SEVEN SCHOOLCHILDREN", 4, INK)
y += 40
y = paragraph(
    M, y,
    "An explosion at a depot storing mining explosives beside a middle "
    "school in Asadabad killed seven students and injured up to 99 "
    "people on Saturday morning. Officials blame negligence at the "
    "depot and the toll may rise.",
    2, INK, 81)
hline(M, y + 6, CW, INK, 2)

# Grid of four stories, 2 x 2
CELL_W = 482
CELL_H = 168
GAP = 12
GRID_Y = y + 20
stories = [
    ("KYIV - UKRAINE", "DRONE WAR AT RECORD SCALE",
     "Russia says it downed 1,246 Ukrainian drones overnight, a "
     "record claim that could not be verified. Kyiv offers a Black "
     "Sea ceasefire to let food exports flow.",
     icon_drone),
    ("RIYADH - SAUDI ARABIA", "HOUTHI MISSILE AIMED AT RIYADH",
     "Saudi defences destroyed a Houthi cruise missile aimed at "
     "Riyadh, the third weapon type fired at the kingdom in 72 hours.",
     icon_missile),
    ("GAZA CITY - PALESTINE", "ISRAELI STRIKE KILLS TWO MSF STAFF",
     "An Israeli strike killed two staff of the medical charity MSF "
     "outside a clinic in Gaza City. Israel says they were Hamas-"
     "linked but gave no evidence.",
     icon_burst),
    ("MELBOURNE - AUSTRALIA", "VICTORIA TURNS BLUE AFTER 12 YEARS",
     "The Liberals won a landslide in Victoria, ending 12 years of "
     "Labor rule. Jess Wilson will be the first woman elected "
     "premier of the state. Ben Carroll conceded.",
     icon_parliament),
]
for i, (kicker, head, body, icon) in enumerate(stories):
    cx = M + (i % 2) * (CELL_W + GAP)
    cy = GRID_Y + (i // 2) * (CELL_H + GAP)
    icon(cx, cy)
    tx = cx + 108
    draw_text(tx, cy + 2, kicker, 2, RED)
    paragraph(tx, cy + 20, head, 2, INK, 31, leading=3)
    paragraph(tx, cy + 62, body, 2, (60, 60, 60), 31, leading=3)

# Sixth story, full width
y = GRID_Y + 2 * CELL_H + GAP + 8
hline(M, y, CW, INK, 2)
y += 14
draw_text(M, y, "TAIPEI - TAIWAN", 2, RED)
y += 20
draw_text(M, y, "TAIWAN VOTES UNDER CHINA'S GAZE", 3, INK)
y += 30
y = paragraph(
    M, y,
    "Taiwan held local elections in 22 cities and counties, with a "
    "referendum on reversing its nuclear-free energy policy. China "
    "sent 33 warplanes and eight warships around the island.",
    2, INK, 81)
hline(M, y + 6, CW, INK, 2)

# Also today
y += 20
draw_text(M, y, "ALSO TODAY", 2, RED)
y += 22
also = [
    "GERMANY PASSES RECORD EUR 556BN BUDGET FOR 2027, WITH EUR 210BN IN NEW BORROWING",
    "KENYA CULT LEADER MACKENZIE GUILTY OF MANSLAUGHTER OF 123 FOLLOWERS",
    "PERU HELICOPTER CRASH KILLS 8 IN VRAEM RESCUE MISSION, EL NINO FLOODS HIT PERU AND ECUADOR",
    "SPAIN VOTES SUNDAY IN SNAP ELECTION - COP31 CLIMATE TALKS COLLAPSE IN TURKIYE",
    "UKRAINE SAYS ITS DRONES SANK RUSSIAN WARSHIP MERKURY OFF LIBYA - MSF NOW 17 DEAD IN GAZA",
    "WALL ST RALLIES AS BLACK FRIDAY BEGINS - BRENT CRUDE NEAR 90 DOLLARS",
]
for item in also:
    y = paragraph(M + 16, y, "- " + item, 2, INK, 79, leading=3)

# Footer band
rect(0, 936, W, 88, INK)
draw_centered(952, "SATURDAY 28 NOVEMBER 2026", 2, WHITE)
draw_centered(978, "THE WORLD IN ONE DAY - MAKE.FUN", 2, (200, 200, 200))


# -------------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


raw = bytearray()
for yy in range(H):
    raw.append(0)
    raw += buf[yy * W * 3:(yy + 1) * W * 3]

ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", ihdr)
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "entry.png"), "wb") as f:
    f.write(png)
