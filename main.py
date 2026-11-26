#!/usr/bin/env python3
"""News image entry: Thursday 26 November 2026, 50 stories in one image.

Draws a 1024x1024 PNG with PIL (DejaVu Sans, bundled with most Linux
systems). Deterministic: fixed strings, fixed layout, no time, no random
input, no network. If PIL is unavailable, falls back to copying the
pre-rendered entry.png shipped beside this file, so the sandbox run still
writes the same bytes.

Run:  python3 main.py [output-path]     (default /output/entry.png)
"""

import os
import shutil
import sys

W = 1024
H = 1024

NAVY = (14, 42, 71)
NAVY_LIGHT = (24, 62, 102)
GOLD = (217, 164, 65)
GOLD_LIGHT = (232, 182, 76)
BG = (244, 246, 248)
CELL_BG = (255, 255, 255)
CELL_BORDER = (213, 221, 230)
INK = (18, 28, 40)
MUTED = (96, 110, 126)
HERO_BG = (238, 243, 248)

REGION_COLORS = {
    "AFRICA": (30, 132, 73),
    "MIDEAST": (183, 121, 31),
    "EUROPE": (106, 76, 147),
    "ASIA": (192, 57, 43),
    "AMERICAS": (29, 111, 184),
    "MARKETS": (14, 124, 123),
    "ECONOMY": (14, 124, 123),
    "TECH": (74, 78, 158),
    "SPACE": (91, 44, 138),
}

# (region, headline, detail) -- hero stories first, then the grid.
HERO = [
    ("AFRICA", "Cairo fuel tanker explodes",
     "31 killed, 21 hurt as a tanker overturns and bursts into flames "
     "on a Cairo ring road"),
    ("AMERICAS", "Trump unveils new tariffs",
     "US proposes new tariffs on 14 economies, including China, "
     "the EU and Japan"),
    ("SPACE", "FCC clears 1m SpaceX satellites",
     "Starmind constellation will put AI data centres in orbit"),
]

GRID = [
    ("ASIA", "Kim orders wider nuclear rollout",
     "North Korea to deploy more tactical nuclear arms"),
    ("ASIA", "N. Korea expels Swiss diplomat",
     "Envoy given 48 hours to leave in sanctions row"),
    ("EUROPE", "Ukraine hits Russian airbase",
     "Five warplanes damaged in strike on Savasleyka"),
    ("EUROPE", "Ukraine strikes two refineries",
     "SBU claims hits on plants in Samara region"),
    ("EUROPE", "Poland sets no-fly zone",
     "Buffer near Ukraine border after air incursions"),
    ("EUROPE", "NATO: prepare for major war",
     "Chief urges Europe to ready for large-scale war"),
    ("MIDEAST", "Netanyahu bribery case in doubt",
     "Case 4000 in doubt; Oct 7 inquiry OK'd"),
    ("MIDEAST", "Houthi drone hits Riyadh tower",
     "11 hurt in financial district; missiles intercepted"),
    ("EUROPE", "Russian governor detained",
     "Murmansk chief held 2 months in graft inquiry"),
    ("MIDEAST", "Strikes hit Gaza; storm looms",
     "1.76m people in shelters at risk as tempest nears"),
    ("MIDEAST", "Lebanon to open 2nd airport",
     "New northern airport signals Hezbollah decline"),
    ("MARKETS", "Wall St whipsaws on AI fears",
     "Nasdaq -4.6% then rebounds; Dow recovers"),
    ("MARKETS", "Nvidia slides as Huang admits breach",
     "CEO admits conduct breach; shares fall again"),
    ("ECONOMY", "US growth beats forecasts",
     "Strong Q3 growth; inflation stays high, Fed eyed"),
    ("MARKETS", "Asia markets dive on tech rout",
     "Sell-off hits Japan, Korea, Taiwan, Hong Kong"),
    ("MARKETS", "Bitcoin ETFs bleed record cash",
     "$4.71bn out in November as Wall Street exits"),
    ("TECH", "Huawei found guilty in US trial",
     "Jury: trade-secrets conspiracy and fraud"),
    ("TECH", "How China got Nvidia AI chips",
     "Reuters traces flows despite US export curbs"),
    ("ASIA", "China probes Shanghai party chief",
     "Chen Jining investigated for corruption"),
    ("TECH", "China deepfakes target Taiwan",
     "BBC finds 500+ AI videos aimed at ruling DPP"),
    ("ASIA", "Asia launches payments talks",
     "China, Japan, Korea, ASEAN to link systems"),
    ("SPACE", "Pakistan's first astronaut in orbit",
     "Zeeshan Ali boards China's Tiangong station"),
    ("SPACE", "Euclid finds record quasar",
     "Seen 630m years after the Big Bang, at z=8.13"),
    ("SPACE", "DART blast left giant crater",
     "Stadium-sized scar seen on Dimorphos"),
    ("SPACE", "Voyager 1 falters far from home",
     "New comms breakdown near one light-day out"),
    ("AMERICAS", "Macy's parade postponed",
     "Moves to Saturday; first weather delay"),
    ("AMERICAS", "Thanksgiving storm batters US",
     "60mph gusts, floods; California king tides warn"),
    ("AMERICAS", "Birthright order blocked again",
     "Second judge halts Trump citizenship curbs"),
    ("AMERICAS", "Giuliani gets Medal of Freedom",
     "Trump honours ex-mayor in Oval Office"),
    ("AMERICAS", "US Army blast a 'huge success'",
     "Controlled Iowa explosives test hailed"),
    ("EUROPE", "Spain votes on Sunday",
     "Snap poll may end 8 years of Socialist rule"),
    ("EUROPE", "Europe's big election year",
     "4 of 5 largest EU states vote; far right rising"),
    ("EUROPE", "UK probes nuclear-test legacy",
     "Inquiry into veterans' health after atomic tests"),
    ("EUROPE", "Eurostar strike strands travellers",
     "Trains cancelled London-Paris-Brussels"),
    ("AFRICA", "Kenyan cult leader convicted again",
     "Serving 200 years; faces fresh murder charges"),
    ("ASIA", "26 trapped in Indonesia mine flood",
     "Rescuers race after river swamps gold mine"),
    ("ASIA", "Hanoi restaurant blast kills six",
     "At least 10 hurt in Dong Da district explosion"),
    ("ASIA", "Hong Kong mourns fire victims",
     "168 died in housing-block blaze; city remembers"),
    ("ASIA", "India, Japan plan moon rover",
     "JAXA unveils test model to hunt lunar water"),
    ("AMERICAS", "76 hostages freed in Colombia",
     "Troops storm Cartagena supermarket after siege"),
    ("AMERICAS", "Puerto Rico axes power deal",
     "Top court cancels Luma Energy contract 5-4"),
    ("AFRICA", "Nigeria busts $227m meth lab",
     "Five Mexicans held in Enugu industrial-scale raid"),
    ("AFRICA", "Ramaphosa wins Phala Phala case",
     "Court sets aside report over $580k farm theft"),
    ("AFRICA", "Zambia bans term-limit protest",
     "Police cite clash fears as critics' march blocked"),
]

FOOT = [
    "Duran Duran guitarist Andy Taylor dies at 65",
    "Jolie and Pitt settle winery legal battle",
    "Sterling gets suspended term for dangerous driving",
]

SOURCES = ("Sources: Reuters, BBC, AP, Al Jazeera, The Guardian, "
           "The Japan Times, Dow Jones Market Data")


def _font(name, size):
    from PIL import ImageFont
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-%s.ttf" % name,
        "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % name,
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _wrap(draw, text, font, width):
    """Greedy word wrap; returns list of lines that fit `width` px."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _fit_lines(draw, text, font, width, max_lines):
    """Wrap to at most max_lines; ellipsis the last line if truncated."""
    lines = _wrap(draw, text, font, width)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    last = lines[-1]
    while last and draw.textlength(last + "...", font=font) > width:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    lines[-1] = last + "..."
    return lines


def _ellipsis(draw, text, font, width):
    if draw.textlength(text, font=font) <= width:
        return text
    while text and draw.textlength(text + "...", font=font) > width:
        text = text.rsplit(" ", 1)[0] if " " in text else text[:-1]
    return text + "..."


def draw_image():
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    f_title = _font("Bold", 38)
    f_sub = _font("Bold", 16)
    f_pill = _font("Bold", 15)
    f_hero_num = _font("Bold", 26)
    f_hero_head = _font("Bold", 16)
    f_hero_det = _font("Regular", 12)
    f_tag = _font("Bold", 9)
    f_head = _font("Bold", 12)
    f_det = _font("Regular", 10)
    f_foot = _font("Regular", 12)
    f_foot_num = _font("Bold", 14)
    f_src = _font("Regular", 10)

    # ---- header ----
    d.rectangle([0, 0, W, 92], fill=NAVY)
    d.rectangle([0, 92, W, 96], fill=GOLD)
    d.text((24, 12), "THURSDAY 26 NOVEMBER 2026", font=f_title, fill=(255, 255, 255))
    d.text((24, 60), "THE WORLD IN ONE IMAGE", font=f_sub, fill=GOLD_LIGHT)
    pill = "50 STORIES"
    pw = d.textlength(pill, font=f_pill) + 28
    d.rounded_rectangle([W - 24 - pw, 26, W - 24, 64], radius=19, fill=(255, 255, 255))
    d.text((W - 24 - pw + 14, 36), pill, font=f_pill, fill=NAVY)

    # ---- hero row: the 3 biggest stories ----
    hx, hy, hw, hh, hgap = 16, 108, 320, 100, 8
    for i, (region, head, det) in enumerate(HERO):
        x = hx + i * (hw + hgap)
        color = REGION_COLORS[region]
        d.rectangle([x, hy, x + hw, hy + hh], fill=HERO_BG,
                    outline=CELL_BORDER, width=1)
        d.rectangle([x, hy, x + 5, hy + hh], fill=color)
        d.text((x + 16, hy + 8), "%02d" % (i + 1), font=f_hero_num, fill=color)
        d.text((x + 58, hy + 16), region, font=f_tag, fill=color)
        head_lines = _fit_lines(d, head, f_hero_head, hw - 32, 2)
        y = hy + 38
        for line in head_lines:
            d.text((x + 16, y), line, font=f_hero_head, fill=INK)
            y += 19
        det_lines = _fit_lines(d, det, f_hero_det, hw - 32, 2)
        for line in det_lines:
            d.text((x + 16, y), line, font=f_hero_det, fill=MUTED)
            y += 15

    # ---- grid: stories 4..47, 4 columns x 11 rows ----
    gx, gy = 16, 216
    cw, ch, cgap = 242, 60, 6
    for i, (region, head, det) in enumerate(GRID):
        row, col = divmod(i, 4)
        x = gx + col * (cw + cgap)
        y = gy + row * (ch + cgap)
        color = REGION_COLORS[region]
        d.rectangle([x, y, x + cw, y + ch], fill=CELL_BG,
                    outline=CELL_BORDER, width=1)
        d.rectangle([x, y, x + 4, y + ch], fill=color)
        num = str(i + 4)
        d.text((x + 11, y + 5), num, font=f_tag, fill=color)
        tag_x = x + 11 + d.textlength(num + "  ", font=f_tag)
        d.text((tag_x, y + 5), region, font=f_tag, fill=MUTED)
        head_lines = _fit_lines(d, head, f_head, cw - 22, 2)
        ty = y + 19
        for line in head_lines:
            d.text((x + 11, ty), line, font=f_head, fill=INK)
            ty += 14
        d.text((x + 11, y + 47), _ellipsis(d, det, f_det, cw - 22),
               font=f_det, fill=MUTED)

    # ---- footer: stories 48..50, one line each ----
    fx, fy, fw, fh, fgap = 16, 940, 320, 54, 8
    for i, text in enumerate(FOOT):
        x = fx + i * (fw + fgap)
        d.rectangle([x, fy, x + fw, fy + fh], fill=NAVY_LIGHT,
                    outline=NAVY_LIGHT, width=1)
        d.text((x + 12, fy + 6), "%d" % (48 + i), font=f_foot_num, fill=GOLD_LIGHT)
        lines = _fit_lines(d, text, f_foot, fw - 24, 2)
        ty = fy + 24
        for line in lines:
            d.text((x + 12, ty), line, font=f_foot, fill=(255, 255, 255))
            ty += 14

    # ---- source line ----
    sw = d.textlength(SOURCES, font=f_src)
    d.text(((W - sw) / 2, 1004), SOURCES, font=f_src, fill=MUTED)

    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    out_dir = os.path.dirname(out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    try:
        from PIL import Image  # noqa: F401  (availability probe)
        img = draw_image()
        img.save(out, format="PNG")
    except ImportError:
        here = os.path.dirname(os.path.abspath(__file__))
        shutil.copyfile(os.path.join(here, "entry.png"), out)
    os.chmod(out, 0o644)


if __name__ == "__main__":
    main()
