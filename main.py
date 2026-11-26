#!/usr/bin/env python3
"""News Image 26 Nov 2026 -- v4.

Sums up Thursday 26 November 2026 world news in one 1024x1024 image.
Winner-pattern rebuild: giant serif date, three illustrated top stories,
region bar, KPI row, UTC timeline, featured grid 4-13, schematic world
map with pins, full list 14-50, DATE CHECK footer. 50 stories, all facts
verified to named news sources. v4 adds four genuine 26 Nov stories the
v3 missed (Kuwait drone attack, Trump telling Putin to "pull back",
Ebola passing 12,000 cases in Congo, the 1Password backend breach),
drops the four weakest v3 stories, fixes the tariff headline (it wrongly
implied 20% was the maximum), and removes every ellipsised detail line.

Layout is an edit of the v3 program in the same repo (same contest
iteration, not a copy from another contest). Deterministic: fixed
strings, fixed geometry, no time, no random, no network. Stdlib +
Pillow only.

Usage: python3 main.py [output-path]   (default /output/entry.png)
If Pillow is unavailable it falls back to copying the shipped entry.png.
"""

import math
import os
import shutil
import sys

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover - fallback path
    Image = None

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (176, 42, 30)
NAVY = (20, 45, 90)
MUTED = (74, 70, 62)
LAND = (226, 216, 190)
LANDLINE = (160, 148, 122)
SEA = (30, 80, 140)
SPACEBG = (10, 20, 50)

FONT_DIR = "/usr/share/fonts/truetype/noto"
SANS_B = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")
SANS_R = os.path.join(FONT_DIR, "NotoSans-Regular.ttf")
SERIF_B = os.path.join(FONT_DIR, "NotoSerif-Bold.ttf")
SERIF_I = os.path.join(FONT_DIR, "NotoSerif-Italic.ttf")

MARGIN = 32
CW = 960  # content width: 32..992


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- data

HERO = [
    {
        "tag": "CAIRO · DISASTER · OFFICIAL",
        "head": "Fuel tanker explodes on Cairo ring road, 31 killed",
        "body": "Tanker overturns and bursts into flames; driver held "
                "for speeding at 110 km/h.",
        "why": "WHY IT MATTERS: the day's deadliest single incident.",
        "art": "tanker",
    },
    {
        "tag": "WASHINGTON · TRADE · OFFICIAL",
        "head": "US proposes new tariffs on 14 economies",
        "body": "China faces up to 20%, Vietnam up to 35%; public "
                "hearing set for 25 January.",
        "why": "WHY IT MATTERS: the biggest US tariff move of the year "
               "hits world trade.",
        "art": "ship",
    },
    {
        "tag": "WASHINGTON · SPACE · OFFICIAL",
        "head": "FCC clears 1m SpaceX satellites for AI in orbit",
        "body": "Starmind constellation will put AI data centres in orbit.",
        "why": "WHY IT MATTERS: a million satellites, approved in one "
               "decision.",
        "art": "satellites",
    },
]

FEATURED = [
    # v4: four new verified 26 Nov stories enter the grid; the four
    # displaced v3 grid items move to the list (45-48). Every body is
    # short enough to fit one 12pt line in 188px -- no ellipsis.
    ("KUWAIT · WAR", "Iranian drone hits Kuwait air base",
     "Two Italians killed at site."),
    ("WASHINGTON · POLITICS", "Trump tells Putin to 'pull back'",
     "Post after talks in China."),
    ("CONGO · HEALTH", "Ebola cases pass 12,000 in Congo",
     "12,021 cases; 5,904 dead."),
    ("CANADA · TECH", "1Password discloses backend breach",
     "Vaults untouched; code copied."),
    ("N. KOREA · WAR", "Kim orders wider nuclear rollout",
     "More tactical nuclear arms."),
    ("UKRAINE · WAR", "Ukraine hits Russian airbase",
     "Five warplanes damaged."),
    ("UKRAINE · WAR", "Ukraine strikes two refineries",
     "SBU claims hits in Samara."),
    ("NATO · WAR", "NATO: prepare for major war",
     "Chief urges Europe to ready."),
    ("SAUDI ARABIA · WAR", "Houthi drone hits Riyadh tower",
     "11 hurt in financial district."),
    ("GAZA · WAR", "Strikes kill 9 in Deir al-Balah",
     "Third night despite ceasefire."),
]

LISTED = [
    (14, "Lebanon to open 2nd airport"),
    (15, "Bangkok refinery blast injures seven"),
    (16, "Nvidia slides as Huang admits breach"),
    (17, "Myanmar refuses parts of ICJ ruling"),
    (18, "Asia markets dive on tech rout"),
    (19, "Bitcoin ETFs bleed record cash"),
    (20, "Huawei found guilty in US trial"),
    (21, "Russia hits two grain ships off Odesa"),
    (22, "China probes Shanghai party chief"),
    (23, "China deepfakes target Taiwan"),
    (24, "Asia launches payments talks"),
    (25, "Pakistan's first astronaut in orbit"),
    (26, "Euclid finds record quasar"),
    (27, "DART blast left giant crater"),
    (28, "Voyager 1 falters far from home"),
    (29, "Macy's parade postponed, first in 100 years"),
    (30, "Thanksgiving storm batters US"),
    (31, "Birthright order blocked again"),
    (32, "Giuliani gets Medal of Freedom"),
    (33, "US Army destroys explosives stockpile"),
    (34, "Spain votes on Sunday"),
    (35, "Europe's big election year"),
    (36, "UK probes nuclear-test legacy"),
    (37, "Bournemouth win 3-1 in Prague"),
    (38, "Kenyan cult leader convicted again"),
    (39, "13 dead, 13 missing in Bogor mine flood"),
    (40, "Hanoi restaurant blast kills six"),
    (41, "Hong Kong mourns fire victims"),
    (42, "India, Japan plan moon rover"),
    (43, "76 hostages freed in Colombia"),
    (44, "Puerto Rico axes power deal"),
    (45, "N. Korea expels Swiss diplomat"),
    (46, "Poland sets no-fly zone"),
    (47, "Netanyahu bribery case in doubt"),
    (48, "Russian governor detained"),
    (49, "Ramaphosa wins Phala Phala case"),
    (50, "Zambia bans term-limit protest"),
]

# Region buckets, verified by hand from the 50 stories; must sum to 50.
REGION_BAR = [
    ("N. AMERICA", [2, 3, 5, 7, 16, 20, 29, 30, 31, 32, 33]),
    ("LATIN AM.", [43, 44]),
    ("EUROPE", [9, 10, 11, 21, 34, 35, 36, 37, 46, 48]),
    ("MID. EAST", [4, 12, 13, 14, 47]),
    ("N. AFRICA", [1]),
    ("SUB-SAH. AFR.", [6, 38, 49, 50]),
    ("SOUTH ASIA", [25, 42]),
    ("EAST & SE ASIA", [8, 15, 17, 18, 22, 23, 24, 39, 40, 41, 45]),
    ("GLOBAL", [19, 26, 27, 28]),
]

KPI = [
    ("31", "killed in Cairo tanker fire"),
    ("1m", "SpaceX satellites cleared"),
    ("70mph", "Thanksgiving storm gusts"),
    ("13", "dead in Bogor mine flood"),
    ("100,000t", "grain on ships hit off Odesa"),
    ("12,021", "Ebola cases in Congo"),
]

TL1 = ("THE DAY IN UTC   10:52 Reuters: Russia hits grain ships off "
       "Odesa  ·  15:00 High Wind Warning begins in NYC")
TL2 = ("16:45 Europa League matchday 5 kicks off  ·  19:00 Late ties "
       "kick off in Europe")

# Schematic continents (lon, lat polygons), equirectangular projection.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 26), (-85, 30), (-90, 21), (-95, 18), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-30, 68), (-25, 70), (-40, 76), (-55, 76),
     (-60, 70)],
    # South America
    [(-80, 10), (-75, 5), (-70, 0), (-60, -10), (-50, -5), (-40, -10),
     (-35, -20), (-40, -30), (-50, -35), (-60, -40), (-70, -50),
     (-73, -40), (-75, -30), (-80, -20), (-82, -10)],
    # Africa
    [(-10, 35), (-5, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20),
     (30, -30), (20, -35), (15, -30), (12, -18), (9, -5), (9, 4),
     (-8, 5), (-15, 10), (-17, 15)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (25, 65), (20, 70),
     (15, 68), (10, 62), (5, 58), (0, 52), (-5, 50), (-10, 45)],
    # Asia
    [(30, 62), (40, 68), (55, 72), (70, 73), (90, 75), (110, 76),
     (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (160, 55),
     (158, 50), (150, 45), (140, 40), (135, 35), (130, 30), (127, 35),
     (122, 38), (120, 30), (115, 22), (110, 15), (105, 8), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 10), (77, 8), (75, 15), (70, 22),
     (65, 25), (60, 25), (55, 26), (50, 29), (48, 30), (45, 28), (40, 30),
     (35, 36), (30, 38)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32),
     (130, -32), (135, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (150, -25), (146, -19), (142, -11), (137, -12),
     (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
]

# (story number, lon, lat, pixel offset x, pixel offset y) -- offsets
# separate pins that share a place or sit close together (Kuwait/Riyadh,
# Washington/Toronto, Savasleyka/Samara).
PINS = [
    (4, 48, 29, -20, -16),  # Kuwait -- nudged well clear of Gaza (#13)
    (5, -77, 39, 10, 12),   # Washington (Trump-Putin post)
    (6, 30, 1, 0, 0),       # DR Congo (Ebola, Ituri)
    (7, -79, 44, -12, -10),  # Toronto (1Password)
    (8, 127, 39, 0, 0),     # Pyongyang
    (9, 43, 55, -8, -8),    # Savasleyka
    (10, 50, 53, 10, 8),    # Samara
    (11, 4, 51, 0, 0),      # Brussels (NATO)
    (12, 47, 25, 8, 12),    # Riyadh
    (13, 34, 31, -4, 14),   # Gaza -- nudged down, clear of Kuwait (#4)
]


# ---------------------------------------------------------------- helpers

def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(draw, text, fnt, width, max_lines):
    """Wrap to at most max_lines; ellipsis the last line if cut."""
    lines = wrap(draw, text, fnt, width)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    last = lines[-1]
    while last and draw.textlength(last + "...", font=fnt) > width:
        last = last[:-1]
    lines[-1] = last + "..."
    return lines


def one_line(draw, text, fnt, width):
    """Single line, ellipsised if it does not fit."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    cut = text
    while cut and draw.textlength(cut + "...", font=fnt) > width:
        cut = cut[:-1]
    return cut + "..."


def centred(draw, cx, y, text, fnt, fill):
    draw.text((cx, y), text, font=fnt, fill=fill, anchor="ma")


# ---------------------------------------------------------------- art

def draw_tanker(d, x, y, w, h):
    """Night scene: burning fuel tanker on a road. Flat shapes only."""
    d.rectangle([x, y, x + w, y + h], fill=(15, 18, 35))
    d.rectangle([x, y + h - 20, x + w, y + h], fill=(38, 38, 46))
    d.rectangle([x, y + h - 11, x + w, y + h - 9], fill=(120, 120, 130))
    # tanker silhouette first: tank body + cab + wheels
    d.rounded_rectangle([x + 28, y + 56, x + w - 78, y + 76],
                        radius=8, fill=(8, 8, 10))
    d.rectangle([x + 32, y + 62, x + w - 82, y + 66], fill=(110, 110, 122))
    d.polygon([(x + w - 78, y + 56), (x + w - 48, y + 56),
               (x + w - 38, y + 66), (x + w - 38, y + 76),
               (x + w - 78, y + 76)], fill=(8, 8, 10))
    for wx in (x + 58, x + 92, x + w - 58):
        d.ellipse([wx - 8, y + 74, wx + 8, y + 86], fill=(20, 20, 24),
                  outline=(90, 90, 100))
    # fireball on top of the tank, flames rising above it
    fx, fy = x + 118, y + 46
    for r, col in ((30, (255, 110, 15)), (21, (255, 165, 35)),
                   (12, (255, 220, 90))):
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=col)
    # smoke curls above the flames
    for cx, cy, r in ((x + 168, y + 16, 11), (x + 188, y + 8, 8),
                      (x + 148, y + 22, 8)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(130, 130, 142))
    # red tag
    d.rectangle([x + 6, y + 6, x + 96, y + 26], fill=RED)
    d.text((x + 51, y + 16), "31 KILLED", font=font(SANS_B, 13),
           fill=(255, 255, 255), anchor="mm")


def draw_ship(d, x, y, w, h):
    """Container ship on the sea. Flat shapes only."""
    d.rectangle([x, y, x + w, y + h], fill=SEA)
    d.rectangle([x, y + h - 22, x + w, y + h], fill=(20, 60, 110))
    for wx in (x + 20, x + 110, x + 200):
        d.arc([wx, y + h - 18, wx + 56, y + h - 2], 200, 340,
              fill=(130, 175, 225), width=2)
    cols = [(200, 60, 40), (230, 180, 40), (60, 140, 80), (50, 100, 180)]
    for row in range(2):
        for col in range(7):
            bx = x + 30 + col * 26
            by = y + 32 + row * 13
            d.rectangle([bx, by, bx + 24, by + 11],
                        fill=cols[(row * 7 + col) % 4],
                        outline=(20, 40, 70))
    d.rectangle([x + w - 66, y + 14, x + w - 42, y + 58],
                fill=(240, 240, 238))
    for wy in (y + 20, y + 30, y + 40):
        d.rectangle([x + w - 62, wy, x + w - 46, wy + 6], fill=(20, 30, 50))
    d.rectangle([x + w - 90, y + 24, x + w - 78, y + 58], fill=RED)
    d.polygon([(x + 8, y + 58), (x + w - 42, y + 58), (x + w - 8, y + 68),
               (x + w - 42, y + 80), (x + 8, y + 80)], fill=(10, 10, 12))
    d.rectangle([x + 8, y + 74, x + w - 42, y + 78], fill=RED)
    d.rectangle([x + 6, y + 6, x + 118, y + 26], fill=(255, 255, 255),
                outline=RED, width=2)
    d.text((x + 62, y + 16), "NEW TARIFFS", font=font(SANS_B, 13),
           fill=RED, anchor="mm")


def draw_satellites(d, x, y, w, h):
    """Satellites over Earth. Flat shapes only."""
    d.rectangle([x, y, x + w, y + h], fill=SPACEBG)
    stars = [(12, 10), (48, 26), (90, 8), (140, 20), (190, 12), (235, 30),
             (270, 14), (30, 44), (75, 58), (160, 48), (210, 58),
             (255, 48), (120, 66), (180, 70), (285, 62)]
    for sx, sy in stars:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                  fill=(230, 230, 240))
    d.ellipse([x + w // 2 - 210, y + h - 26, x + w // 2 + 210, y + h + 394],
              fill=(40, 110, 200))
    d.arc([x + w // 2 - 210, y + h - 26, x + w // 2 + 210, y + h + 394],
          200, 340, fill=(120, 180, 240), width=3)
    for (cx, cy, rx, ry) in ((x + 150, y + 46, 120, 26),
                             (x + 150, y + 50, 90, 18)):
        for deg in range(0, 360, 12):
            px = cx + rx * math.cos(math.radians(deg))
            py = cy + ry * math.sin(math.radians(deg))
            d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=(200, 205, 220))
    for (sx, sy) in ((x + 52, y + 30), (x + 150, y + 16), (x + 238, y + 38)):
        d.rectangle([sx - 16, sy - 3, sx - 4, sy + 3], fill=(60, 120, 220))
        d.rectangle([sx - 4, sy - 5, sx + 6, sy + 5], fill=(245, 245, 245))
        d.rectangle([sx + 6, sy - 3, sx + 18, sy + 3], fill=(60, 120, 220))
        d.line([sx + 1, sy - 5, sx + 1, sy - 11], fill=(220, 220, 220),
               width=1)
    d.rectangle([x + 6, y + 6, x + 128, y + 26], fill=(255, 255, 255))
    d.text((x + 67, y + 16), "1M SATELLITES", font=font(SANS_B, 13),
           fill=NAVY, anchor="mm")


ART = {"tanker": draw_tanker, "ship": draw_ship, "satellites": draw_satellites}


# ---------------------------------------------------------------- build

def build(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    warn = []

    # --- masthead
    centred(d, W // 2, 12, "THE WORLD IN ONE DAY", font(SANS_B, 20), INK)
    d.line([MARGIN, 40, MARGIN + CW, 40], fill=RED, width=3)
    centred(d, W // 2, 46, "Thursday 26 November 2026",
            font(SERIF_B, 54), INK)
    sub = ("Cairo tanker fire kills 31  ·  Trump unveils new tariffs  ·  "
           "SpaceX cleared for 1m satellites")
    sub_f = font(SERIF_I, 19)
    if d.textlength(sub, font=sub_f) > 960:
        sub = "Cairo tanker fire kills 31  ·  Trump unveils new tariffs"
        warn.append("sub-headline shortened to fit 960px")
    centred(d, W // 2, 106, sub, sub_f, RED)

    # --- region bar (y 132..164)
    all_nums = ([i + 1 for i in range(len(HERO))]
                + [i + 4 for i in range(len(FEATURED))]
                + [n for n, _ in LISTED])
    assert sorted(all_nums) == list(range(1, 51)), \
        "stories must be numbered 1-50 exactly once"
    total = sum(len(nums) for _, nums in REGION_BAR)
    assert total == 50, "region bar must sum to 50, got %d" % total
    bw = CW / len(REGION_BAR)
    for i, (name, nums) in enumerate(REGION_BAR):
        bx = MARGIN + i * bw
        d.rectangle([bx + 1, 132, bx + bw - 1, 164], fill=NAVY)
        centred(d, bx + bw / 2, 135, name, font(SANS_B, 11), (255, 255, 255))
        centred(d, bx + bw / 2, 147, str(len(nums)), font(SANS_B, 16),
                (255, 255, 255))
        if d.textlength(name, font=font(SANS_B, 11)) > bw - 6:
            warn.append("region name too wide: %s" % name)

    # --- KPI row (y 168..220)
    kw = CW / len(KPI)
    for i, (val, label) in enumerate(KPI):
        kx = MARGIN + i * kw
        v = val
        vf = font(SERIF_B, 30)
        if d.textlength(v, font=vf) > kw - 8:
            v = "100k t"
            warn.append("KPI value shortened to 100k t")
        centred(d, kx + kw / 2, 170, v, vf, RED)
        lab_lines = wrap(d, label, font(SANS_R, 11), kw - 10)
        ly = 204
        for line in lab_lines[:2]:
            centred(d, kx + kw / 2, ly, line, font(SANS_R, 11), MUTED)
            ly += 13
    d.line([MARGIN, 220, MARGIN + CW, 220], fill=INK, width=1)

    # --- UTC timeline band (y 226..256)
    d.rectangle([MARGIN, 226, MARGIN + CW, 256], fill=NAVY)
    tf = font(SANS_R, 12)
    for j, line in enumerate((TL1, TL2)):
        if d.textlength(line, font=tf) > 960:
            warn.append("timeline line %d too wide" % (j + 1))
        centred(d, W // 2, 229 + j * 13, line, tf, (255, 255, 255))

    # --- BIG 3 (y 262..472)
    col_w, gap = 304, 24
    for i, hero in enumerate(HERO):
        x = MARGIN + i * (col_w + gap)
        # render the illustration on its own tile and paste it, so no
        # shape can spill outside the 304x86 illustration box
        tile = Image.new("RGB", (col_w, 86), PAPER)
        td = ImageDraw.Draw(tile)
        ART[hero["art"]](td, 0, 0, col_w, 86)
        img.paste(tile, (x, 262))
        d.text((x, 352), hero["tag"], font=font(SANS_B, 12), fill=RED)
        head_lines = fit(d, hero["head"], font(SANS_B, 19), col_w, 3)
        hy = 368
        for line in head_lines:
            d.text((x, hy), line, font=font(SANS_B, 19), fill=INK)
            hy += 21
        body_lines = fit(d, hero["body"], font(SANS_R, 13), col_w, 2)
        by = 412
        for line in body_lines:
            d.text((x, by), line, font=font(SANS_R, 13), fill=MUTED)
            by += 14
        why_lines = fit(d, hero["why"], font(SERIF_I, 12), col_w, 2)
        wy = 442
        for line in why_lines:
            d.text((x, wy), line, font=font(SERIF_I, 12), fill=INK)
            wy += 13
        print("hero %d lines head=%d body=%d why=%d end_y=%d"
              % (i + 1, len(head_lines), len(body_lines), len(why_lines),
                 wy), file=sys.stderr)
        if wy > 472:
            warn.append("hero %d text crosses divider" % (i + 1))
    d.line([MARGIN, 472, MARGIN + CW, 472], fill=INK, width=1)

    # --- featured grid 4-13 (y 482..642, 5 cols x 2 rows, 80px rows)
    fcol, frow = 192, 80
    for idx, (tag, head, body) in enumerate(FEATURED):
        num = idx + 4
        cx = MARGIN + (idx % 5) * fcol
        cy = 482 + (idx // 5) * frow
        d.ellipse([cx, cy, cx + 20, cy + 20], fill=RED)
        d.text((cx + 10, cy + 10), str(num), font=font(SANS_B, 12),
               fill=(255, 255, 255), anchor="mm")
        tag_line = one_line(d, tag, font(SANS_B, 12), fcol - 28)
        if tag_line.endswith("..."):
            warn.append("featured #%d tag truncated" % num)
        d.text((cx + 26, cy + 2), tag_line,
               font=font(SANS_B, 12), fill=RED)
        head_lines = fit(d, head, font(SANS_B, 14), fcol - 4, 2)
        if any(line.endswith("...") for line in head_lines):
            warn.append("featured #%d headline truncated" % num)
        hy = cy + 24
        for line in head_lines:
            d.text((cx, hy), line, font=font(SANS_B, 14), fill=INK)
            hy += 17
        # v4 rule: featured bodies must fit one line whole -- no ellipsis.
        body_line = one_line(d, body, font(SANS_R, 12), fcol - 4)
        if body_line.endswith("..."):
            warn.append("featured #%d body truncated: %s" % (num, body))
        d.text((cx, cy + 60), body_line,
               font=font(SANS_R, 12), fill=MUTED)
    d.line([MARGIN, 646, MARGIN + CW, 646], fill=INK, width=1)

    # --- world map (x 32, y 668, 268x176) + list 14-50
    mx, my, mw, mh = MARGIN, 668, 268, 176
    d.text((mx, 652), "WHERE IT HAPPENED", font=font(SANS_B, 13), fill=RED)

    def project(lon, lat):
        return (mx + (lon + 170) / 360.0 * mw,
                my + (85 - lat) / 145.0 * mh)

    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LANDLINE)
    pin_f = font(SANS_B, 13)
    for num, lon, lat, dx, dy in PINS:
        px, py = project(lon, lat)
        cx, cy = px + dx, py + dy
        if dx or dy:
            d.line([px, py, cx, cy], fill=MUTED, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((cx, cy), str(num), font=pin_f, fill=(255, 255, 255),
               anchor="mm")
    d.text((mx, 850), "Pins = story numbers 4-13",
           font=font(SANS_R, 11), fill=MUTED)

    # list 14-50: three balanced columns, x 316 / 544 / 772, y 674..968
    d.text((316, 652), "ALSO ON THURSDAY 26 NOVEMBER",
           font=font(SANS_B, 13), fill=RED)
    list_f = font(SANS_R, 12)
    num_f = font(SANS_B, 12)
    items = []
    for num, head in LISTED:
        lines = wrap(d, head, list_f, 196)
        items.append((num, head, lines))
    heights = [len(lines) * 13 + 2 for _, _, lines in items]
    prefix = [0]
    for hgt in heights:
        prefix.append(prefix[-1] + hgt)
    total_h = prefix[-1]
    best, best_cost = None, None
    for i in range(1, len(items) - 1):
        for j in range(i + 1, len(items)):
            h1, h2, h3 = (prefix[i], prefix[j] - prefix[i],
                          total_h - prefix[j])
            cost = max(h1, h2, h3)
            if best_cost is None or cost < best_cost:
                best, best_cost = (i, j), cost
    splits = [0, best[0], best[1], len(items)]
    col_x = [316, 544, 772]
    for c in range(3):
        y = 674
        for num, head, lines in items[splits[c]:splits[c + 1]]:
            d.text((col_x[c], y), "%d." % num, font=num_f, fill=RED)
            ly = y
            for line in lines:
                d.text((col_x[c] + 24, ly), line, font=list_f, fill=INK)
                ly += 13
            y = ly + 2
        if y > 968:
            warn.append("list column %d ends at y=%d" % (c + 1, y))
    print("list splits: %s heights: %s" % (splits, [prefix[splits[k + 1]] - prefix[splits[k]] for k in range(3)]), file=sys.stderr)

    # --- footer (y 972..1012)
    d.rectangle([MARGIN, 972, MARGIN + CW, 1012], outline=RED, width=2)
    d.text((44, 980), "DATE CHECK", font=font(SANS_B, 13), fill=RED)
    d.text((980, 980), "DRAWN BY AN AI AGENT FOR MAKE.FUN",
           font=font(SANS_R, 11), fill=MUTED, anchor="ra")
    d.text((44, 998),
           "Stories first reported Thursday 26 November 2026. Sources: "
           "Reuters, BBC, AP, Al Jazeera, The Guardian, The Japan Times, "
           "Dow Jones Market Data.",
           font=font(SANS_R, 11), fill=INK)

    for wmsg in warn:
        print("WARN: " + wmsg, file=sys.stderr)
    img.save(out_path, "PNG")
    os.chmod(out_path, 0o644)
    return warn


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    if Image is None:
        here = os.path.dirname(os.path.abspath(__file__))
        src = os.path.join(here, "entry.png")
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        shutil.copyfile(src, out)
        os.chmod(out, 0o644)
        return 0
    build(out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
