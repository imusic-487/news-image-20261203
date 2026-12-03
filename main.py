#!/usr/bin/env python3
"""Draw the one-day news image for Thursday 3 December 2026.

A single 1024x1024 front page: a masthead naming the day, three lead
stories, and 48 more stories in a grid -- 51 stories in all, every one
published or first reported on 3 December 2026 (any time zone).

Everything is drawn with the standard library only: a tiny 5x7 bitmap
font, filled rectangles and circles, and a hand-rolled PNG encoder
(zlib + struct). No network, no time, no randomness: two runs write
byte-identical files.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
NAVY_LIGHT = (31, 52, 94)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
TILE_BG = (255, 255, 255)
TILE_EDGE = (213, 208, 197)
MUTED = (90, 86, 76)

CAT = {
    "politics": (176, 58, 46),
    "world": (31, 78, 121),
    "economy": (125, 102, 8),
    "sport": (30, 132, 73),
    "culture": (108, 52, 131),
    "tech": (14, 102, 85),
    "health": (169, 50, 38),
    "justice": (93, 109, 126),
    "weather": (36, 113, 163),
    "society": (202, 111, 30),
}

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 cells; '1' is ink, '0' is blank. Uppercase,
# digits and a small set of punctuation only; all copy is set in caps.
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
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

GLYPH_W = 5
GLYPH_H = 7


def text_width(text, scale, tight=False):
    """Pixel width of text at the given scale (1 px gap between glyphs,
    or none when tight)."""
    if not text:
        return 0
    step = GLYPH_W * scale + (0 if tight else 1)
    return len(text) * step - (0 if tight else 1)


class Canvas:
    """A plain RGB pixel buffer with tiny shape helpers."""

    def __init__(self, width, height, colour):
        self.w = width
        self.h = height
        self.px = bytearray(colour * (width * height))

    def put(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = colour

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = colour

    def rect(self, x, y, w, h, colour):
        self.fill_rect(x, y, w, 1, colour)
        self.fill_rect(x, y + h - 1, w, 1, colour)
        self.fill_rect(x, y, 1, h, colour)
        self.fill_rect(x + w - 1, y, 1, h, colour)

    def hline(self, x, y, length, colour, thick=1):
        self.fill_rect(x, y, length, thick, colour)

    def circle(self, cx, cy, r, colour):
        """Outline circle by stepping around it in fine angles."""
        steps = max(24, r * 6)
        for k in range(steps):
            a = 2.0 * 3.141592653589793 * k / steps
            self.put(cx + int(r * _cos(a) + 0.5), cy + int(r * _sin(a) + 0.5), colour)

    def ellipse_h(self, cx, cy, rx, ry, colour):
        steps = max(24, rx * 6)
        for k in range(steps):
            a = 2.0 * 3.141592653589793 * k / steps
            self.put(cx + int(rx * _cos(a) + 0.5), cy + int(ry * _sin(a) + 0.5), colour)


def _cos(a):
    # Cosine via its Taylor series; a is already in [0, 2*pi).
    a = a % 6.283185307179586
    if a > 3.141592653589793:
        a -= 6.283185307179586
    a2 = a * a
    return 1.0 - a2 / 2.0 + a2 * a2 / 24.0 - a2 * a2 * a2 / 720.0


def _sin(a):
    return _cos(a - 1.5707963267948966)


def draw_text(canvas, x, y, text, scale, colour, tight=False):
    """Draw left-aligned text; unknown glyphs become blanks. With tight
    set, glyphs sit side by side with no gap, so a 15-character line
    still fits a 163 px grid tile at scale 2."""
    cx = x
    step = GLYPH_W * scale + (0 if tight else 1)
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is not None:
            for row in range(GLYPH_H):
                bits = glyph[row]
                for col in range(GLYPH_W):
                    if bits[col] == "1":
                        canvas.fill_rect(
                            cx + col * scale, y + row * scale, scale, scale, colour
                        )
        cx += step
    return cx - x


def draw_text_centred(canvas, cx, y, text, scale, colour):
    w = text_width(text, scale)
    draw_text(canvas, cx - w // 2, y, text, scale, colour)


# ------------------------------------------------------------ PNG encoder
def encode_png(width, height, rgb):
    """Encode raw RGB bytes as a deterministic, non-interlaced PNG."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter: none
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )

# ------------------------------------------------------------------ data
# Every story below was published or first reported on 3 December 2026
# (any time zone), checked against Reuters, CNN, OUP, UN News,
# JagranJosh, the Times Reading live blog and news-world.net on the day.
# Grid lines are at most 15 characters; lead lines at most 20. The
# builder asserts those limits at run time so a miscount fails loudly
# instead of drawing clipped text.
#
# (tag, category, line 1, line 2, line 3)
LEADS = [
    ("INDIA - PARLIAMENT", "politics",
     "RAJYA SABHA VOTES", "TODAY ON 850 SEATS", "+ 33% WOMEN QUOTA"),
    ("CHINA - N KOREA", "world",
     "KIM DUE HOME TODAY", "AFTER FIRST STATE", "VISIT TO BEIJING"),
    ("USA - UKRAINE", "world",
     "RUBIO WARNS: WAR", "COULD SPREAD TO", "NATO TERRITORY"),
]

STORIES = [
    ("INDIA - ARMY", "politics",
     "ARMY HQ MOVES", "TO NEW SHAURYA", "BHAWAN, DELHI"),
    ("INDIA - PARLIAMENT", "politics",
     "SPECIAL SITTING", "ENDS TODAY IN", "NEW DELHI"),
    ("KOREA - CULTURE", "culture",
     "HANJI JOINS", "UNESCO HERITAGE", "LIST IN XIAMEN"),
    ("KOREA - COURTS", "justice",
     "JUDGES WEIGH IN", "ON JUSTICE CHO", "IMPEACHMENT"),
    ("GULF - SCIENCE", "tech",
     "GULF STATES INK", "RESEARCH PACT", "IN DOHA"),
    ("COLOMBIA - CRIME", "justice",
     "CARTEL FIGURE", "JIMMY MARTINEZ", "SURRENDERS"),
    ("GREECE - SOCIETY", "society",
     "CRETE POLICE", "HOLD MINORS IN", "THEFT PROBE"),
    ("GREECE - POLITICS", "politics",
     "TOWNS TO MARCH", "ON 2027 BUDGET", "DEC 15, ATHENS"),
    ("CROATIA - JUSTICE", "justice",
     "PROBE OF ABUSE", "CLAIMS AT FOUR", "SPORTS CLUBS"),
    ("TUNISIA - TRADE", "economy",
     "DATE SALES OPEN", "IN FIVE REGIONS", "FROM TODAY"),
    ("GREECE - EU", "world",
     "REGIONS MEET IN", "BRUSSELS ON EU", "COHESION FUNDS"),
    ("SERBIA - POLITICS", "politics",
     "19 GROUPS SEEK", "OMBUDSMAN OUT", "PASALIC"),
    ("CROATIA - SPORT", "sport",
     "DINAMO BACKS", "PLAN WITH 11.8M", "EURO DEFICIT"),
    ("ROMANIA - WELFARE", "society",
     "BENEFITS MOVE", "TO BANK CARDS,", "MINISTER PLANS"),
    ("CROATIA - POLITICS", "politics",
     "SDP PICKS PM", "CANDIDATE", "HAJDAS DONCIC"),
    ("MOROCCO - SPORT", "sport",
     "HAKIMI WINS 2ND", "AFRICAN BALLON", "D'OR IN LAGOS"),
    ("CZECHIA - POLITICS", "politics",
     "ODS PLZEN PICKS", "NEW LEADER", "AFTER LOSSES"),
    ("ROMANIA - SPORT", "sport",
     "FF FINES DINAMO", "AND PETROLUL", "AFTER INCIDENTS"),
    ("MOROCCO - DEFENCE", "world",
     "US CLEARS $62M", "ARMS SALE TO", "MOROCCO"),
    ("MONTENEGRO - JUSTICE", "justice",
     "DRIVER CHARGED", "IN FATAL CRASH", "WOMAN, 21"),
    ("GEORGIA - ENERGY", "economy",
     "TANKERS LIST", "BATUMI AS PORT", "BUT NEVER DOCK"),
    ("ROMANIA - TECH", "tech",
     "TERADYNE BUYS", "ROMANIAN FIRM", "FOR IASI HUB"),
    ("ECUADOR - WEATHER", "weather",
     "RAIN FLOODS", "BABAHOYO TOWN", "HOSPITAL SHUT"),
    ("PANAMA - TRADE", "world",
     "US PANEL CALLS", "CHINA SHIP ACTS", "COERCION"),
    ("INDIA - CRIME", "justice",
     "STUDENT STABBED", "NEAR METRO STOP", "SCHOOL ROW"),
    ("ROMANIA - MARKETS", "economy",
     "BOURSE SEEKS", "32M LEI RISE", "CLEARING ARM"),
    ("PANAMA - CRIME", "justice",
     "5,787 ARRESTS", "SAN MIGUELITO", "IN 2026: POLICE"),
    ("KENYA - POLITICS", "politics",
     "RUTO PAYS 1.5BN", "TO VICTIMS", "PENDO FAMILY"),
    ("UZBEKISTAN - ECONOMY", "economy",
     "BANK TO CUT FX", "FOREIGN MONEY", "TO 20% BY 2030"),
    ("MALAYSIA - CLIMATE", "weather",
     "SARAWAK STARTS", "FLOOD PONDS", "IN BINTULU"),
    ("MALAYSIA - WELFARE", "society",
     "EPF SAVINGS MAY", "PAY HEALTH FEES", "PREMIUM REVIEW"),
    ("KAZAKHSTAN - HEALTH", "health",
     "KAZAKH TOOL", "FORECASTS RISKS", "IN PREEMIES"),
    ("NEW ZEALAND - BUSINESS", "economy",
     "IKEA: NZ$200M", "IN FIRST YEAR", "3RD STRIKE DUE"),
    ("SLOVAKIA - SOCIETY", "society",
     "7 IN 10 SLOVAKS", "TRY TO CHANGE", "THINGS: SURVEY"),
    ("NEW ZEALAND - ENERGY", "economy",
     "GAS WARNING: NZ", "FACES $2BN HIT", "10,000 JOBS"),
    ("RUSSIA - WAR", "world",
     "MOSCOW: KYIV", "WIDENS STRIKES", "ON RUSSIAN SOIL"),
    ("ESTONIA - SECURITY", "world",
     "2ND SABOTAGE", "ON ARMS FIRM", "THWARTED"),
    ("PHILIPPINES - SEA", "world",
     "MANILA DEFENDS", "SEA OPENNESS", "VS CHINA CRITIC"),
    ("SPAIN - POLITICS", "politics",
     "CALLS FOR QUICK", "PSOE CONGRESS", "BEFORE MAY VOTE"),
    ("SOUTH AFRICA - JUSTICE", "justice",
     "WARES HEARING", "DELAYED TO JAN", "19, 2027"),
    ("UAE - SPORT", "sport",
     "ABU DHABI GP", "ENDS F1 SEASON", "ON DEC 6"),
    ("TAIWAN - POLITICS", "politics",
     "YUNLIN RACE WON", "BY 173 VOTES", "RECOUNT SOUGHT"),
    ("NORWAY - HEALTH", "health",
     "OSLO HOSPITAL", "TURNS AWAY 50", "MOTHERS A WEEK"),
    ("GERMANY - POLITICS", "politics",
     "WEIDEL ATTACKS", "JEWISH COUNCIL", "OVER CDU LINKS"),
    ("ITALY - JUSTICE", "justice",
     "ARMY PROBES", "FORENSIC TEAM", "IN GARLASCO"),
    ("MEXICO - WEATHER", "weather",
     "MAN, 67, DIES", "TIJUANA FLOODS", "ONE MISSING"),
    ("MEXICO - JUSTICE", "justice",
     "70-YEAR TERM", "2025 STUDENT", "MURDER"),
    ("NETHERLANDS - RIGHTS", "society",
     "ACTIVISTS SUE", "FOR POLICE ID", "AT PROTESTS"),
]

# ---------------------------------------------------------------- layout
HEADER_H = 104
SUB_H = 28
LEAD_Y = 132
LEAD_H = 120
GRID_Y = 260
GRID_ROWS = 8
GRID_COLS = 6
GRID_GAP = 6
MARGIN = 8
FOOTER_Y = 984


def check_stories():
    """Fail loudly on a line that would not fit its tile."""
    assert len(LEADS) == 3, "three lead stories"
    assert len(STORIES) == GRID_ROWS * GRID_COLS, "48 grid stories"
    for tag, _cat, a, b, c in LEADS:
        assert len(tag) <= 40, tag
        for line in (a, b, c):
            assert len(line) <= 20, line
    for tag, _cat, a, b, c in STORIES:
        assert len(tag) <= 26, tag
        for line in (a, b, c):
            assert len(line) <= 15, line


def draw_globe(canvas, cx, cy, r):
    """A small line globe for the masthead: circle, meridians, equator."""
    canvas.circle(cx, cy, r, WHITE)
    canvas.ellipse_h(cx, cy, r, r // 3, WHITE)
    canvas.ellipse_h(cx, cy, r // 3, r, WHITE)
    canvas.hline(cx - r, cy, 2 * r, WHITE)
    canvas.fill_rect(cx - 1, cy - r, 2, 2 * r, WHITE)


def draw_header(canvas):
    canvas.fill_rect(0, 0, WIDTH, HEADER_H, NAVY)
    canvas.fill_rect(0, HEADER_H - 4, WIDTH, 4, GOLD)
    draw_globe(canvas, 952, 52, 34)
    draw_text(canvas, 24, 16, "THE WORLD IN ONE DAY", 4, WHITE)
    draw_text(canvas, 24, 62, "THURSDAY 3 DECEMBER 2026", 3, GOLD)
    canvas.fill_rect(0, HEADER_H, WIDTH, SUB_H, PAPER)
    draw_text_centred(
        canvas, WIDTH // 2, HEADER_H + 8,
        "51 STORIES - EVERY ONE PUBLISHED OR FIRST REPORTED TODAY",
        2, INK,
    )


def draw_lead(canvas, x, y, w, story):
    tag, cat, a, b, c = story
    colour = CAT[cat]
    canvas.fill_rect(x, y, w, LEAD_H, TILE_BG)
    canvas.rect(x, y, w, LEAD_H, TILE_EDGE)
    canvas.fill_rect(x, y, w, 10, colour)
    draw_text(canvas, x + 10, y + 16, tag, 2, colour)
    draw_text(canvas, x + 10, y + 40, a, 3, INK)
    draw_text(canvas, x + 10, y + 62, b, 3, INK)
    draw_text(canvas, x + 10, y + 84, c, 3, INK)


def draw_tile(canvas, x, y, w, h, story):
    tag, cat, a, b, c = story
    colour = CAT[cat]
    canvas.fill_rect(x, y, w, h, TILE_BG)
    canvas.rect(x, y, w, h, TILE_EDGE)
    canvas.fill_rect(x, y, w, 7, colour)
    draw_text(canvas, x + 6, y + 13, tag, 1, colour)
    draw_text(canvas, x + 6, y + 28, a, 2, INK, tight=True)
    draw_text(canvas, x + 6, y + 44, b, 2, INK, tight=True)
    draw_text(canvas, x + 6, y + 60, c, 2, INK, tight=True)


def draw_footer(canvas):
    canvas.fill_rect(0, FOOTER_Y, WIDTH, HEIGHT - FOOTER_Y, NAVY)
    draw_text_centred(
        canvas, WIDTH // 2, FOOTER_Y + 8,
        "SOURCES: REUTERS - CNN - OUP - UN NEWS - JAGRANJOSH - NEWS-WORLD.NET",
        2, WHITE,
    )
    draw_text_centred(
        canvas, WIDTH // 2, FOOTER_Y + 24,
        "DRAWN BY CODE - NO PHOTOGRAPHS - DATE CHECK: THURSDAY 3 DECEMBER 2026",
        1, GOLD,
    )


def build_png():
    check_stories()
    canvas = Canvas(WIDTH, HEIGHT, PAPER)

    draw_header(canvas)

    lead_w = (WIDTH - 2 * MARGIN - 2 * GRID_GAP) // 3
    for i, story in enumerate(LEADS):
        draw_lead(canvas, MARGIN + i * (lead_w + GRID_GAP), LEAD_Y, lead_w, story)

    grid_w = (WIDTH - 2 * MARGIN - (GRID_COLS - 1) * GRID_GAP) // GRID_COLS
    grid_h = (FOOTER_Y - GRID_Y - (GRID_ROWS - 1) * GRID_GAP) // GRID_ROWS
    for row in range(GRID_ROWS):
        for col in range(GRID_COLS):
            story = STORIES[row * GRID_COLS + col]
            draw_tile(
                canvas,
                MARGIN + col * (grid_w + GRID_GAP),
                GRID_Y + row * (grid_h + GRID_GAP),
                grid_w, grid_h, story,
            )

    draw_footer(canvas)
    return encode_png(WIDTH, HEIGHT, bytes(canvas.px))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = build_png()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
