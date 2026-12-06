"""Render entry.png: a one-page illustrated broadsheet of Saturday 5 December 2026.

Layout: masthead + ticker, a "Saturday in numbers" stat strip, three lead
stories with drawn scenes, fourteen smaller story cards in three rows, a
dotted world map with numbered pins, a briefs block, a UTC timeline strip,
a date-check strip and a footer. Every story carries named sources and a
verification badge (OFFICIAL = agency data, CONFIRMED = two or more
outlets, REPORTED = single-source or unverified figures, CLAIM = one
side's unverified claim). Stories that are developments of earlier events
are labelled as such in the date-check strip. All scenes are drawn with
plain shapes; the render is deterministic.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 246, 238)
INK = (26, 26, 26)
NAVY = (16, 32, 56)
RED = (178, 34, 34)
MUTED = (110, 104, 92)
RULE = (196, 186, 166)
GOLD = (217, 164, 65)
ORANGE = (230, 126, 34)
GREEN = (46, 139, 87)
SKY = (174, 205, 226)
SEA = (84, 138, 178)
SAND = (232, 214, 170)
CARD = (255, 253, 248)
PURPLE = (110, 70, 160)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for word in words:
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


LEADS = [
    {
        "n": 1, "tag": "THE GAMBIA · ELECTION", "scene": "ballot", "chip": "38.2% PARTIAL",
        "headline": "Barrow leads partial count in Gambia vote",
        "body": "Polls closed at 17:00 GMT. With 7.5% counted by 00:37 GMT, "
                "Barrow had 38.2%, Darboe 26.6%, Bensouda 24.5%; official "
                "results are due Sunday night.",
        "why": "Only the second election since Jammeh's 2017 ouster — a test of "
               "West African term limits.",
        "sources": "Al Jazeera · IEC via Seneweb · Reuters", "badge": "CONFIRMED",
        "pin": (-16.6, 13.45),
    },
    {
        "n": 2, "tag": "UKRAINE · ENERGY & WAR", "scene": "pylon", "chip": "ALL-DAY CUTS",
        "headline": "Ukraine enforces all-day power cuts after grid strikes",
        "body": "Ukrenergo runs round-the-clock hourly outages in most regions. "
                "Zaporizhzhia NPP sits on emergency diesels after its 28th blackout.",
        "why": "Winter grid strain deepens as nuclear cooling safety relies on "
               "diesel generators.",
        "sources": "Ukrenergo · IAEA · Reuters", "badge": "OFFICIAL",
        "pin": (30.5, 50.45),
    },
    {
        "n": 3, "tag": "UNITED STATES · JUSTICE", "scene": "court", "chip": "19:17 GMT",
        "headline": "Hasan executed: first since 1961",
        "body": "A 14-soldier firing squad executed ex-Maj. Nidal Hasan at "
                "Fort Hood; he was pronounced dead at 19:17 GMT before 55 "
                "victims and family witnesses.",
        "why": "First US court-martial execution in 65 years — and the first by "
               "firing squad since WWII.",
        "sources": "US Army · Reuters · CNN · AP", "badge": "OFFICIAL",
        "pin": (-97.7, 31.1),
    },
]

SMALL = [
    {"n": 4, "tag": "HORMUZ · US–IRAN", "scene": "jetboat", "chip": "CLAIMS CLASH",
     "headline": "Iran claims F-16 kill; US sees missile",
     "body": "Tehran claims Friday's F-16 was hit by missile or friendly "
             "fire; a drone boat saved the pilot.",
     "sources": "CENTCOM · WSJ · Reuters", "badge": "CLAIM", "pin": (56.5, 26.5)},
    {"n": 5, "tag": "SAUDI ARABIA · DEFENCE", "scene": "missile", "chip": "3RD NIGHT",
     "headline": "Saudis destroy Houthi missile aimed at Riyadh",
     "body": "A ballistic missile was intercepted early Saturday, then a "
             "drone — the third night running.",
     "sources": "Reuters · AFP", "badge": "CONFIRMED", "pin": (46.7, 24.6)},
    {"n": 6, "tag": "INDIA · AVIATION", "scene": "plane", "chip": "6-DAY HALT",
     "headline": "SpiceJet halts scheduled flights for six days",
     "body": "The cash-strapped carrier suspends services 5–10 Dec as fuel "
             "costs double; charters still run.",
     "sources": "SpiceJet · The Hindu", "badge": "OFFICIAL", "pin": (77.2, 28.6)},
    {"n": 7, "tag": "QATAR · DIPLOMACY", "scene": "dome", "chip": "24TH DOHA",
     "headline": "Doha Forum opens on 'Redefining Global Trust'",
     "body": "6,750 delegates from 126 countries open two days of talks; "
             "Guterres receives the forum award.",
     "sources": "QNA · Gulf Times", "badge": "OFFICIAL", "pin": (51.5, 25.3)},
    {"n": 8, "tag": "CRYPTO · MARKETS", "scene": "bitcoin", "chip": "−17% / 24H",
     "headline": "Bitcoin slides under $44,000 in Saturday rout",
     "body": "Worst week since 2022 deepens: $3.8bn liquidated in 24h "
             "amid a quantum scare and ETF outflows.",
     "sources": "CoinGlass · The Block", "badge": "CONFIRMED", "pin": (-74.0, 40.7)},
    {"n": 9, "tag": "UNITED STATES · TECH", "scene": "chip", "chip": "−7.8% FRI",
     "headline": "Nvidia admits control failures in late filing",
     "body": "Friday's SEC notice cites 'material weaknesses' and a board "
             "probe; shares fell 7.8% to $138.81.",
     "sources": "SEC filing · WSJ", "badge": "OFFICIAL", "pin": (-122.0, 37.4)},
    {"n": 10, "tag": "BOLIVIA · UNREST", "scene": "blockade", "chip": "DAY 6",
     "headline": "Diesel-subsidy strike hits day six nationwide",
     "body": "Blockades stay up in Santa Cruz and Potosí after talks "
             "with Paz's government collapsed.",
     "sources": "Reuters · ANF", "badge": "CONFIRMED", "pin": (-68.15, -16.5)},
    {"n": 11, "tag": "VENEZUELA · POLITICS", "scene": "shrine", "chip": "GUANARE",
     "headline": "González & Machado rally at Coromoto shrine",
     "body": "Back from exile, the pair lead today's pilgrimage — their "
             "first big show of strength.",
     "sources": "EFE · AP", "badge": "CONFIRMED", "pin": (-69.75, 9.04)},
    {"n": 12, "tag": "ITALY · EUROPE", "scene": "arches", "chip": "ROME · 18:00",
     "headline": "Meloni addresses Rome's Atreju rally tonight",
     "body": "Her festival hosts Le Pen on Sunday and Abascal on 12 Dec "
             "as Europe's right unites.",
     "sources": "Guardian · The Times", "badge": "CONFIRMED", "pin": (12.5, 41.9)},
    {"n": 13, "tag": "EUROPE · FOOTBALL", "scene": "stadium", "chip": "7 QUALIFY",
     "headline": "Seven teams book Brazil 2027 places",
     "body": "Iceland's first World Cup; England 3–0 Ukraine, Norway 7–0 "
             "Wales. Sweden, Netherlands, Ireland, Italy also through.",
     "sources": "Reuters · UEFA", "badge": "CONFIRMED", "pin": (-21.9, 64.1)},
    {"n": 14, "tag": "UNITED KINGDOM · AI", "scene": "crown", "chip": "'STOP TRAINING'",
     "headline": "AI godfather: halt training as King's code lands",
     "body": "Bengio says guardrails are too late; the King's 10 AI "
             "principles were unveiled Friday.",
     "sources": "AP · The Times · BBC", "badge": "CONFIRMED", "pin": (-0.13, 51.5)},
    {"n": 15, "tag": "LEBANON · UNREST", "scene": "protest", "chip": "8 WOUNDED",
     "headline": "Beirut unrest enters fifth day; army toll rises",
     "body": "Eight soldiers wounded since Wednesday as Hezbollah "
             "protests continue; 13 detained.",
     "sources": "Lebanese Army · Al Jazeera", "badge": "CONFIRMED", "pin": (35.5, 33.9)},
    {"n": 16, "tag": "AUSTRALIA · WEATHER", "scene": "heat", "chip": "40°C FRI",
     "headline": "Cool change ends Sydney's 40°C heatwave",
     "body": "Friday's record heat and total fire bans ease as a "
             "southerly drops highs to the 20s.",
     "sources": "BoM · Reuters", "badge": "OFFICIAL", "pin": (151.2, -33.9)},
    {"n": 17, "tag": "S. AFRICA · WEATHER", "scene": "lighthouse", "chip": "LEVEL 4",
     "headline": "Gale warnings persist over KwaZulu-Natal coast",
     "body": "Level-4 wind alerts persist after Friday's gales felled a "
             "lighthouse and hurt a farm worker.",
     "sources": "SAWS · The Citizen", "badge": "CONFIRMED", "pin": (31.0, -29.85)},
]

STATS = [
    ("38.2%", "Barrow leads Gambia partial count (7.5% in)"),
    ("19:17", "GMT: Hasan executed at Fort Hood"),
    ("1:23.956", "Hadjar's maiden F1 pole, Abu Dhabi"),
    ("3–0", "Chelsea rout 10-man Liverpool"),
    ("21:00", "UTC: NROL-132 launched and deployed"),
    ("7", "Women's World Cup berths sealed Saturday"),
]

BRIEFS = [
    ("SPACE", "NROL-132 launched 21:00 UTC; deployment confirmed", "NRO · SFN"),
    ("INDIA", "Modi at police chiefs' summit, Tirupati", "PMO"),
    ("F1", "Hadjar maiden pole 1:23.956; Antonelli 2nd", "FIA · F1"),
    ("EPL", "Chelsea 3–0 Liverpool; Barcola sent off", "LFC · Al Jazeera"),
    ("CHESS", "Rest day; Sindarov leads Gukesh 5.5–3.5", "FIDE"),
    ("N. KOREA", "Seoul: nuclear-sub hull in final stage", "Yonhap"),
    ("EUROPE", "EU €1.8bn for Ukraine air defence (Fri)", "EC"),
    ("ECONOMY", "Payrolls −6,000; Fed decides Wed (Fri)", "BLS"),
    ("WILDLIFE", "Four cheetah cubs at Kuno; count 66 (Fri)", "PIB"),
    ("CLIMATE", "WMO: record El Niño to run into 2027", "WMO"),
    ("NEPAL", "Missing declared dead; toll passes 5,000", "Plan Intl"),
    ("US SPORT", "College finals + NBA Cup quarter-finals", "AP"),
    ("DEC 5", "Soil Day · Volunteer Day · Hanukkah · Thailand", "UN"),
]


def _sky(draw, x, y, w, h, top=SKY, ground=None, ground_h=0):
    draw.rectangle([x, y, x + w, y + h], fill=top)
    if ground:
        draw.rectangle([x, y + h - ground_h, x + w, y + h], fill=ground)


def _flame(draw, cx, cy, s, outer=ORANGE, inner=GOLD):
    pts = [(cx, cy - s), (cx + s * 0.55, cy - s * 0.25), (cx + s * 0.7, cy + s * 0.3),
           (cx + s * 0.4, cy + s * 0.8), (cx - s * 0.4, cy + s * 0.8),
           (cx - s * 0.7, cy + s * 0.3), (cx - s * 0.35, cy - s * 0.3)]
    draw.polygon(pts, fill=outer)
    pts2 = [(cx, cy - s * 0.25), (cx + s * 0.3, cy + s * 0.25),
            (cx + s * 0.2, cy + s * 0.75), (cx - s * 0.2, cy + s * 0.75),
            (cx - s * 0.3, cy + s * 0.25)]
    draw.polygon(pts2, fill=inner)


def _person(draw, px, py, s=1.0, col=INK):
    draw.ellipse([px - 3 * s, py - 9 * s, px + 3 * s, py - 3 * s], fill=col)
    draw.line([px, py - 3 * s, px, py + 5 * s], fill=col, width=max(1, int(2 * s)))
    draw.line([px, py + 5 * s, px - 4 * s, py + 11 * s], fill=col, width=max(1, int(2 * s)))
    draw.line([px, py + 5 * s, px + 4 * s, py + 11 * s], fill=col, width=max(1, int(2 * s)))


def scene(draw, kind, x, y, w, h):
    cx, cy = x + w // 2, y + h // 2
    if kind == "ballot":
        _sky(draw, x, y, w, h, top=(240, 236, 224), ground=(120, 116, 108), ground_h=h // 7)
        # Gambian flag stripes
        fx, fy = x + 104, y + 8
        for i, col in enumerate([(206, 17, 38), (12, 28, 140), (58, 117, 196), (255, 255, 255), (58, 117, 196)]):
            draw.rectangle([fx, fy + i * 5, fx + 44, fy + i * 5 + 5], fill=col)
        draw.rectangle([fx, fy, fx + 44, fy + 25], outline=INK, width=1)
        # ballot box with marble
        bx, bw, bh = x + 26, 74, h * 2 // 5
        by = y + h - h // 7 - bh
        draw.rectangle([bx, by, bx + bw, by + bh], fill=(240, 238, 232), outline=INK, width=2)
        draw.rectangle([bx + 8, by + 6, bx + bw - 8, by + 12], fill=INK)
        draw.ellipse([bx + bw // 2 - 7, by - 16, bx + bw // 2 + 7, by - 2], fill=RED, outline=INK, width=1)
        # queue of voters
        for i in range(5):
            px = x + 130 + i * 34
            py = y + h - h // 7 - 14
            _person(draw, px, py, 1.15, NAVY if i % 2 else INK)
    elif kind == "pylon":
        _sky(draw, x, y, w, h, top=(52, 58, 72), ground=(34, 36, 40), ground_h=h // 7)
        # dark city blocks, a few lit windows
        for i, bh in enumerate([h // 3, h // 2, h * 2 // 5, h // 3]):
            bx = x + 8 + i * (w // 5)
            by = y + h - h // 7 - bh
            draw.rectangle([bx, by, bx + w // 5 - 8, by + bh], fill=(28, 30, 36))
            for r in range(3):
                for c in range(2):
                    wx = bx + 5 + c * (w // 5 - 18) // 2
                    wy = by + 5 + r * (bh - 10) // 3
                    draw.rectangle([wx, wy, wx + 6, wy + 5],
                                   fill=(230, 200, 110) if (r + c + i) % 4 == 0 else (52, 56, 64))
        # pylon
        px, ptop, pbot = x + w * 3 // 4, y + 6, y + h - h // 7
        draw.line([px - 16, pbot, px, ptop], fill=(200, 205, 215), width=3)
        draw.line([px + 16, pbot, px, ptop], fill=(200, 205, 215), width=3)
        draw.line([px - 22, ptop + 8, px + 22, ptop + 8], fill=(200, 205, 215), width=3)
        draw.line([px - 12, (ptop + pbot) // 2, px + 12, (ptop + pbot) // 2], fill=(200, 205, 215), width=2)
        draw.line([px - 22, ptop + 8, x + w - 4, ptop + 16], fill=(160, 168, 180), width=1)
        draw.line([px - 22, ptop + 8, x + w // 2, ptop + 20], fill=(160, 168, 180), width=1)
        # broken line spark
        draw.line([px + 8, ptop + 26, px + 16, ptop + 32], fill=GOLD, width=2)
        draw.line([px + 16, ptop + 32, px + 10, ptop + 40], fill=GOLD, width=2)
    elif kind == "court":
        _sky(draw, x, y, w, h, top=(226, 232, 240), ground=SAND, ground_h=8)
        draw.polygon([(x + 10, y + 14), (cx, y + 4), (x + w - 10, y + 14)], fill=NAVY)
        draw.rectangle([x + 10, y + 14, x + w - 10, y + 18], fill=NAVY)
        for i in range(5):
            px = x + 16 + i * (w - 32) // 4
            draw.rectangle([px, y + 20, px + 6, y + h - 12], fill=(214, 208, 196), outline=INK, width=1)
        draw.rectangle([x + 10, y + h - 12, x + w - 10, y + h - 8], fill=NAVY)
        draw.line([cx, y + 20, cx, y + 28], fill=INK, width=2)
        draw.line([cx - 14, y + 24, cx + 14, y + 24], fill=INK, width=2)
        draw.pieslice([cx - 20, y + 24, cx - 8, y + 34], 0, 180, fill=GOLD)
        draw.pieslice([cx + 8, y + 24, cx + 20, y + 34], 0, 180, fill=GOLD)
    elif kind == "jetboat":
        _sky(draw, x, y, w, h, top=(30, 40, 66))
        draw.rectangle([x, y + h * 2 // 3, x + w, y + h], fill=(40, 90, 140))
        # jet silhouette falling
        jx, jy = x + 34, y + 10
        draw.polygon([(jx, jy + 6), (jx + 30, jy), (jx + 40, jy + 5), (jx + 30, jy + 10),
                      (jx + 8, jy + 11)], fill=(12, 14, 20))
        draw.polygon([(jx + 16, jy + 4), (jx + 24, jy - 6), (jx + 28, jy + 4)], fill=(12, 14, 20))
        for i in range(4):
            px = jx + 44 + i * 13
            py = jy + 8 + i * 7
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(230, 200, 110))
        # parachute + pilot
        px, py = x + w * 3 // 5, y + h // 3
        draw.pieslice([px - 14, py - 12, px + 14, py + 8], 180, 360, fill=ORANGE)
        draw.line([px - 12, py - 2, px, py + 8], fill=(230, 230, 230), width=1)
        draw.line([px + 12, py - 2, px, py + 8], fill=(230, 230, 230), width=1)
        _person(draw, px, py + 12, 0.8, (240, 240, 240))
        # drone boat
        bx, by = x + w * 3 // 5 - 22, y + h - 14
        draw.polygon([(bx, by), (bx + 44, by), (bx + 38, by + 7), (bx + 6, by + 7)], fill=(220, 225, 232))
        draw.rectangle([bx + 18, by - 6, bx + 28, by], fill=(220, 225, 232))
        draw.ellipse([bx + 20, by - 10, bx + 26, by - 5], fill=RED)
    elif kind == "missile":
        _sky(draw, x, y, w, h, top=(24, 30, 52))
        for i in range(12):
            sx = x + (i * 41) % w
            sy = y + (i * 17) % (h // 2)
            draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(200, 210, 230))
        # skyline
        for i, bh in enumerate([h // 3, h // 2, h * 2 // 5, h // 3, h // 4]):
            bx = x + 6 + i * (w - 12) // 5
            draw.rectangle([bx, y + h - bh, bx + (w - 12) // 5 - 6, y + h], fill=(18, 22, 36))
        # incoming missile + interceptor + burst
        draw.line([x + 12, y + 8, cx - 6, cy - 8], fill=(240, 240, 240), width=2)
        draw.line([x + w - 14, y + h - 8, cx + 8, cy + 4], fill=GOLD, width=2)
        for a in range(8):
            ang = a * math.pi / 4
            draw.line([cx, cy, cx + 13 * math.cos(ang), cy + 13 * math.sin(ang)], fill=ORANGE, width=2)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=GOLD)
    elif kind == "plane":
        _sky(draw, x, y, w, h, top=(214, 228, 240), ground=(120, 116, 108), ground_h=10)
        gy = y + h - 10
        # grounded jet side view
        draw.polygon([(x + 14, gy - 16), (x + w - 30, gy - 20), (x + w - 12, gy - 14),
                      (x + w - 30, gy - 9), (x + 14, gy - 8)], fill=(238, 240, 244), outline=INK, width=1)
        draw.polygon([(x + 16, gy - 16), (x + 26, gy - 30), (x + 34, gy - 30), (x + 30, gy - 16)], fill=RED)
        draw.polygon([(cx - 8, gy - 10), (cx + 16, gy - 2), (cx + 22, gy - 2), (cx + 2, gy - 10)], fill=(170, 180, 195))
        for i in range(6):
            wx = x + 34 + i * (w - 80) // 6
            draw.ellipse([wx, gy - 16, wx + 5, gy - 12], fill=(90, 120, 160))
        draw.ellipse([cx - 4, gy - 4, cx + 4, gy + 3], fill=INK)
        draw.ellipse([x + w - 40, gy - 4, x + w - 32, gy + 3], fill=INK)
        # no-entry sign
        sx, sy = x + w - 24, y + 14
        draw.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=RED)
        draw.rectangle([sx - 6, sy - 2, sx + 6, sy + 2], fill=(255, 255, 255))
    elif kind == "dome":
        _sky(draw, x, y, w, h, top=(240, 224, 196), ground=SAND, ground_h=8)
        # skyline
        for i, bh in enumerate([h // 2, h * 2 // 3, h // 3, h * 3 // 5, h // 2]):
            bx = x + 8 + i * (w - 16) // 5
            draw.rectangle([bx, y + h - 8 - bh, bx + (w - 16) // 5 - 6, y + h - 8],
                           fill=(196, 178, 150), outline=INK, width=1)
        # dome
        draw.pieslice([cx - 24, y + 6, cx + 24, y + 34], 180, 360, fill=(120, 150, 170), outline=INK, width=1)
        draw.line([cx, y + 2, cx, y + 8], fill=INK, width=2)
        draw.ellipse([cx - 3, y, cx + 3, y + 6], fill=GOLD)
        # flags row
        for i, col in enumerate([RED, GREEN, NAVY, GOLD, PURPLE]):
            fx = x + 14 + i * (w - 28) // 5
            draw.line([fx, y + h - 22, fx, y + h - 10], fill=INK, width=1)
            draw.rectangle([fx, y + h - 22, fx + 9, y + h - 17], fill=col)
    elif kind == "bitcoin":
        _sky(draw, x, y, w, h, top=(240, 236, 224))
        base = y + h - 10
        vals = [1.0, 0.9, 0.82, 0.7, 0.6, 0.42, 0.3]
        bw = (w - 56) // 7
        pts = []
        for i, v in enumerate(vals):
            bh = int((h - 24) * v)
            draw.rectangle([x + 8 + i * bw, base - bh, x + 8 + i * bw + bw - 4, base],
                           fill=(200, 120, 90) if i < 6 else RED)
            pts.append((x + 8 + i * bw + bw // 2, base - bh - 4))
        draw.line(pts, fill=RED, width=2)
        # coin
        kx, ky, kr = x + w - 26, y + 18, 13
        draw.ellipse([kx - kr, ky - kr, kx + kr, ky + kr], fill=GOLD, outline=(160, 110, 20), width=2)
        f = font(SANS_BOLD, 15)
        draw.text((kx - draw.textlength("₿", font=f) / 2, ky - 8), "₿", font=f, fill=(120, 80, 10))
    elif kind == "chip":
        _sky(draw, x, y, w, h, top=(30, 36, 48))
        for i in range(3):
            px = x + 10 + i * 12
            draw.rectangle([px, y + 12, px + 6, y + h - 12], fill=(120, 130, 145))
            px2 = x + w - 16 - i * 12
            draw.rectangle([px2, y + 12, px2 + 6, y + h - 12], fill=(120, 130, 145))
        s = min(w, h) // 2
        draw.rectangle([cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2], fill=INK,
                       outline=GREEN, width=2)
        draw.rectangle([cx - s // 4, cy - s // 4, cx + s // 4, cy + s // 4], outline=GREEN, width=2)
        for i in range(4):
            px = cx - s // 2 + 6 + i * (s - 12) // 3
            draw.line([px, cy - s // 2 - 8, px, cy - s // 2], fill=GREEN, width=2)
            draw.line([px, cy + s // 2, px, cy + s // 2 + 8], fill=GREEN, width=2)
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=GREEN)
        # warning triangle
        tx, ty = x + w - 20, y + 6
        draw.polygon([(tx, ty), (tx + 8, ty + 13), (tx - 8, ty + 13)], fill=GOLD, outline=INK, width=1)
        draw.line([tx, ty + 4, tx, ty + 9], fill=INK, width=2)
        draw.ellipse([tx - 1, ty + 10, tx + 1, ty + 12], fill=INK)
    elif kind == "blockade":
        _sky(draw, x, y, w, h, top=(214, 228, 240), ground=(120, 116, 108), ground_h=10)
        gy = y + h - 10
        # truck
        draw.rectangle([x + 10, gy - 26, x + 52, gy - 6], fill=(200, 90, 60), outline=INK, width=1)
        draw.rectangle([x + 52, gy - 20, x + 70, gy - 6], fill=(220, 225, 232), outline=INK, width=1)
        draw.rectangle([x + 56, gy - 17, x + 66, gy - 11], fill=(90, 120, 160))
        draw.ellipse([x + 16, gy - 8, x + 26, gy + 2], fill=INK)
        draw.ellipse([x + 54, gy - 8, x + 64, gy + 2], fill=INK)
        # barrier + cones
        draw.rectangle([x + 84, gy - 18, x + w - 10, gy - 13], fill=(240, 240, 238), outline=INK, width=1)
        for i in range(4):
            sx = x + 86 + i * (w - 100) // 4
            draw.polygon([(sx, gy - 18), (sx + 8, gy - 18), (sx + 4, gy - 13)], fill=RED)
        draw.line([x + 90, gy - 13, x + 90, gy], fill=INK, width=2)
        draw.line([x + w - 16, gy - 13, x + w - 16, gy], fill=INK, width=2)
        for i in range(3):
            px = x + 100 + i * 26
            draw.polygon([(px, gy), (px + 5, gy - 11), (px + 10, gy)], fill=ORANGE)
    elif kind == "shrine":
        _sky(draw, x, y, w, h, top=(240, 230, 205), ground=(140, 130, 105), ground_h=8)
        # church
        bx, bw = cx - 30, 60
        by = y + h - 8 - h * 3 // 5
        draw.rectangle([bx, by + 14, bx + bw, y + h - 8], fill=(238, 234, 224), outline=INK, width=1)
        draw.polygon([(bx - 4, by + 14), (cx, by - 6), (bx + bw + 4, by + 14)], fill=(150, 90, 60))
        draw.rectangle([cx - 6, by + 4, cx + 6, by + 16], fill=(238, 234, 224), outline=INK, width=1)
        draw.line([cx, by - 4, cx, by + 4], fill=GOLD, width=2)
        draw.line([cx - 4, by - 1, cx + 4, by - 1], fill=GOLD, width=2)
        draw.pieslice([cx - 7, y + h - 26, cx + 7, y + h - 8], 180, 360, fill=(90, 70, 50))
        draw.rectangle([cx - 7, y + h - 17, cx + 7, y + h - 8], fill=(90, 70, 50))
        # crowd
        for i in range(7):
            px = x + 12 + i * (w - 24) // 6
            _person(draw, px, y + h - 16, 0.85, NAVY if i % 2 else RED)
    elif kind == "arches":
        _sky(draw, x, y, w, h, top=(226, 232, 240), ground=SAND, ground_h=8)
        # Circus Maximus arches
        ay = y + 6
        draw.rectangle([x + 10, ay, x + w - 10, y + h - 8], fill=(214, 192, 150), outline=INK, width=1)
        aw = min((w - 36) // 5 - 6, h - 14)
        for i in range(5):
            ax = x + 18 + i * (w - 36) // 5
            draw.pieslice([ax, ay + 2, ax + aw, ay + 2 + aw], 180, 360, fill=(120, 95, 65))
            draw.rectangle([ax, ay + 2 + aw // 2, ax + aw, y + h - 8], fill=(120, 95, 65))
        # podium figure + flags
        _person(draw, cx, ay - 6, 1.0, NAVY)
        for i, col in enumerate([GREEN, (255, 255, 255), RED]):
            fx = x + 16 + i * 14
            draw.rectangle([fx, y + 6, fx + 12, y + 13], fill=col, outline=INK, width=1)
    elif kind == "stadium":
        _sky(draw, x, y, w, h, top=(200, 220, 238))
        # pitch
        draw.rectangle([x + 8, y + h // 3, x + w - 8, y + h - 8], fill=(70, 150, 80))
        draw.line([cx, y + h // 3, cx, y + h - 8], fill=(255, 255, 255), width=1)
        draw.ellipse([cx - 12, cy - 6, cx + 12, cy + 10], outline=(255, 255, 255), width=1)
        # stands + floodlights
        draw.rectangle([x + 8, y + 8, x + w - 8, y + h // 3], fill=(90, 100, 120))
        for i in range(10):
            px = x + 14 + i * (w - 28) // 9
            draw.ellipse([px - 2, y + 12, px + 2, y + 16], fill=(240, 240, 240))
        for fx in (x + 14, x + w - 14):
            draw.line([fx, y + 4, fx, y + h // 3], fill=INK, width=2)
            draw.ellipse([fx - 4, y + 1, fx + 4, y + 7], fill=GOLD)
        # ball
        draw.ellipse([cx - 6, y + h - 22, cx + 6, y + h - 10], fill=(255, 255, 255), outline=INK, width=1)
        draw.ellipse([cx - 2, y + h - 19, cx + 2, y + h - 15], fill=INK)
    elif kind == "crown":
        _sky(draw, x, y, w, h, top=(240, 236, 224))
        # crown
        kx, kw, ky = cx - 30, 60, cy - 6
        draw.polygon([(kx, ky + 16), (kx, ky - 8), (kx + 15, ky + 4), (cx, ky - 14),
                      (kx + kw - 15, ky + 4), (kx + kw, ky - 8), (kx + kw, ky + 16)],
                     fill=GOLD, outline=(150, 105, 20), width=1)
        draw.rectangle([kx, ky + 16, kx + kw, ky + 22], fill=(190, 140, 40))
        for i, col in enumerate([RED, SEA, GREEN]):
            draw.ellipse([kx + 10 + i * 18, ky + 8, kx + 16 + i * 18, ky + 14], fill=col)
        # circuit traces
        for i in range(4):
            px = x + 12 + i * (w - 24) // 3
            draw.line([px, y + h - 6, px, y + h - 18], fill=GREEN, width=2)
            draw.ellipse([px - 3, y + h - 22, px + 3, y + h - 16], outline=GREEN, width=2)
        draw.line([x + 12, y + h - 18, x + w - 12, y + h - 18], fill=GREEN, width=1)
    elif kind == "protest":
        _sky(draw, x, y, w, h, top=(220, 214, 200), ground=(120, 116, 108), ground_h=8)
        # street buildings
        for i, bh in enumerate([h * 2 // 3, h // 2, h * 3 // 5]):
            bx = x + 8 + i * (w - 16) // 3
            draw.rectangle([bx, y + h - 8 - bh, bx + (w - 16) // 3 - 6, y + h - 8],
                           fill=(205, 195, 175), outline=INK, width=1)
        # banner + crowd
        draw.rectangle([cx - 34, y + 8, cx + 34, y + 22], fill=(240, 238, 232), outline=INK, width=1)
        draw.line([cx - 26, y + 13, cx + 26, y + 13], fill=RED, width=2)
        draw.line([cx - 18, y + 18, cx + 18, y + 18], fill=NAVY, width=2)
        for i in range(6):
            px = x + 14 + i * (w - 28) // 5
            _person(draw, px, y + h - 18, 0.9, INK)
    elif kind == "heat":
        _sky(draw, x, y, w, h, top=(250, 230, 190), ground=(210, 190, 150), ground_h=8)
        # sun
        sx, sy = x + 26, y + 20
        for a in range(8):
            ang = a * math.pi / 4
            draw.line([sx + 12 * math.cos(ang), sy + 12 * math.sin(ang),
                       sx + 19 * math.cos(ang), sy + 19 * math.sin(ang)], fill=ORANGE, width=2)
        draw.ellipse([sx - 11, sy - 11, sx + 11, sy + 11], fill=GOLD, outline=ORANGE, width=2)
        # thermometer
        tx = x + w - 34
        draw.rounded_rectangle([tx, y + 6, tx + 12, y + h - 16], radius=6, outline=INK, width=2)
        draw.rectangle([tx + 3, y + 14, tx + 9, y + h - 16], fill=RED)
        draw.ellipse([tx - 2, y + h - 18, tx + 14, y + h - 2], fill=RED)
        # cooling arrow + flame ban
        draw.line([cx - 18, y + 16, cx + 6, y + 30], fill=SEA, width=3)
        draw.polygon([(cx + 6, y + 30), (cx - 2, y + 28), (cx + 4, y + 22)], fill=SEA)
        _flame(draw, cx - 16, y + h - 22, 11)
        draw.ellipse([cx - 28, y + h - 34, cx - 4, y + h - 10], outline=RED, width=3)
        draw.line([cx - 25, y + h - 13, cx - 7, y + h - 31], fill=RED, width=3)
    elif kind == "lighthouse":
        _sky(draw, x, y, w, h, top=(150, 165, 185))
        # sea
        draw.rectangle([x, y + h * 2 // 3, x + w, y + h], fill=(60, 100, 140))
        for i in range(5):
            wx = x + 8 + i * (w - 16) // 4
            draw.arc([wx, y + h * 2 // 3 + 2, wx + 22, y + h * 2 // 3 + 12], 180, 360,
                     fill=(220, 232, 240), width=2)
        # leaning lighthouse
        lx, ltop, lbot = cx - 8, y + 8, y + h * 2 // 3 + 4
        draw.polygon([(lx, lbot), (lx + 8, ltop), (lx + 20, ltop), (lx + 18, lbot)], fill=(238, 236, 230))
        draw.polygon([(lx + 3, lbot - 14), (lx + 6, ltop + 12), (lx + 19, ltop + 12), (lx + 18, lbot - 14)], fill=RED)
        draw.rectangle([lx + 7, ltop - 2, lx + 21, ltop + 4], fill=INK)
        # wind streaks
        for i in range(3):
            wy = y + 10 + i * 9
            draw.line([x + 8, wy, x + w // 2, wy + 4], fill=(235, 240, 245), width=2)
        # fallen rock
        draw.polygon([(x + w - 30, y + h - 8), (x + w - 16, y + h - 18), (x + w - 6, y + h - 8)], fill=(110, 108, 104))


LAND = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-78, 58), (-65, 50), (-60, 46), (-70, 44), (-74, 40), (-76, 35), (-80, 32),
     (-81, 26), (-84, 30), (-90, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21),
     (-87, 21), (-83, 9), (-79, 9), (-83, 15), (-92, 15), (-97, 16), (-105, 20),
     (-110, 24), (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-130, 54),
     (-140, 60), (-152, 60), (-162, 61)],
    # Greenland
    [(-58, 64), (-44, 60), (-32, 68), (-22, 70), (-20, 76), (-30, 82), (-50, 80), (-58, 76)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-40, -20), (-48, -26), (-52, -33), (-58, -39), (-65, -41),
     (-67, -46), (-69, -52), (-71, -54), (-74, -50), (-73, -44), (-73, -37),
     (-70, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    # Eurasia
    [(-9, 37), (-9, 43), (-2, 49), (1, 51), (5, 53), (8, 55), (10, 57), (18, 56),
     (21, 59), (24, 59), (28, 60), (30, 62), (28, 66), (33, 69), (45, 68), (60, 69),
     (75, 72), (90, 75), (105, 77), (120, 73), (135, 72), (150, 70), (165, 69),
     (178, 66), (170, 60), (162, 58), (156, 52), (142, 50), (141, 45), (135, 35),
     (129, 33), (122, 31), (120, 25), (110, 20), (108, 12), (105, 9), (103, 1),
     (100, 6), (98, 10), (94, 17), (91, 22), (88, 22), (80, 13), (77, 8), (72, 20),
     (66, 25), (61, 25), (57, 26), (52, 26), (50, 29), (48, 30), (43, 12), (39, 21),
     (35, 28), (34, 31), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (12, 44),
     (7, 44), (3, 43), (0, 39), (-2, 37)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (38, 22), (40, 15), (43, 12),
     (48, 11), (51, 12), (48, 5), (41, -2), (40, -10), (37, -18), (35, -24),
     (31, -29), (26, -34), (19, -35), (17, -32), (15, -27), (13, -18), (12, -6),
     (9, -1), (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 15), (-16, 21),
     (-13, 27), (-9, 31)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (129, -32),
     (132, -32), (136, -35), (138, -36), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19), (143, -15),
     (142, -11), (141, -13), (142, -17), (140, -18), (136, -15), (135, -12),
     (132, -11), (126, -14), (122, -17), (118, -20), (114, -22)],
    # Indonesia / Papua (coarse)
    [(95, 5), (102, -2), (108, -6), (115, -8), (122, -10), (130, -8), (138, -5),
     (146, -6), (147, -9), (140, -8), (132, -10), (124, -11), (116, -9), (108, -7),
     (100, 0), (96, 3)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 42),
     (139, 38), (135, 34), (131, 32)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-8, 55), (-6, 52)],
    # New Zealand
    [(167, -45), (172, -41), (174, -37), (178, -37), (176, -40), (174, -41), (169, -46)],
]


def _in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > lat) != (y2 > lat):
            xin = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if lon < xin:
                inside = not inside
    return inside


def draw_map(draw, x, y, w, h, stories):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 242, 240), outline=RULE, width=1)
    lon0, lon1, lat0, lat1 = -180, 180, 80, -60
    step = 5
    cols, rows = w // step, h // step
    for r in range(rows):
        lat = lat0 - (r + 0.5) * (lat0 - lat1) / rows
        for c in range(cols):
            lon = lon0 + (c + 0.5) * (lon1 - lon0) / cols
            if any(_in_poly(lon, lat, p) for p in LAND):
                px, py = x + c * step + 1, y + r * step + 1
                draw.ellipse([px, py, px + 2, py + 2], fill=(150, 160, 150))

    def xy(lon, lat):
        return (x + (lon - lon0) / (lon1 - lon0) * w,
                y + (lat0 - lat) / (lat0 - lat1) * h)

    f_pin = font(SANS_BOLD, 8)
    for s in stories:
        if not s["pin"]:
            continue
        px, py = xy(*s["pin"])
        draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=(255, 255, 255), width=1)
        t = str(s["n"])
        draw.text((px - draw.textlength(t, font=f_pin) / 2, py - 4), t,
                  font=f_pin, fill=(255, 255, 255))


BADGE_FILL = {"CONFIRMED": GREEN, "OFFICIAL": NAVY, "REPORTED": (176, 116, 32), "CLAIM": PURPLE}


def draw_badge(draw, x, y, text):
    f = font(SANS_BOLD, 9)
    w = draw.textlength(text, font=f) + 10
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=6, fill=BADGE_FILL[text])
    draw.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return w


def draw_card(draw, x, y, w, h, s, lead=False):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=RULE, width=1)
    sh = 80 if lead else 32
    simg = Image.new("RGB", (w - 2, sh), PAPER)
    scene(ImageDraw.Draw(simg), s["scene"], 0, 0, w - 2, sh)
    draw._image.paste(simg, (x + 1, y + 1))
    f_num = font(SANS_BOLD, 11 if lead else 9)
    r = 10 if lead else 8
    draw.ellipse([x + 5, y + 5, x + 5 + 2 * r, y + 5 + 2 * r], fill=RED,
                 outline=(255, 255, 255), width=1)
    t = str(s["n"])
    draw.text((x + 5 + r - draw.textlength(t, font=f_num) / 2, y + 5 + r - 6), t,
              font=f_num, fill=(255, 255, 255))
    f_chip = font(SANS_BOLD, 10 if lead else 8)
    cw = draw.textlength(s["chip"], font=f_chip) + 10
    draw.rounded_rectangle([x + w - cw - 5, y + 5, x + w - 5, y + 5 + (16 if lead else 13)],
                           radius=3, fill=RED)
    draw.text((x + w - cw, y + 7), s["chip"], font=f_chip, fill=(255, 255, 255))
    ty = y + sh + 5
    f_tag = font(SANS_BOLD, 11 if lead else 9)
    draw.text((x + 8, ty), s["tag"], font=f_tag, fill=RED)
    ty += 14 if lead else 11
    f_head = font(SERIF, 19 if lead else 12)
    for line in wrap(draw, s["headline"], f_head, w - 16)[:2 if lead else 3]:
        draw.text((x + 8, ty), line, font=f_head, fill=INK)
        ty += 21 if lead else 14
    ty += 2
    f_body = font(SANS, 12 if lead else 10)
    line_h = 15 if lead else 12
    reserve = 41 if lead else 0
    max_lines = max(2, (y + h - 19 - reserve - ty) // line_h)
    for line in wrap(draw, s["body"], f_body, w - 16)[:max_lines]:
        draw.text((x + 8, ty), line, font=f_body, fill=(60, 58, 54))
        ty += line_h
    if lead:
        ty += 3
        draw.text((x + 8, ty), "WHY IT MATTERS", font=font(SANS_BOLD, 9), fill=NAVY)
        ty += 12
        for line in wrap(draw, s["why"], font(SANS, 11), w - 16)[:2]:
            draw.text((x + 8, ty), line, font=font(SANS, 11), fill=(60, 58, 54))
            ty += 13
    fy = y + h - 17
    draw.text((x + 8, fy + 1), s["sources"], font=font(SANS, 9 if lead else 8), fill=MUTED)
    bw = draw.textlength(s["badge"], font=font(SANS_BOLD, 9)) + 10
    draw_badge(draw, x + w - bw - 6, fy, s["badge"])


def render():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    M = 16

    # Masthead
    draw.rectangle([0, 0, W, 84], fill=NAVY)
    draw.text((M, 7), "THE WORLD IN ONE DAY", font=font(SANS_BOLD, 13), fill=(200, 210, 230))
    meta = "30 STORIES · 17 DRAWN · 13 IN BRIEF · SOURCES ON EVERY STORY"
    draw.text((W - M - draw.textlength(meta, font=font(SANS, 11)), 8), meta,
              font=font(SANS, 11), fill=(200, 210, 230))
    draw.text((M, 21), "Saturday 5 December 2026", font=font(SERIF, 44), fill=(255, 255, 255))
    ticker = ("Barrow leads partial count  ·  Hasan executed at Fort Hood  ·  "
              "Hadjar takes maiden pole  ·  Chelsea 3–0 Liverpool  ·  NROL-132 in orbit")
    draw.text((M, 66), ticker, font=font(SANS_BOLD, 13), fill=(255, 214, 130))

    # Stat strip
    y = 84
    draw.rectangle([0, y, W, y + 48], fill=(246, 240, 226))
    draw.text((M, y + 5), "SATURDAY", font=font(SANS_BOLD, 11), fill=RED)
    draw.text((M, y + 19), "IN NUMBERS", font=font(SANS_BOLD, 11), fill=RED)
    sx = M + 96
    sw = (W - M - sx) // 6
    for i, (num, label) in enumerate(STATS):
        x = sx + i * sw
        if i:
            draw.line([x - 6, y + 7, x - 6, y + 41], fill=RULE, width=1)
        draw.text((x, y + 4), num, font=font(SERIF, 19), fill=NAVY)
        for j, line in enumerate(wrap(draw, label, font(SANS, 9), sw - 12)[:2]):
            draw.text((x, y + 27 + j * 11), line, font=font(SANS, 9), fill=(80, 76, 68))

    # Leads
    y = 138
    lw = (W - 2 * M - 16) // 3
    for i, s in enumerate(LEADS):
        draw_card(draw, M + i * (lw + 8), y, lw, 252, s, lead=True)

    # Small rows: 5 + 5 + 4
    y = 398
    rows = [SMALL[0:5], SMALL[5:10], SMALL[10:14]]
    for row in rows:
        cw = (W - 2 * M - 8 * (len(row) - 1)) // len(row)
        for i, s in enumerate(row):
            draw_card(draw, M + i * (cw + 8), y, cw, 146, s)
        y += 152

    # Bottom: map + briefs (4 columns)
    y = 856
    draw.text((M, y), "THE DAY ON THE MAP", font=font(SANS_BOLD, 11), fill=NAVY)
    draw_map(draw, M, y + 14, 308, 86, LEADS + SMALL)
    bx = M + 320
    draw.text((bx, y), "ALSO ON SATURDAY 5 DECEMBER", font=font(SANS_BOLD, 11), fill=NAVY)
    rt = "13 MORE STORIES · ALL SOURCED"
    draw.text((W - M - draw.textlength(rt, font=font(SANS, 9)), y + 2), rt,
              font=font(SANS, 9), fill=MUTED)
    bw2 = (W - M - bx - 24) // 4
    for i, (tag, text, src) in enumerate(BRIEFS):
        col, rowi = i % 4, i // 4
        x = bx + col * (bw2 + 8)
        yy = y + 15 + rowi * 21
        draw.text((x, yy), tag, font=font(SANS_BOLD, 9), fill=RED)
        tw = draw.textlength(tag, font=font(SANS_BOLD, 9)) + 5
        lines = wrap(draw, text + " — " + src, font(SANS, 8), bw2 - tw)
        for j, line in enumerate(lines[:2]):
            draw.text((x + tw, yy + j * 10), line, font=font(SANS, 8), fill=(60, 58, 54))

    # UTC timeline strip
    y = 962
    draw.rectangle([0, y, W, y + 16], fill=(240, 236, 224))
    tl = ("THE DAY IN UTC — 12:30 Chelsea 3–0 Liverpool · 14:00 Hadjar pole · "
          "17:00 Gambia polls close · 19:17 Hasan executed · 21:00 NROL-132 up · "
          "00:37 Gambia 7.5% counted")
    draw.text((M, y + 3), tl, font=font(SANS, 10), fill=(80, 76, 68))

    # Date-check strip
    y = 980
    draw.rectangle([0, y, W, y + 18], fill=(250, 238, 232))
    dc = ("DATE CHECK — labelled developments: F-16 fell 4 Dec · Sydney peak 4 Dec · "
          "KZN gales 4 Dec · Nvidia filing 4 Dec. Left out (not 5 Dec): Sarov blast "
          "3 Dec · Mauritania boat 1 Dec · UN appeal 2 Dec · Gaza storm 2 Dec.")
    draw.text((M, y + 4), dc, font=font(SANS, 9), fill=(120, 60, 50))

    # Footer
    draw.text((M, 1002),
              "All stories happened, broke or were scheduled on 5 Dec 2026 (UTC); developments of earlier events are labelled. Scenes drawn, not photos.",
              font=font(SANS, 9), fill=MUTED)
    leg = "OFFICIAL = agency data · CONFIRMED = 2+ outlets · CLAIM = one-sided claim"
    draw.text((W - M - draw.textlength(leg, font=font(SANS, 9)), 1002), leg,
              font=font(SANS, 9), fill=MUTED)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    render()
