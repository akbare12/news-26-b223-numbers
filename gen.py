#!/usr/bin/env python3
"""news-26-b223-numbers: front-page newspaper render, 26 Nov 2026.
Deterministic PIL render. Run: python3 gen.py  ->  entry.png (1024x1024).
All copy written fresh in this session. No network, no timestamps."""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

CREAM = (247, 243, 232)
PAPER = (252, 250, 244)
INK = (18, 24, 43)
NAVY = (22, 38, 74)
RED = (178, 34, 34)
GOLD = (176, 132, 40)
TAN = (201, 168, 106)
TAN_DOT = (186, 148, 92)
GREY = (110, 110, 104)
LIGHT = (232, 226, 210)
RULE = (150, 140, 120)

FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FD + name, size)

F_TITLE = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF_IT = lambda s: font("DejaVuSerif.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_SANSB = lambda s: font("DejaVuSans-Bold.ttf", s)

def wrap(draw, text, fnt, maxw, maxlines=2):
    """Greedy wrap, max `maxlines` lines. Raises if text does not fit."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=fnt) <= maxw:
            cur = trial
        else:
            if not cur:
                raise AssertionError("single word too wide: %r" % wd)
            lines.append(cur)
            cur = wd
            if len(lines) == maxlines:
                raise AssertionError("text overflows %d lines: %r" % (maxlines, text))
    if cur:
        lines.append(cur)
    if len(lines) > maxlines:
        raise AssertionError("text overflows %d lines: %r" % (maxlines, text))
    return lines

def draw_lines(draw, lines, x, y, fnt, fill, lh, align="left", maxw=None):
    for ln in lines:
        if align == "center":
            draw.text((x + (maxw - draw.textlength(ln, font=fnt)) / 2, y), ln, font=fnt, fill=fill)
        else:
            draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y

def tag_color(tag):
    return {"C": (27, 94, 32), "R": (120, 72, 0), "CL": (178, 34, 34)}[tag]

# ---------------------------------------------------------------- content
STRIP = [
    ("$93.8", "BRENT CRUDE"),
    ("87", "JET DRONES DOWNED"),
    ("103.71", "DOLLAR INDEX"),
    ("13", "BOGOR DEAD"),
    ("$330M", "SCHAEFFLER STAKE"),
    ("2M", "BARRELS IN SUPERTANKER"),
]

UTC_ITEMS = [
    ("06:00", "Kyiv: 87 drones downed"),
    ("07:45", "Bangkok blast"),
    ("07:50", "Norse halts flights"),
    ("09:30", "ONS: UK migration 77,000"),
    ("13:30", "NBC reruns 2025 parade (08:30 ET)"),
    ("14:00", "Gukesh Game 3"),
    ("15:00", "NYC wind warning in force (NWS 10:00 EST)"),
    ("16:00", "Spain vote explainer"),
]

HEROES = [
    {
        "n": 1, "tag": "C", "kicker": "100TH THANKSGIVING  |  NEW YORK",
        "headline": "Macy's 100th Parade Postponed by Storm",
        "deck": "First weather delay in parade history as a huge storm brings 60 mph gusts. Rescheduled for Saturday 28 Nov.",
        "why": "Thanksgiving's most-watched event moves - a first in a century.",
        "stat": "100TH  |  FIRST WEATHER DELAY  |  GUSTS 60 MPH",
        "art": "balloon", "label": "MACY'S PARADE", "city": "New York",
        "lonlat": (-74.0, 40.7),
    },
    {
        "n": 2, "tag": "CL", "kicker": "STRAIT OF HORMUZ  |  CLAIM",
        "headline": "IRGC Claims Two Tankers Hit Sea Mines",
        "deck": "IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel supertanker among them. Claim unverified.",
        "why": "Oil jumped as the Iran war widens; Brent closed at $93.8.",
        "stat": "2M BARRELS  |  BRENT $93.8  |  CLAIM UNVERIFIED",
        "art": "tanker", "label": "HORMUZ STRAIT", "city": "Hormuz",
        "lonlat": (56.3, 26.2),
    },
    {
        "n": 3, "tag": "C", "kicker": "TARIFFS  |  MARKETS",
        "headline": "Markets Rebound as Tariff Salvo Looks Softer",
        "deck": "Europe and Asia bounce back as new US tariffs will not stack on July duties. STOXX 600 +1.6%; MSCI global +0.4%. Gold falls to $3,572/oz, down 0.2% on Thursday.",
        "why": "Relief rally, worst case avoided.",
        "stat": "14 PARTNERS  |  20% CHINA  |  STOXX +1.6%",
        "art": "market", "label": "MARKET REBOUND", "city": "Tokyo",
        "lonlat": (139.7, 35.7),
    },
]

# cards: n, tag, kicker, headline, deck, source, art, label, city, lonlat
CARDS = [
    (4, "C", "GAZA", "Israel Kills Senior Hamas Education Official",
     "Khaled Abu Nada and his wife die in a Deir al-Balah strike; 9 killed.",
     "Reuters", "gaza", "GAZA", "Gaza", (34.5, 31.5)),
    (5, "C", "KYIV", "Russian Missile Hits Kyiv Mall; 7 Wounded",
     "Ballistic strike on the Desnianskyi mall wounds 7 amid 113 drones.",
     "Reuters", "kyiv", "KYIV", "Kyiv", (30.5, 50.45)),
    (6, "C", "BOGOR", "Bogor Mine Flood: 13 Dead, 13 Missing",
     "An illegal gold mine floods 100 metres underground after heavy rain.",
     "Reuters", "bogor", "BOGOR", "Bogor", (106.8, -6.6)),
    (7, "R", "PYONGYANG", "Kim Tours Nuclear Plant, Urges Tactical Nukes",
     "Kim visits a nuclear plant and urges wider use of tactical nuclear arms.",
     "AP", "nuclear", "NUCLEAR SITE", "Pyongyang", (125.75, 39.03)),
    (8, "C", "LONDON", "UK Net Migration Falls to 77,000",
     "Net migration falls to its lowest since 1997 outside the pandemic.",
     "ONS", "migration", "LONDON", "London", (-0.1, 51.5)),
    (9, "R", "BANGKOK", "Bangkok Oil Depot Blast Injures 7",
     "Blast at a Bangkok oil depot injures 7; the fire is out in 30 minutes.",
     "Reuters", "blast", "BANGKOK", "Bangkok", (100.5, 13.75)),
    (10, "C", "COLOGNE", "Two Held Over German Synagogue Plot",
     "Two Iraqis held in Cologne and Heidelberg over a synagogue plot.",
     "Reuters", "cologne", "COLOGNE", "Cologne", (6.96, 50.94)),
    (11, "C", "OSLO", "Norse Atlantic Halts All Flights",
     "Norse Atlantic halts all flights; bankruptcy looms without funding.",
     "Reuters", "plane", "OSLO", "Oslo", (10.75, 59.9)),
    (12, "R", "BAGHDAD", "Iraq PM Cracks Down on Two Armed Factions",
     "Iraq's PM moves against two powerful armed factions in a crackdown.",
     "Reuters", "baghdad", "BAGHDAD", "Baghdad", (44.4, 33.3)),
    (13, "C", "SANAA", "Saudi Coalition Hits 50 Houthi Targets",
     "Saudi-led coalition says it hit 50 Houthi targets in Sanaa and Saada.",
     "Reuters", "sanaa", "SANAA", "Sanaa", (44.2, 15.35)),
]

# ALSO: n, tag, text, source. One incident each. 25 Nov items carry [CL] + "25 Nov".
ALSO = [
    (14, "CL", "Ukraine hits Savasleyka airbase, damages 5 jets (3 MiG-31, 2 Su-34) · 25 Nov", "Reuters"),
    (15, "C", "Couple killed in Kharkiv strike", "Reuters"),
    (16, "C", "18 wounded in Kryvyi Rih strike", "Reuters"),
    (17, "C", "UN rights chief Turk warns of atrocity risk in Gaza", "AP"),
    (18, "R", "Trump demands probe into GDP data", "Reuters"),
    (19, "R", "US and Qatar to help Venezuela clear bank arrears", "Reuters"),
    (20, "C", "Australia-Fiji treaties enter into force", "Fiji MFA"),
    (21, "C", "Spain heads to snap election on Sunday", "Reuters"),
    (22, "R", "Two Italians killed in Iranian strike in Kuwait", "Reuters"),
    (23, "R", "Poundland enters administration, 11,000 jobs at risk · 25 Nov", "Reuters"),
    (24, "R", "Eisenkot seals first Israeli coalition deal · 25 Nov", "AP"),
    (25, "R", "Merz warns Russia's ambitions go beyond Ukraine · 25 Nov", "Reuters"),
    (26, "R", "Kenya court halts US-backed Ebola facility", "Reuters"),
    (27, "C", "Copernicus confirms longest stretch above 2C warming", "Reuters"),
    (28, "R", "Nvidia halts AI-server shipments to four nations", "FT"),
    (29, "CL", "US Bitcoin funds record $4.94bn Nov outflows · 25 Nov", "Reuters"),
    (30, "R", "Kushner calls Putin a 'grandmaster of politics'", "AP"),
    (31, "R", "Philadelphia's Thanksgiving parade cancelled over storm", "AP"),
    (32, "R", "Mamdani to miss rescheduled parade after foot surgery", "AP"),
    (33, "CL", "Case 4000: judge urges prosecutors to drop bribery charge - 25 Nov", "Al Jazeera"),
    (34, "CL", "FCC approves SpaceX plan for 1M orbital data satellites - 25 Nov", "NPR"),
    (35, "CL", "Malaysia sues Google for $146m over harmful content - 25 Nov", "Reuters"),
    (36, "CL", "UKMTO 222-26: blast reported 50 nm west of Dubai - 25 Nov", "UKMTO"),
    (37, "CL", "UKMTO 223-26: tanker hit by projectile east of Khasab - 25 Nov", "UKMTO"),
    (38, "CL", "Houthis claim strike on Ras Tanura refinery · 25 Nov", "Reuters"),
    (39, "CL", "Houthis claim strike on Riyadh financial district, 11 wounded · 25 Nov", "Reuters"),
]

DATE_CHECK = [
    "Cartagena hostages freed - 25 Nov",
    "Australia-Solomon pact - 25 Nov",
    "UK energy bills rise 26% - 25 Nov",
    "Huawei found guilty - 24 Nov",
    "Nvidia shares -3.91% - Wed close, 25 Nov",
    "Belgium general strike - 23 Nov",
    "UNRWA funding row - not 26 Nov",
]

REGIONS = [("AMERICAS", 9), ("EUROPE", 12), ("MIDDLE EAST", 12),
           ("ASIA-PACIFIC", 5), ("AFRICA", 1)]

BANNED = ["Bangchak", "Russia curbs WhatsApp", "Norway blames Russian hackers",
          "NATO AWACS", "Brazil wins WTO", "Australia passes new gas law",
          "UK air bases on drone alert", "Estonia decides to close border",
          "Brazil withdraws", "Canary Islands migrant", "Belarus offers to fly Zelensky",
          "Fashion brands shift", "Spain votes in snap election",
          "Spain to hold snap elections after", "ESA images stadium-size crater",
          "10things", "WORLD NOW", "COP31", "Shenzhou", "Cairo tanker",
          "Nvidia AI-server halt - 25 Nov", "SCHEMATIC"]

# ---------------------------------------------------------------- art scenes
def sky(d, box, top, bot):
    d.rectangle(box, fill=top)
    x0, y0, x1, y1 = box
    mid = (y0 + y1) // 2
    d.rectangle([x0, mid, x1, y1], fill=bot)

def art_label(d, box, text, n):
    """Solid label strip at the bottom of the art band, drawn LAST so no
    art shape can cover a letter. Number badge top-left."""
    x0, y0, x1, y1 = box
    fnt = F_SANSB(10)
    strip_h = 16
    d.rectangle([x0, y1 - strip_h, x1, y1], fill=(18, 24, 43))
    d.text((x0 + 6, y1 - strip_h + 3), text, font=fnt, fill=(255, 255, 255))
    r = 11
    cx, cy = x0 + r + 4, y0 + r + 4
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    t = str(n)
    tf = F_SANSB(11)
    d.text((cx - d.textlength(t, font=tf) / 2, cy - 8), t, font=tf, fill=(255, 255, 255))

def scene(d, box, kind, n, label):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if kind == "balloon":
        sky(d, box, (90, 120, 170), (150, 170, 205))
        d.ellipse([x0 + w * 0.30, y0 + 4, x0 + w * 0.72, y0 + h * 0.62], fill=(178, 34, 34))
        d.ellipse([x0 + w * 0.42, y0 + 10, x0 + w * 0.60, y0 + h * 0.55], fill=(220, 220, 210))
        for i in range(5):
            bx = x0 + w * (0.08 + i * 0.18)
            d.rectangle([bx, y1 - h * 0.38, bx + w * 0.10, y1 - 16], fill=(60, 70, 90))
        d.line([x0, y1 - h * 0.38, x1, y1 - h * 0.38], fill=(40, 50, 70), width=2)
    elif kind == "tanker":
        sky(d, box, (40, 45, 60), (90, 70, 55))
        d.rectangle([x0, y1 - h * 0.30, x1, y1 - 16], fill=(30, 60, 90))
        d.rectangle([x0 + w * 0.12, y1 - h * 0.52, x0 + w * 0.82, y1 - h * 0.30], fill=(120, 40, 30))
        d.rectangle([x0 + w * 0.60, y1 - h * 0.72, x0 + w * 0.68, y1 - h * 0.52], fill=(90, 90, 90))
        for cx, cy, r, c in [(0.30, 0.30, 7, (255, 140, 40)), (0.42, 0.22, 10, (255, 180, 60)),
                              (0.55, 0.32, 6, (255, 120, 30))]:
            d.ellipse([x0 + w * cx - r, y0 + h * cy - r, x0 + w * cx + r, y0 + h * cy + r], fill=c)
        d.polygon([(x0 + w * 0.86, y1 - h * 0.30), (x0 + w * 0.94, y1 - h * 0.55),
                   (x0 + w * 0.98, y1 - h * 0.30)], fill=(60, 60, 60))
    elif kind == "market":
        sky(d, box, (240, 238, 225), (215, 205, 180))
        d.line([x0 + 6, y1 - 22, x1 - 6, y1 - 22], fill=(90, 90, 90), width=1)
        pts = [(0.05, 0.72), (0.20, 0.66), (0.35, 0.70), (0.50, 0.52),
               (0.65, 0.56), (0.80, 0.34), (0.95, 0.26)]
        xy = [(x0 + w * px, y0 + h * py) for px, py in pts]
        d.line(xy, fill=(27, 94, 32), width=3, joint="curve")
        for i, (px, py) in enumerate(pts[::2]):
            d.rectangle([x0 + w * (0.10 + i * 0.28), y1 - h * 0.30 - i * 4,
                         x0 + w * (0.18 + i * 0.28), y1 - 16], fill=(22, 38, 74))
        d.polygon([(x0 + w * 0.93, y0 + h * 0.26), (x0 + w * 0.86, y0 + h * 0.34),
                   (x0 + w * 0.97, y0 + h * 0.36)], fill=(27, 94, 32))
    elif kind == "gaza":
        sky(d, box, (210, 190, 160), (170, 150, 120))
        for i, bh in enumerate([0.45, 0.62, 0.38]):
            bx = x0 + w * (0.06 + i * 0.30)
            d.rectangle([bx, y1 - h * bh - 16, bx + w * 0.24, y1 - 16], fill=(90, 80, 70))
        d.ellipse([x0 + w * 0.68, y0 + 4, x0 + w * 0.86, y0 + h * 0.34], fill=(120, 120, 115))
        d.ellipse([x0 + w * 0.74, y0 + h * 0.22, x0 + w * 0.90, y0 + h * 0.48], fill=(140, 140, 135))
    elif kind == "kyiv":
        sky(d, box, (70, 90, 130), (120, 130, 150))
        d.rectangle([x0 + w * 0.08, y1 - h * 0.55 - 16, x0 + w * 0.62, y1 - 16], fill=(150, 140, 125))
        d.rectangle([x0 + w * 0.14, y1 - h * 0.45 - 16, x0 + w * 0.56, y1 - h * 0.38 - 16], fill=(60, 80, 120))
        d.line([x0 + w * 0.80, y0 + h * 0.55, x0 + w * 0.70, y0 + h * 0.30], fill=(255, 180, 60), width=3)
        d.ellipse([x0 + w * 0.66, y0 + h * 0.22, x0 + w * 0.74, y0 + h * 0.38], fill=(255, 140, 40))
    elif kind == "bogor":
        sky(d, box, (60, 90, 70), (110, 130, 100))
        d.polygon([(x0, y1 - 16), (x0 + w * 0.5, y0 + h * 0.25), (x1, y1 - 16)], fill=(70, 90, 60))
        d.rectangle([x0 + w * 0.42, y0 + h * 0.30, x0 + w * 0.58, y1 - 16], fill=(40, 30, 25))
        d.rectangle([x0, y1 - max(h * 0.28, 18), x1, y1 - 16], fill=(40, 80, 120))
        d.line([x0 + w * 0.20, y1 - h * 0.28, x0 + w * 0.30, y1 - h * 0.45], fill=(200, 220, 230), width=2)
        d.line([x0 + w * 0.70, y1 - h * 0.28, x0 + w * 0.78, y1 - h * 0.48], fill=(200, 220, 230), width=2)
    elif kind == "nuclear":
        sky(d, box, (200, 200, 190), (160, 160, 150))
        d.rectangle([x0 + w * 0.10, y1 - h * 0.55 - 16, x0 + w * 0.55, y1 - 16], fill=(110, 110, 105))
        d.polygon([(x0 + w * 0.62, y1 - 16), (x0 + w * 0.66, y0 + h * 0.15),
                   (x0 + w * 0.74, y0 + h * 0.15), (x0 + w * 0.78, y1 - 16)], fill=(90, 90, 88))
        d.ellipse([x0 + w * 0.60, y0 + h * 0.05, x0 + w * 0.80, y0 + h * 0.30], fill=(220, 220, 215))
        cx, cy, r = x0 + w * 0.70, y0 + h * 0.18, 7
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(178, 34, 34))
    elif kind == "migration":
        sky(d, box, (190, 210, 230), (160, 180, 200))
        d.line([x0 + 6, y1 - 22, x1 - 6, y1 - 22], fill=(90, 90, 90), width=1)
        pts = [(0.08, 0.30), (0.30, 0.38), (0.55, 0.52), (0.78, 0.66), (0.94, 0.74)]
        d.line([(x0 + w * px, y0 + h * py) for px, py in pts], fill=(178, 34, 34), width=3, joint="curve")
        d.polygon([(x0 + w * 0.30, y0 + h * 0.30), (x0 + w * 0.42, y0 + h * 0.30),
                   (x0 + w * 0.36, y0 + h * 0.42)], fill=(22, 38, 74))
        d.rectangle([x0 + w * 0.30, y0 + h * 0.34, x0 + w * 0.42, y0 + h * 0.38], fill=(22, 38, 74))
    elif kind == "blast":
        sky(d, box, (50, 50, 55), (100, 80, 60))
        for i in range(3):
            bx = x0 + w * (0.10 + i * 0.28)
            d.ellipse([bx, y1 - h * 0.62 - 16, bx + w * 0.20, y1 - 16], fill=(140, 140, 135))
        d.ellipse([x0 + w * 0.42, y0 + h * 0.18, x0 + w * 0.58, y0 + h * 0.48], fill=(255, 150, 40))
        d.ellipse([x0 + w * 0.47, y0 + h * 0.28, x0 + w * 0.55, y0 + h * 0.44], fill=(255, 200, 80))
    elif kind == "cologne":
        sky(d, box, (180, 190, 205), (150, 160, 175))
        d.rectangle([x0 + w * 0.30, y1 - h * 0.60 - 16, x0 + w * 0.70, y1 - 16], fill=(90, 85, 80))
        d.polygon([(x0 + w * 0.34, y1 - h * 0.60 - 16), (x0 + w * 0.38, y0 + 2),
                   (x0 + w * 0.44, y1 - h * 0.60 - 16)], fill=(70, 65, 60))
        d.polygon([(x0 + w * 0.56, y1 - h * 0.60 - 16), (x0 + w * 0.60, y0 + 2),
                   (x0 + w * 0.66, y1 - h * 0.60 - 16)], fill=(70, 65, 60))
        d.rectangle([x0 + w * 0.08, y1 - h * 0.30 - 16, x0 + w * 0.24, y1 - 16], fill=(22, 38, 74))
    elif kind == "plane":
        sky(d, box, (170, 195, 220), (200, 210, 225))
        d.rectangle([x0, y1 - max(h * 0.30, 18), x1, y1 - 16], fill=(120, 125, 120))
        d.ellipse([x0 + w * 0.18, y0 + h * 0.28, x0 + w * 0.82, y0 + h * 0.55], fill=(235, 235, 230))
        d.polygon([(x0 + w * 0.78, y0 + h * 0.30), (x0 + w * 0.92, y0 + h * 0.12),
                   (x0 + w * 0.92, y0 + h * 0.42)], fill=(200, 30, 30))
        d.rectangle([x0 + w * 0.40, y0 + h * 0.55, x0 + w * 0.48, y0 + h * 0.72], fill=(120, 120, 120))
    elif kind == "baghdad":
        sky(d, box, (220, 200, 160), (190, 170, 130))
        for i, bh in enumerate([0.50, 0.65, 0.42]):
            bx = x0 + w * (0.08 + i * 0.30)
            d.rectangle([bx, y1 - h * bh - 16, bx + w * 0.22, y1 - 16], fill=(120, 100, 70))
        d.ellipse([x0 + w * 0.70, y0 + 4, x0 + w * 0.88, y0 + h * 0.30], fill=(230, 200, 120))
    elif kind == "sanaa":
        sky(d, box, (90, 80, 70), (150, 120, 90))
        d.polygon([(x0, y1 - 16), (x0 + w * 0.30, y0 + h * 0.35), (x0 + w * 0.55, y1 - 16)], fill=(80, 70, 60))
        d.polygon([(x0 + w * 0.45, y1 - 16), (x0 + w * 0.75, y0 + h * 0.25), (x1, y1 - 16)], fill=(100, 88, 72))
        d.ellipse([x0 + w * 0.60, y0 + h * 0.18, x0 + w * 0.72, y0 + h * 0.42], fill=(255, 150, 40))
        d.ellipse([x0 + w * 0.64, y0 + h * 0.26, x0 + w * 0.70, y0 + h * 0.38], fill=(255, 200, 90))
    else:
        raise AssertionError("unknown art kind %r" % kind)
    art_label(d, box, label, n)

# ---------------------------------------------------------------- map data
# Coarse continent polygons in (lon, lat). Hand-drawn, recognizable shapes.
NA = [(-168, 66), (-158, 58), (-140, 60), (-130, 54), (-125, 49), (-124, 42),
      (-120, 34), (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17),
      (-90, 14), (-83, 9), (-79, 9), (-83, 15), (-87, 21), (-90, 21), (-91, 19),
      (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32),
      (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 44), (-60, 47),
      (-55, 47), (-60, 52), (-65, 60), (-68, 58), (-78, 62), (-85, 66),
      (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71),
      (-165, 68)]
GREENLAND = [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
             (-20, 74), (-25, 76), (-35, 77), (-50, 76), (-58, 74), (-58, 68)]
SA = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
      (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
      (-66, -55), (-68, -50), (-65, -45), (-62, -40), (-58, -34), (-52, -32),
      (-48, -28), (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3),
      (-44, -2), (-50, 0), (-53, 4), (-58, 6), (-62, 9), (-68, 11), (-72, 12),
      (-76, 10)]
AFRICA = [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-6, 35), (0, 36),
          (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28),
          (35, 23), (37, 18), (39, 15), (43, 12), (48, 11), (51, 12),
          (46, 5), (42, 0), (40, -5), (40, -10), (36, -18), (33, -26),
          (28, -33), (20, -35), (17, -32), (15, -27), (13, -18), (12, -12),
          (13, -6), (9, 0), (9, 4), (-8, 5), (-13, 8), (-17, 12)]
EUROPE = [(-10, 36), (-9, 38), (-9, 43), (-4, 48), (-2, 49), (0, 51), (3, 53),
          (7, 54), (8, 57), (6, 59), (5, 61), (7, 63), (10, 65), (13, 67),
          (17, 69), (21, 70), (25, 71), (29, 71), (30, 68), (29, 64),
          (26, 61), (23, 59), (21, 57), (18, 55), (21, 55), (24, 58),
          (28, 59), (30, 60), (32, 58), (35, 55), (38, 52), (40, 49),
          (38, 46), (34, 45), (30, 44), (28, 42), (26, 40), (23, 37),
          (22, 39), (19, 41), (15, 44), (12, 44), (8, 44), (4, 43),
          (0, 40), (-2, 37), (-6, 36)]
MIDDLE_EAST = [(34, 31), (36, 33), (42, 36), (44, 37), (48, 38), (48, 32),
               (47, 29), (44, 29), (40, 28), (36, 28), (34, 29)]
ARABIA = [(34.5, 29.5), (38, 31), (41, 32), (43, 31), (45, 30), (47, 29.5),
          (48, 29), (50, 28.5), (52, 27), (54, 26.5), (56.5, 26.5), (57, 25),
          (59, 22.5), (58, 20), (56, 17), (54, 16), (51, 15), (48, 14.5),
          (45, 13.5), (43, 13), (42, 15), (41, 18), (40, 21), (39, 24),
          (37, 27), (35, 28.5)]
ASIA = [(30, 36), (36, 36), (36, 33), (42, 35), (44, 38), (48, 38), (50, 40),
        (54, 38), (56, 38), (58, 36), (60, 33), (62, 30), (66, 28), (68, 25),
        (70, 22), (72, 20), (75, 18), (77, 15), (80, 13), (80, 10), (83, 8),
        (85, 10), (88, 12), (91, 15), (93, 16), (96, 15), (98, 11), (100, 8),
        (101, 10), (103, 7), (104, 3), (104, 1.5), (105, 4), (106, 8),
        (108, 11), (109, 14), (109, 18), (110, 21), (112, 22), (115, 22),
        (117, 24), (119, 26), (121, 28), (122, 31), (124, 33), (126, 35),
        (127, 37), (129, 39), (130, 42), (132, 44), (135, 44), (137, 46),
        (140, 48), (142, 50), (142, 54), (140, 58), (138, 60), (140, 62),
        (142, 65), (145, 68), (150, 70), (155, 70), (158, 68), (160, 65),
        (162, 62), (165, 60), (168, 58), (170, 60), (172, 62), (170, 65),
        (165, 66), (160, 68), (155, 69), (150, 70), (140, 70), (135, 68),
        (130, 66), (125, 64), (120, 62), (115, 60), (110, 58), (105, 56),
        (100, 54), (95, 52), (90, 50), (85, 48), (80, 46), (75, 44),
        (70, 42), (65, 40), (60, 42), (55, 44), (50, 46), (45, 48),
        (40, 50), (35, 52), (32, 54), (30, 50), (28, 46), (27, 42),
        (28, 40), (30, 38)]
AUSTRALIA = [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (50, -20), (47, -24),
              (45, -25), (43, -21), (43, -17)]
UK = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (1, 52), (1, 51), (-3, 50)]
JAPAN = [(130, 31), (132, 33), (134, 33.5), (136, 34), (138, 34.5),
         (139.5, 35), (140.5, 36.5), (141, 38), (141.5, 40), (142, 41),
         (143, 43), (145, 44), (143, 42), (141, 39), (140, 37), (138, 35.5),
         (136, 34.5), (133, 33), (131, 32)]
NZ = [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
      (174, -41), (172, -43), (168, -46)]
SUMATRA = [(95, 5), (98, 3), (100, 0), (103, -3), (105, -5), (104, -6),
           (102, -4), (100, -1), (97, 2), (95, 4)]
JAVA = [(105, -5.5), (108, -6.5), (111, -6.5), (114, -7.5), (114, -9),
        (110, -8), (107, -8), (105, -6.5)]
BORNEO = [(109, 1), (112, 3), (116, 5), (118, 2), (117, -2), (115, -4),
          (111, -3), (109, -1)]
NEWGUINEA = [(131, -1), (135, -2), (138, -4), (141, -6), (145, -7), (147, -9),
             (143, -8), (139, -7), (135, -4), (132, -2)]
LAND = [NA, GREENLAND, SA, AFRICA, EUROPE, MIDDLE_EAST, ARABIA, ASIA, AUSTRALIA,
        MADAGASCAR, UK, JAPAN, NZ, SUMATRA, JAVA, BORNEO, NEWGUINEA]

def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside

def is_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in LAND)

# pins: story number -> (lon, lat, label dx, label dy) in map px
PIN_LABEL_OFF = {
    1: (-10, -20), 2: (-8, 14), 3: (-8, -20), 4: (-40, -16), 5: (10, -18),
    6: (10, 2), 7: (-70, -18), 8: (-70, -20), 9: (10, -4), 10: (-88, 8), 11: (12, -20),
    12: (10, -8), 13: (-70, 6),
}

# ---------------------------------------------------------------- render
TITLE_SIZE = 50

def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=PAPER)
    y = 4
    # kicker
    kf = F_SANSB(13)
    kt = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(kt, font=kf)) / 2, y), kt, font=kf, fill=NAVY)
    y = 22
    # title: two serif lines, biggest text on the page
    t1 = "Thursday"
    t2 = "26 November 2026"
    f1 = F_TITLE(TITLE_SIZE)
    d.text(((W - d.textlength(t1, font=f1)) / 2, y), t1, font=f1, fill=NAVY)
    y += 57
    d.text(((W - d.textlength(t2, font=f1)) / 2, y), t2, font=f1, fill=RED)
    y += 57
    d.line([20, y + 2, W - 20, y + 2], fill=RULE, width=2)
    y += 8
    # strip: 6 big numbers + factual labels
    strip_y = y
    cell_w = 984 / 6
    nf = F_SERIF(26)
    lf = F_SANSB(9)
    for i, (num, lab) in enumerate(STRIP):
        cx = 20 + cell_w * i
        d.text((cx + (cell_w - d.textlength(num, font=nf)) / 2, strip_y), num,
               font=nf, fill=NAVY)
        d.text((cx + (cell_w - d.textlength(lab, font=lf)) / 2, strip_y + 34), lab,
               font=lf, fill=GREY)
        if i:
            d.line([cx, strip_y + 2, cx, strip_y + 44], fill=LIGHT, width=1)
    y = strip_y + 46
    # region bar: coloured segments with honest counts (Africa min-width 56)
    reg_colors = [(178, 34, 34), (22, 38, 74), (120, 72, 0), (27, 94, 32), (90, 90, 90)]
    reg_widths = [232, 284, 258, 154, 56]
    rf = F_SANSB(10)
    x = 20
    for (name, cnt), col, seg_w in zip(REGIONS, reg_colors, reg_widths):
        d.rectangle([x, y, x + seg_w - 2, y + 16], fill=col)
        txt = "%s %d" % (name, cnt)
        d.text((x + 4, y + 2), txt, font=rf, fill=(255, 255, 255))
        x += seg_w
    assert x - 20 == 984, "region bar width %d" % (x - 20)
    y += 17
    # UTC strip: two lines of four, single verified times, 9pt so both
    # lines end inside the page (bold 10pt ran past x=1024).
    uf = F_SANSB(9)
    d.text((20, y), "THE DAY IN UTC", font=F_SANSB(10), fill=RED)
    utc_lines = []
    for half in (UTC_ITEMS[:4], UTC_ITEMS[4:]):
        utc_lines.append("   |   ".join("%s %s" % (t, s) for t, s in half))
    utc_w = max(d.textlength(ln, font=uf) for ln in utc_lines)
    assert 150 + utc_w <= 1000, "UTC strip too wide: %d" % (150 + utc_w)
    y += 2
    for ln in utc_lines:
        d.text((150, y), ln, font=uf, fill=INK)
        y += 11
    y += 4
    # heroes: three equal columns, art on top
    hero_y = y
    hero_h = 196
    hero_w = 320
    for i, hro in enumerate(HEROES):
        hx = 20 + i * (hero_w + 12)
        d.rectangle([hx, hero_y, hx + hero_w, hero_y + hero_h], outline=RULE, width=1)
        art_box = (hx + 1, hero_y + 1, hx + hero_w - 1, hero_y + 59)
        scene(d, art_box, hro["art"], hro["n"], hro["label"])
        cy = hero_y + 62
        tf = F_SANSB(10)
        d.text((hx + 8, cy), hro["kicker"], font=tf, fill=tag_color(hro["tag"]))
        tw = d.textlength("[" + hro["tag"] + "]", font=tf)
        d.text((hx + hero_w - 8 - tw, cy), "[" + hro["tag"] + "]", font=tf,
               fill=tag_color(hro["tag"]))
        cy += 14
        hf = F_SERIF(18)
        lines = wrap(d, hro["headline"], hf, hero_w - 16, 2)
        cy = draw_lines(d, lines, hx + 8, cy, hf, INK, 21)
        cy += 2
        df = F_SANS(10)
        lines = wrap(d, hro["deck"], df, hero_w - 16, 3)
        cy = draw_lines(d, lines, hx + 8, cy, df, INK, 13)
        cy += 3
        wf = F_SERIF_IT(10)
        lines = wrap(d, "WHY IT MATTERS: " + hro["why"], wf, hero_w - 16, 2)
        cy = draw_lines(d, lines, hx + 8, cy, wf, (90, 40, 40), 12)
        sf = F_SANSB(10)
        d.text((hx + 8, hero_y + hero_h - 16), hro["stat"], font=sf, fill=NAVY)
        assert cy <= hero_y + hero_h - 18, "hero %d overflows: cy=%d" % (hro["n"], cy)
    y = hero_y + hero_h + 4
    # cards: 5 columns x 2 rows
    card_w = 190
    card_h = 110
    for row in range(2):
        for col in range(5):
            idx = row * 5 + col
            n, tag, kick, head, deck, src, kind, label, city, ll = CARDS[idx]
            cx = 20 + col * (card_w + 8)
            cy0 = y + row * (card_h + 4)
            d.rectangle([cx, cy0, cx + card_w, cy0 + card_h], outline=RULE, width=1)
            art_box = (cx + 1, cy0 + 1, cx + card_w - 1, cy0 + 45)
            scene(d, art_box, kind, n, label)
            hy = cy0 + 48
            hf = F_SERIF(12)
            lines = wrap(d, head, hf, card_w - 12, 2)
            hy = draw_lines(d, lines, cx + 6, hy, hf, INK, 13)
            df = F_SANS(9)
            lines = wrap(d, deck, df, card_w - 12, 2)
            hy = draw_lines(d, lines, cx + 6, hy + 1, df, INK, 11)
            sf = F_SANS(8)
            d.text((cx + 6, cy0 + card_h - 11), src, font=sf, fill=GREY)
            tgf = F_SANSB(9)
            tw = d.textlength("[" + tag + "]", font=tgf)
            d.text((cx + card_w - 6 - tw, cy0 + card_h - 12), "[" + tag + "]",
                   font=tgf, fill=tag_color(tag))
            assert hy <= cy0 + card_h - 12, "card %d overflows" % n
    y = y + 2 * card_h + 4 + 4
    # ALSO: 4 columns x 7 rows
    af = F_SANSB(11)
    d.text((20, y), "ALSO IN THE NEWS  —  26 MORE STORIES", font=af, fill=NAVY)
    y += 13
    also_y0 = y
    col_w = (984 - 3 * 10) / 4
    row_h = 22
    for i, (n, tag, text, src) in enumerate(ALSO):
        col, r = i % 4, i // 4
        ax = 20 + col * (col_w + 10)
        ay = also_y0 + r * row_h
        full = "%d %s [%s] - %s" % (n, text, tag, src)
        tf = F_SANS(9)
        lines = wrap(d, full, tf, col_w, 2)
        draw_lines(d, lines, ax, ay, tf, INK, 11)
    y = also_y0 + 7 * row_h + 2
    # bottom row: map panel (left) + DATE CHECK / HOW SURE / footer (right)
    bot_y = y
    bot_h = 188
    map_x, map_w = 20, 500
    d.rectangle([map_x, bot_y, map_x + map_w, bot_y + bot_h], outline=RULE, width=1)
    d.rectangle([map_x, bot_y, map_x + map_w, bot_y + 18], fill=NAVY)
    mf = F_SANSB(11)
    d.text((map_x + 8, bot_y + 3), "WHERE IT HAPPENED  |  13 PINS", font=mf,
           fill=(255, 255, 255))
    map_x0, map_y0, map_pw, map_ph = map_x + 4, bot_y + 22, 492, 146
    lon2x = lambda lon: map_x0 + (lon + 180) * map_pw / 360.0
    lat2y = lambda lat: map_y0 + (84 - lat) * map_ph / 140.0
    step = 4
    gx = map_x0
    while gx < map_x0 + map_pw:
        gy = map_y0
        while gy < map_y0 + map_ph:
            lon = (gx - map_x0) / map_pw * 360.0 - 180
            lat = 84 - (gy - map_y0) / map_ph * 140.0
            if is_land(lon, lat):
                d.ellipse([gx - 1.4, gy - 1.4, gx + 1.4, gy + 1.4], fill=TAN_DOT)
            gy += step
        gx += step
    pins = {}
    for hro in HEROES:
        pins[hro["n"]] = (hro["lonlat"], hro["city"])
    for (n, tag, kick, head, deck, src, kind, label, city, ll) in CARDS:
        if ll is not None:
            pins[n] = (ll, city)
    assert len(pins) == 13, "pin count %d" % len(pins)
    dot_xy = {}
    for n, ((lon, lat), city) in sorted(pins.items()):
        assert is_land(lon, lat), "pin %d %s not on land" % (n, city)
        px, py = lon2x(lon), lat2y(lat)
        dot_xy[n] = (px, py)
    # dot-dot spacing (9px floor: London-Cologne sit 9.7px apart at this scale)
    nums = sorted(dot_xy)
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            (x1, y1), (x2, y2) = dot_xy[nums[i]], dot_xy[nums[j]]
            dist = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
            assert dist >= 9, "pins %d-%d too close: %.1f" % (nums[i], nums[j], dist)
    # labels with leader lines
    lab_f = F_SANSB(9)
    label_boxes = {}
    for n, ((lon, lat), city) in sorted(pins.items()):
        px, py = dot_xy[n]
        dx, dy = PIN_LABEL_OFF[n]
        label = "%d %s" % (n, city.upper())
        lw = d.textlength(label, font=lab_f)
        bx, by = px + dx, py + dy
        box = (bx, by, bx + lw, by + 11)
        label_boxes[n] = box
        for m, (ox, oy) in dot_xy.items():
            inside = (box[0] - 1 <= ox <= box[2] + 1 and box[1] - 1 <= oy <= box[3] + 1)
            assert not inside, "pin %d dot inside label %d box" % (m, n)
        d.line([px, py, bx + (lw / 2 if dx < 0 else 0), by + (11 if dy < 0 else 0)],
               fill=GREY, width=1)
        d.text((bx, by), label, font=lab_f, fill=INK)
    for a in label_boxes:
        for b in label_boxes:
            if a >= b:
                continue
            A, B = label_boxes[a], label_boxes[b]
            overlap = not (A[2] <= B[0] or B[2] <= A[0] or A[3] <= B[1] or B[3] <= A[1])
            assert not overlap, "labels %d and %d overlap" % (a, b)
    for n, ((lon, lat), city) in sorted(pins.items()):
        px, py = dot_xy[n]
        r = 4.5
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=1)
        t = str(n)
        tf = F_SANSB(8)
        d.text((px - d.textlength(t, font=tf) / 2, py - 6), t, font=tf,
               fill=(255, 255, 255))
    # legend: every pin, two lines
    lgf = F_SANS(9)
    leg1 = "  |  ".join("%d %s" % (n, pins[n][1]) for n in [1, 2, 3, 4, 5, 6, 7])
    leg2 = "  |  ".join("%d %s" % (n, pins[n][1]) for n in [8, 9, 10, 11, 12, 13])
    d.text((map_x + 8, bot_y + bot_h - 26), leg1, font=lgf, fill=INK)
    d.text((map_x + 8, bot_y + bot_h - 14), leg2, font=lgf, fill=INK)
    # right column: DATE CHECK red box + HOW SURE + footer
    rx, rw = 532, 472
    d.rectangle([rx, bot_y, rx + rw, bot_y + 122], outline=RED, width=2)
    d.text((rx + 8, bot_y + 5), "DATE CHECK  —  LEFT OUT ON PURPOSE", font=F_SANSB(11),
           fill=RED)
    dy = bot_y + 24
    for item in DATE_CHECK:
        d.text((rx + 8, dy), "x  " + item, font=F_SANS(11), fill=INK)
        dy += 14
    hy = bot_y + 130
    d.text((rx, hy), "HOW SURE:  [C] CONFIRMED = 2+ outlets  |  [R] REPORTED = 1 outlet  |",
           font=F_SANS(10), fill=INK)
    d.text((rx, hy + 13), "[CL] CLAIM = one side, unverified  |  OFFICIAL = authority statement",
           font=F_SANS(10), fill=INK)
    fy = bot_y + 164
    d.text((rx, fy), "Sources: Reuters  |  AP  |  AFP  |  ONS  |  KCNA  |  UKMTO  |  Fiji MFA  |",
           font=F_SANS(9), fill=GREY)
    d.text((rx, fy + 12), "NPR  |  FT  |  Al Jazeera  —  Thursday 26 November 2026",
           font=F_SANS(9), fill=GREY)
    y = bot_y + bot_h
    return img, {"final_y": y, "pins": dot_xy, "label_boxes": label_boxes,
                 "hero_y": hero_y, "also_y0": also_y0, "bot_y": bot_y}

def all_text():
    parts = ["Thursday 26 November 2026", "THE WORLD IN ONE DAY"]
    parts += [a for a, _ in STRIP] + [b for _, b in STRIP]
    for t, s in UTC_ITEMS:
        parts.append(t + " " + s)
    for h in HEROES:
        parts += [h["kicker"], h["headline"], h["deck"], h["why"], h["stat"]]
    for c in CARDS:
        parts += list(c[1:6])
    for n, tag, text, src in ALSO:
        parts.append("%d %s [%s] %s" % (n, text, tag, src))
    parts += DATE_CHECK
    return "\n".join(str(p) for p in parts)

def verify(img, info):
    txt = all_text()
    for b in BANNED:
        assert b not in txt, "banned phrase present: %r" % b
    assert "IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel supertanker among them. Claim unverified." in txt
    assert "Gold falls to $3,572/oz, down 0.2% on Thursday" in txt
    assert "26 November 2026" in txt
    assert len(ALSO) in range(23, 28)
    assert 3 + 10 + len(ALSO) in range(36, 41), "story count %d" % (3 + 10 + len(ALSO))
    assert len(DATE_CHECK) == 7
    assert len(UTC_ITEMS) == 8
    assert TITLE_SIZE > 26, "title must be biggest text"
    assert info["final_y"] <= H, "final_y %d exceeds %d" % (info["final_y"], H)
    assert img.size == (1024, 1024)
    px = img.load()
    # art label strips: only navy strip colour or bright text pixels
    hy0 = info["hero_y"]
    boxes = [(21 + i * 332, hy0 + 1, 339 + i * 332, hy0 + 59) for i in range(3)]
    for (x0, y0, x1, y1) in boxes:
        for xx in range(x0, x1, 7):
            for yy in range(y1 - 15, y1 - 1):
                r, g, b = px[xx, yy]
                dark = r < 70 and g < 70 and b < 100
                bright = min(r, g, b) > 170
                # antialiased white-on-navy edge: near-grey, bluish, low spread
                blend = (max(r, g, b) - min(r, g, b) <= 45 and b > r + 5 and r >= 70)
                assert dark or bright or blend, "label strip contaminated at (%d,%d) rgb=(%d,%d,%d)" % (xx, yy, r, g, b)
    # ALSO / DATE CHECK regions are non-blank
    ay0, by0 = info["also_y0"], info["bot_y"]
    for (x0, y0, x1, y1, name) in [(20, ay0, 1004, ay0 + 154, "ALSO"),
                                    (532, by0, 1004, by0 + 122, "DATE CHECK")]:
        n = 0
        for xx in range(x0, x1, 6):
            for yy in range(y0, y1, 6):
                if px[xx, yy] != PAPER and px[xx, yy] != CREAM:
                    n += 1
        assert n > 200, "%s region blank (%d)" % (name, n)

def main():
    img, info = render()
    verify(img, info)
    img.save(OUT, optimize=True)
    data = open(OUT, "rb").read()
    print("sha256:", hashlib.sha256(data).hexdigest())
    print("bytes:", len(data), "size:", img.size, "final_y:", info["final_y"])
    print("stories:", 3 + 10 + len(ALSO), "pins:", len(info["pins"]))

if __name__ == "__main__":
    main()
