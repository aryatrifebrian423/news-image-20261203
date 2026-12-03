#!/usr/bin/env python3
"""news-image-20261203: one image summing up the world's news of
Thursday 3 December 2026.

Pure Python 3 standard library (os, struct, zlib). No network, no
dependencies. Draws a 1024x1024 newspaper poster with a hand-built
5x7 bitmap font and writes it to /output/entry.png (or the directory
named by MAKEFUN_OUTPUT_DIR). Deterministic: two runs write identical
bytes (fixed zlib level, no timestamps anywhere in the file).

Every story on the poster happened, or was first reported, on
Thursday 3 December 2026, verified against the day's reporting
(BBC, CNN, Al Jazeera, Reuters, The Guardian, NYT, CNBC, SCMP and
the day summary at oneturn.news). 50 stories: a climax panel on the
Kyiv strikes, two big panels on Buffett and the Epstein bill, and
47 more across three region columns, plus a numbers strip.
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, drawn from scratch for this entry. Each glyph is
# seven rows of five bits; "#" is ink, "." is empty. All poster text
# is set in capitals, so only capitals, digits and punctuation live here.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
}

# ------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (20, 20, 20)
NAVY = (14, 42, 71)
NAVY_LT = (28, 66, 102)
RED = (176, 30, 36)
RED_DK = (122, 18, 24)
GOLD = (200, 155, 46)
GOLD_BG = (245, 226, 178)
TEAL = (15, 107, 92)
CREAM = (252, 248, 238)
GREY = (110, 110, 104)
RULE = (180, 172, 154)
WHITE = (255, 255, 255)
SKY = (232, 214, 180)

# ------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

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

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for a in range(360):
            import math
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            for dx in range(t):
                for dy in range(t):
                    self.set(x + dx, y + dy, c)

    def text(self, x, y, s, scale, c):
        """Draw uppercase text; unknown chars become a blank."""
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, max_chars):
    """Greedy word wrap; returns a list of lines."""
    words = s.split(" ")
    lines = []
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

# ------------------------------------------------------------- stories
# 50 stories, all verified as happening or first reported on
# Thursday 3 December 2026. Climax 3 + 47 in three columns.
COL_A = [
    "RUBIO: UKRAINE WAR COULD SPREAD",
    "KIM MEETS XI IN BEIJING, PLEDGE CLOSER TIES",
    "HUANG FACES SENATE OVER CHIPS TO CHINA",
    "HOUTHI DEBRIS INJURES 4 IN RIYADH",
    "POPE CONDEMNS SETTLER ATTACKS ON CHURCHES",
    "BENNETT REJECTS EISENKOT GOVERNMENT BID",
    "FORT HOOD EXECUTION CLEARED FOR SAT 5 DEC",
    "US TOP COURT WEIGHS AR-15 RIFLE BANS",
    "INDIA PASSES SEAT AND WOMEN'S QUOTA BILL",
    "OIL HIGH AS HORMUZ TENSIONS CONTINUE",
    "TRUMP CLEARS SYRIA FOR US MILITARY AID",
    "UN: ISRAEL LIKELY COMMITTED WAR CRIMES",
    "SPAIN: POLICE SAY SANCHEZ OBSTRUCTED PROBES",
    "RESSA TESTIFIES AT DUTERTE ICC TRIAL",
    "IMAMOGLU SHOWS NEW DIPLOMA FOR 2027 RUN",
    "NOBEL ROW IN OSLO OVER COMMITTEE CHAIR",
]
COL_B = [
    "PAPUA UNREST: 17 KILLED, 6 CHILDREN DEAD",
    "100+ FEARED DEAD OFF MAURITANIA, 300 ABOARD",
    "UAE QUITS SUDAN PEACE QUAD; FAMINE WARNING",
    "CONGO STARTS EBOLA VACCINE TRIAL",
    "KENYA STARTS COMMERCIAL OIL OUTPUT",
    "PNG REJECTS BOUGAINVILLE VOTE, 81-25",
    "SYRIAN EX-GENERAL SENT TO FRANCE FOR TRIAL",
    "PENTAGON: CHINA TESTED SPACE WEAPON",
    "HASINA TO RETURN TO BANGLADESH IN DECEMBER",
    "EL SALVADOR TRIAL: 500+ GANG SUSPECTS",
    "HAITI TROOPS MOVE TO RETAKE CARREFOUR",
    "BOLIVIA EX-GENERAL JAILED 15 YEARS",
    "MERCOSUR SUMMIT OPENS AMID TRADE ROW",
    "ARGENTINA POVERTY ROSE TO 43.4% IN Q3",
    "CALIFORNIA STORM: 1 DEAD, 10 IN OF RAIN",
    "NEPAL FLOOD TOLL RISES TO 5,366",
]
COL_C = [
    "AUSTRALIA OKs BIGGEST COALMINE EXPANSION",
    "YEN BREAKS 160 PER DOLLAR; US YIELD OVER 5%",
    "CHINA CURBS HUMANOID ROBOT EXPORTS",
    "OIL GLUT FORECAST: +5M BARRELS A DAY",
    "SALESFORCE -10%, MACY'S -15% ON OUTLOOKS",
    "UK PETROL -16P IN RECORD MONTHLY DROP",
    "NOVEMBER WAS RECORD WARM, MODELS BEATEN",
    "GAIA MAPS BILLIONS OF STARS, NEAR BLACK HOLE",
    "NHS AI TEST PREDICTS HEART ATTACKS 10 YRS OUT",
    "ANTHROPIC FINDING STIRS ENCRYPTION WORRY",
    "UNESCO LISTS CHINESE FOOD, PALESTINIAN BREAD",
    "CHESS: GUKESH DRAWS GAME 7, SINDAROV LEADS",
    "INDIA-NZ TEST DRAWN 0-0 AS RAIN FALLS",
    "MLB LOCKOUT BEGINS; 2027 SEASON IN DOUBT",
    "EU MOVES TO SCRAP GAS STORAGE MANDATE",
]

NUMBERS = ("THE DAY IN NUMBERS: 25 KILLED IN UKRAINE  -  100+ LOST "
           "OFF MAURITANIA  -  17 DEAD IN PAPUA  -  5,366 NEPAL TOLL  -  "
           "6,000+ EBOLA DEATHS  -  96")

FOOTER = ("ALL 50 STORIES HAPPENED OR WERE FIRST REPORTED 3 DECEMBER 2026  -  "
          "SOURCES: BBC, CNN, AL JAZEERA, REUTERS, GUARDIAN, NYT, ONETURN.NEWS")
MARKETS = "MARKETS: S&P 500 7,401  -  FTSE 100 10,924  -  BRENT $92.46  -  US 10-YEAR 5.08%"


# ------------------------------------------------------------- layout
def draw_masthead(cv):
    cv.rect(0, 0, W, 104, NAVY)
    cv.rect(0, 104, W, 4, GOLD)
    # small globe mark at left
    cv.ring(52, 52, 30, GOLD, 3)
    cv.line(22, 52, 82, 52, GOLD)
    cv.line(52, 22, 52, 82, GOLD)
    cv.line(30, 30, 74, 74, GOLD)
    cv.line(74, 30, 30, 74, GOLD)
    cv.text(96, 18, "THURSDAY 3 DECEMBER 2026", 5, WHITE)
    cv.text(96, 66, "THE WORLD IN ONE IMAGE  -  50 STORIES  -  EVERY STORY "
                     "CHECKED AS 3 DEC 2026", 2, (200, 210, 225))


def draw_climax(cv):
    # ---- Kyiv panel, left, dominant
    x, y, w, h = 16, 120, 616, 268
    cv.rect(x, y, w, h, RED_DK)
    cv.rect(x, y, w, 6, RED)
    # skyline silhouette along the bottom of the panel
    base = y + h - 58
    buildings = [(0, 40), (48, 58), (96, 34), (150, 66), (210, 44),
                 (268, 70), (330, 38), (386, 60), (448, 42), (500, 56),
                 (556, 32)]
    for bx, bh in buildings:
        cv.rect(x + bx, base - bh, 44, bh + 58, (30, 10, 12))
    # explosion starburst above the skyline, right side, clear of text
    ex, ey = x + 520, y + 58
    for ang in range(0, 360, 15):
        import math
        r = 60 if ang % 30 == 0 else 38
        tx = int(ex + r * math.cos(math.radians(ang)))
        ty = int(ey + r * math.sin(math.radians(ang)) * 0.7)
        cv.line(ex, ey, tx, ty, GOLD)
    cv.disc(ex, ey, 22, GOLD)
    cv.disc(ex, ey, 12, (255, 220, 120))
    cv.text(x + 24, y + 14, "KYIV STRUCK", 7, WHITE)
    cv.text(x + 24, y + 78, "25 KILLED ACROSS UKRAINE", 3, (255, 220, 120))
    cv.text(x + 24, y + 108, "GERMAN EMBASSY IN KYIV HIT", 3, WHITE)
    cv.text(x + 24, y + 138, "90+ INJURED - KHARKIV BUS STATION: 6 DEAD", 2,
            (240, 220, 200))
    cv.text(x + 24, y + 162, "ZELENSKY: DELIBERATE, BRAZEN AND VILE TERROR", 2,
            (240, 220, 200))
    cv.text(x + 24, y + 186, "FRANCE CONDEMNS MOSCOW'S CHOICE OF ESCALATION", 2,
            (240, 220, 200))

    # ---- Buffett panel, top right
    x2, w2 = 648, 360
    cv.rect(x2, y, w2, 124, NAVY)
    cv.rect(x2, y, w2, 6, GOLD)
    cv.text(x2 + 16, y + 12, "BUFFETT DIES AT 96", 3, GOLD)
    cv.text(x2 + 16, y + 40, "ORACLE OF OMAHA", 2, WHITE)
    cv.text(x2 + 16, y + 56, "BERKSHIRE ~$1 TRILLION", 2, WHITE)
    cv.text(x2 + 16, y + 72, "EMPIRE - $150BN+ TO CHARITY", 2, WHITE)
    cv.text(x2 + 16, y + 88, "DIED TUE 1 DEC - TRIBUTES", 2, (200, 210, 225))
    cv.text(x2 + 16, y + 104, "POUR IN", 2, (200, 210, 225))

    # ---- Epstein panel, bottom right
    y3 = y + 132
    cv.rect(x2, y3, w2, 136, (38, 38, 40))
    cv.rect(x2, y3, w2, 6, TEAL)
    cv.text(x2 + 16, y3 + 12, "EPSTEIN FILES", 3, WHITE)
    cv.text(x2 + 16, y3 + 34, "BILL PASSES", 3, WHITE)
    cv.text(x2 + 16, y3 + 60, "SENATE UNANIMOUS", 2, (180, 230, 220))
    cv.text(x2 + 16, y3 + 78, "3M PAGES WITHHELD", 2, WHITE)
    cv.text(x2 + 16, y3 + 96, "NOW TO TRUMP TO SIGN", 2, WHITE)
    cv.text(x2 + 16, y3 + 114, "VICTIMS CAN SUE FOR RECORDS", 2,
            (200, 200, 200))


def draw_numbers(cv):
    y = 400
    cv.rect(0, y, W, 40, GOLD)
    lines = wrap(NUMBERS, 76)
    yy = y + 6
    for ln in lines:
        cv.text_center(W // 2, yy, ln, 2, NAVY)
        yy += 16


def draw_column(cv, x, w, heading, stories, y0):
    cv.rect(x, y0, w, 24, NAVY_LT)
    cv.text(x + 10, y0 + 4, heading, 2, WHITE)
    yy = y0 + 30
    for i, story in enumerate(stories):
        if i % 2 == 0:
            cv.rect(x, yy - 2, w, 29, CREAM)
        lines = wrap(story, 27)
        ly = yy
        for ln in lines[:2]:
            cv.text(x + 8, ly, ln, 2, INK)
            ly += 15
        yy += 30
    return yy


def draw_grid(cv):
    y0 = 452
    col_w = 320
    xs = [16, 352, 688]
    heads = ["WAR AND DIPLOMACY", "ASIA-PACIFIC AND AFRICA",
             "ECONOMY, TECH AND SPORT"]
    cols = [COL_A, COL_B, COL_C]
    for x, head, stories in zip(xs, heads, cols):
        draw_column(cv, x, col_w, head, stories, y0)
    cv.hline(16, y0 + 30 + 16 * 30 + 2, 992, RULE, 2)


def draw_footer(cv):
    y = 972
    cv.rect(0, y, W, 52, NAVY)
    lines = wrap(FOOTER, 84)
    yy = y + 6
    for ln in lines:
        cv.text_center(W // 2, yy, ln, 2, WHITE)
        yy += 15
    cv.text_center(W // 2, yy, MARKETS, 2, GOLD)

# ------------------------------------------------------------- PNG out
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_climax(cv)
    draw_numbers(cv)
    draw_grid(cv)
    draw_footer(cv)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
