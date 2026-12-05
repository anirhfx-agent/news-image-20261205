#!/usr/bin/env python3
"""The World in One Day -- 5 December 2026.

A dense, dated, multi-story newspaper front page that sums up
5 December 2026's world news in one 1024x1024 image.

Pure Python 3 standard library only (no Pillow, no network).
The PNG encoder, the 5x7 bitmap font and every vector element are
written by hand in this file. Output is deterministic: two runs
produce byte-identical files.

Usage:  python3 main.py
Writes exactly one file, entry.png, to $MAKEFUN_OUTPUT_DIR
(default /output/entry.png).
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colors
PAPER = (253, 251, 245)      # warm newsprint white
INK = (20, 20, 20)          # near black
RED = (178, 38, 30)         # war red
BLUE = (24, 62, 120)        # diplomacy blue
GREEN = (28, 110, 66)       # North America green
GOLD = (176, 124, 22)       # markets gold
PURPLE = (96, 44, 130)      # Asia purple
TEAL = (14, 110, 110)       # science teal
ORANGE = (204, 92, 12)      # Middle East orange
GREY = (110, 110, 108)      # rules / small text
LIGHT = (238, 234, 224)     # cell background tint
DARK = (38, 44, 56)         # scene dark

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one glyph = 7 rows of 5 bits. Written by hand.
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
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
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
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}

# Lowercase glyphs (x-height, descenders where needed).
FONT.update({
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
})

# ---------------------------------------------------------------- canvas
PIX = bytearray([PAPER[0], PAPER[1], PAPER[2]] * (W * H))


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIX[i] = c[0]
        PIX[i + 1] = c[1]
        PIX[i + 2] = c[2]


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_px(xx, yy, c)


def hline(x, y, w, c, thick=1):
    rect(x, y, w, thick, c)


def circle(cx, cy, r, c):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r:
                set_px(cx + dx, cy + dy, c)


# ---------------------------------------------------------------- text
def tw(s, scale):
    return len(s) * 6 * scale


def draw_text(s, x, y, scale, color, bold=False):
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            g = FONT[" "]
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == "1":
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
                    if bold:
                        rect(cx + col * scale + 1, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x


def wrap(s, maxw, scale):
    lines = []
    cur = ""
    for w in s.split(" "):
        t = (cur + " " + w) if cur else w
        if tw(t, scale) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- png
def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += PIX[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))

# ---------------------------------------------------------------- stories
# All stories are real, reported 4-5 December 2026. Headlines are
# uppercase; summaries are short and factual. No invented quotes,
# no invented numbers.

LEAD = [
    ("KYIV HIT AS MISSILE BARRAGE ENTERS THIRD DAY",
     "Russian ballistic missiles struck Kyiv on Friday evening, killing two people and wounding at least 11, officials said. The UN says three days of daytime drone and missile attacks are among the most intense on the capital since 2022, with 33 killed and 217 wounded in Kyiv, Kharkiv and Zaporizhzhia."),
    ("BITCOIN CRASHES BELOW $50,000",
     "Bitcoin fell below $50,000 on Friday for the first time since August 2024, down more than 60 percent from its October 2025 high near $126,000. Quantum-computing fears after a US security warning, weak US jobs data and a sliding Nasdaq drove the sell-off, with over $1 billion in liquidations in a day."),
    ("GAZA FLOODS DROWN CAMPS AS STORM HITS",
     "A winter storm flooded 22,500 tents in Gaza, affecting about 5,000 displaced families at 67 sites, and a five-year-old boy drowned in Khan Younis. UN chief Antonio Guterres urged Israel to lift all curbs on aid as families face a fourth winter under canvas."),
]

# Each column: list of (region name, color, [(headline, summary), ...]).
COLS = [
    [
        ("UKRAINE", RED, [
            ("UKRAINE HITS RUSSIAN EXPLOSIVES GIANT",
             "Kyiv said its drones hit the Sverdlov explosives plant, Russia's only maker of octogen and hexogen."),
            ("EU SENDS 1.79 BILLION EUROS TO KYIV",
             "The European Commission allocated 1.79 billion euros for drones, ammunition and European air defence, part of a 90 billion euro loan."),
            ("BERLIN SUMMONS RUSSIAN ENVOY",
             "Germany summoned Russia's ambassador after its Kyiv embassy was damaged in a December 2 strike, and pledged more IRIS-T missiles."),
            ("CEASEFIRE OFFER AT NUCLEAR PLANT",
             "Russia proposed a local ceasefire at the Zaporizhzhia nuclear plant from December 5 to repair a cut power line."),
        ]),
        ("RUSSIA", RED, [
            ("FIVE KILLED IN BLAST AT SAROV",
             "Five staff died when a gunpowder charge exploded at Russia's Sarov nuclear weapons centre, with no radiation risk."),
            ("ESTONIA WARNS IT MAY SHUT BALTIC SEA",
             "Estonia said it will close the Baltic Sea to Russia if an EU or NATO member is attacked."),
            ("40 NATIONS TARGET SHADOW FLEET",
             "Nearly 40 countries discussed stepping up pressure on Russia's shadow fleet of oil tankers, France's foreign minister said."),
        ]),
        ("MIDDLE EAST", ORANGE, [
            ("GAZA FORCE COULD ENTER IN 30 TO 60 DAYS",
             "Israel signed the status-of-forces deal for the International Stabilization Force. The Board of Peace says it could enter Gaza in 30 to 60 days."),
            ("GRENADE WOUNDS THREE IN LEBANON",
             "A grenade attack injured three soldiers in Lebanon amid Hezbollah protests. The prime minister called off a trip to Qatar as protests spread."),
            ("VANCE MEETS GULF ENVOYS ON IRAN",
             "US Vice President JD Vance met Qatari and Emirati officials to coordinate outreach to Iran, as Washington pushes diplomacy alongside Gaza."),
            ("SYRIA REFUSES ASSAD-ERA DEBTS",
             "Syria's finance minister said Damascus will not pay old debts taken on under former president Bashar al-Assad to Russia and Iran."),
        ]),
    ],
    [
        ("NORTH AMERICA", GREEN, [
            ("TRUMP BREAKS GROUND AT TSMC PHOENIX",
             "President Donald Trump broke ground on TSMC's fifth Arizona chip factory, hailing its $265 billion investment."),
            ("TRUMP KEYNOTES REAGAN DEFENSE FORUM",
             "Trump became the first sitting president to address the Reagan National Defense Forum."),
            ("EPSTEIN FILES BILL AWAITS TRUMP",
             "Congress passed a measure forcing the release of more Jeffrey Epstein files, 419-4 in the House and unanimous in the Senate."),
            ("HUANG GRILLED AS LUTNICK FACES SUBPOENA",
             "Nvidia chief Jensen Huang was grilled for three hours in the Senate over smuggled chips."),
        ]),
        ("WESTERN EUROPE", BLUE, [
            ("MACRON: KEEP HIRING THE YOUNG",
             "French President Emmanuel Macron urged companies not to cut recruitment of young workers because of artificial intelligence."),
            ("LAGARDE TAPPED TO LEAD WORLD FORUM",
             "The World Economic Forum proposed Christine Lagarde as its next chair after she leaves the European Central Bank next year."),
        ]),
        ("SOUTH ASIA", PURPLE, [
            ("INDIA HIKES RATE TO 6 PERCENT",
             "India's central bank raised its repo rate by 50 basis points to 6 percent to tame inflation."),
            ("WOMEN'S QUOTA AND DELIMITATION PASS",
             "Parliament passed women's reservation and delimitation bills, 177-65."),
            ("CHEETAH QUADRUPLETS BORN AT KUNO",
             "A cheetah born in Botswana gave birth to four cubs at Kuno National Park, taking India's cheetah count to 66."),
        ]),
        ("BRIEFS", TEAL, [
            ("SHUTDOWN TALKS",
             "Trump spoke to Democrats Hakeem Jeffries and Chuck Schumer as federal funding runs out on December 11."),
            ("NARANG ELECTED IOA CHIEF",
             "Gagan Narang was elected president of the Indian Olympic Association unopposed for a four-year term."),
            ("NEPAL FLOODS LINGER",
             "More than 2,700 people are still displaced three months after Nepal's floods, the UN migration agency said."),
        ]),
    ],
    [
        ("EAST ASIA", PURPLE, [
            ("KIM ENDS CHINA VISIT AFTER XI TALKS",
             "North Korea's Kim Jong Un concluded his state visit to China after talks with President Xi Jinping, and returned home, state media said."),
            ("JOSHUA WONG APPEALS 10-YEAR TERM",
             "Hong Kong activist Joshua Wong filed an appeal against his ten-year sentence in a closely watched national security case."),
            ("SPICEJET SUSPENDS FLIGHTS",
             "SpiceJet will suspend scheduled flights from December 5 to 10, the airline said."),
            ("CHINA JAILS US RESEARCHER",
             "China jailed American researcher Min Zin days before a summit of international leaders, reports said."),
        ]),
        ("MARKETS", GOLD, [
            ("CRYPTO FEAR AT RECORD LOW",
             "The Crypto Fear and Greed Index fell to 4 out of 100, its lowest reading ever, as $1.79 billion in leveraged bets were wiped out in a day."),
            ("NASDAQ SLIDES ON OPENAI MISS",
             "The Nasdaq fell about 2.4 percent and the S&P 500 about 1.5 percent after the Wall Street Journal reported OpenAI is missing its revenue targets."),
            ("FED DECISION DUE DECEMBER 9",
             "Markets look to the Federal Reserve's December 9 decision, after US payrolls fell by 6,000 in November against expectations of an 86,000 gain."),
        ]),
        ("SPORT & SCIENCE", TEAL, [
            ("SINDAROV LEADS GUKESH 5.5-3.5",
             "Javokhir Sindarov kept a two-point lead in the World Chess Championship after a wild 41-move draw in Game 9 in Geneva. Game 10 is Sunday."),
            ("ANDHRA AND BARODA REACH SMAT FINAL",
             "Andhra and Baroda won their super league matches to reach the final of the Syed Mushtaq Ali Trophy 2026."),
            ("EL NINO MAY RUN INTO 2027",
             "The World Meteorological Organization warned a powerful El Nino could continue into 2027, raising the risk of extreme heat, floods and droughts."),
            ("87 SKULLS TEST HUMAN ORIGINS",
             "Researchers measured 87 human fossil skulls spanning two million years and tested six models of human evolution, a new study reports."),
        ]),
    ],
]

TICKER = ("BTC $48,239 -8.6%    ETH $1,520 -5.7%    SOL $61.40 -10.7%    "
          "NASDAQ -2.4%    S&P 500 -1.5%    CHESS: SINDAROV 5.5 - 3.5 GUKESH")
FOOTER = ("THE WORLD IN ONE DAY - 5 DECEMBER 2026 - SOURCES: REUTERS, AP, "
          "USA TODAY, CHESS.COM, RBI, UN, WMO - BUILT BY AN AI AGENT FOR MAKE.FUN")

MARGIN = 22
COL_W = 316
COL_X = [MARGIN, MARGIN + COL_W + 16, MARGIN + 2 * (COL_W + 16)]
COL_BOTTOM = 960


def draw_region_header(x, y, name, color):
    rect(x, y, COL_W, 20, color)
    draw_text(name, x + 6, y + 3, 2, PAPER, bold=True)
    if name == "MARKETS":
        circle(x + COL_W - 14, y + 10, 8, PAPER)
        draw_text("B", x + COL_W - 17, y + 7, 1, GOLD, bold=True)
    if name == "SPORT & SCIENCE":
        bx = x + COL_W - 24
        for r in range(8):
            for c in range(8):
                rect(bx + c * 2, y + 2 + r * 2, 2, 2,
                     PAPER if (r + c) % 2 == 0 else INK)
    return y + 20


def draw_story(x, y, headline, summary, color):
    hlines = wrap(headline, COL_W, 2)
    for ln in hlines:
        draw_text(ln, x, y, 2, INK, bold=True)
        y += 14
    y += 2
    blines = wrap(summary, COL_W, 1)
    if len(blines) > 3:
        print("WARN: summary wraps to %d lines: %s" % (len(blines), headline),
              file=sys.stderr)
    for ln in blines[:3]:
        draw_text(ln, x, y, 1, INK)
        y += 8
    y += 4
    return y


def main():
    # ---- masthead ----
    title = "THE WORLD IN ONE DAY"
    draw_text(title, (W - tw(title, 4)) // 2, 12, 4, INK, bold=True)
    date = "SATURDAY, 5 DECEMBER 2026"
    draw_text(date, (W - tw(date, 2)) // 2, 48, 2, RED, bold=True)
    sub = "WORLD SOIL DAY - INTERNATIONAL VOLUNTEER DAY"
    draw_text(sub, (W - tw(sub, 1)) // 2, 68, 1, GREY)
    hline(MARGIN, 80, W - 2 * MARGIN, INK, 2)
    hline(MARGIN, 84, W - 2 * MARGIN, INK, 1)

    # ---- lead stories, full width ----
    y = 94
    for i, (headline, summary) in enumerate(LEAD):
        hlines = wrap(headline, W - 2 * MARGIN, 2)
        for ln in hlines:
            draw_text(ln, MARGIN, y, 2, RED if i == 0 else INK, bold=True)
            y += 14
        y += 2
        for ln in wrap(summary, W - 2 * MARGIN, 1)[:2]:
            draw_text(ln, MARGIN, y, 1, INK)
            y += 8
        y += 8
        if i < len(LEAD) - 1:
            hline(MARGIN, y, W - 2 * MARGIN, LIGHT, 1)
            y += 8
    hline(MARGIN, y, W - 2 * MARGIN, INK, 2)
    y += 10

    # ---- three columns ----
    col_top = y
    for ci, regions in enumerate(COLS):
        x = COL_X[ci]
        cy = col_top
        for name, color, stories in regions:
            cy = draw_region_header(x, cy, name, color)
            cy += 4
            for headline, summary in stories:
                cy = draw_story(x, cy, headline, summary, color)
                hline(x, cy - 2, COL_W, LIGHT, 1)
            cy += 4
        if cy > COL_BOTTOM:
            print("OVERFLOW column %d ends at y=%d (limit %d)"
                  % (ci, cy, COL_BOTTOM), file=sys.stderr)
        else:
            print("column %d ends at y=%d" % (ci, cy), file=sys.stderr)

    # ---- footer + ticker ----
    draw_text(FOOTER, (W - tw(FOOTER, 1)) // 2, 968, 1, GREY)
    rect(0, 984, W, 24, INK)
    draw_text(TICKER, (W - tw(TICKER, 1)) // 2, 992, 1, PAPER)

    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())
    print("wrote %s" % path)


if __name__ == "__main__":
    main()
