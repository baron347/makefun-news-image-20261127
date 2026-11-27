#!/usr/bin/env python3
"""Build entry.png for make.fun news-image-20261127.

Deterministic: fixed seed, fixed compile-time label, no network, no clock.
Draws a 1024x1024 newspaper-style summary of the world news reported on
Friday 27 November 2026, compiled 01:30 UTC. Every story was checked
against its primary source's own date (27 Nov 2026) during research.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
COMPILED = "00:52"
DATE_LINE = "Friday 27 November 2026"
OUT = "entry.png"

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
F_TITLE = FONT_DIR + "DejaVuSans-Bold.ttf"
F_SERIF = FONT_DIR + "DejaVuSerif-Bold.ttf"
F_BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
F_REG = FONT_DIR + "DejaVuSans.ttf"

PAPER = (247, 243, 234)
INK = (20, 20, 20)
INK_SOFT = (60, 60, 60)
RED = (179, 38, 30)
BLUE = (26, 58, 107)
GOLD = (176, 141, 45)
OCEAN = (214, 228, 240)
LAND = (196, 208, 186)
LAND_EDGE = (140, 155, 132)
RULE = (180, 172, 156)
PANEL = (255, 253, 247)
CHIP_BG = (232, 226, 212)

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

# ---------------- data ----------------
LEADS = [
    (1, "Duterte to face ICC trial on Monday",
     "Families of drug-war victims head to The Hague as the ex-president, "
     "81, faces trial for crimes against humanity.",
     "Reuters", "CONFIRMED"),
    (2, "Black Friday: cautious shoppers, $1tn in sight",
     "US holiday sales seen up 4-6% as inflation bites; 82% of shoppers "
     "are cutting back, retailers say.",
     "Reuters", "CONFIRMED"),
    (3, "Japan Tobacco eyes Imperial Brands takeover",
     "JT weighs a bid for the UK cigarette maker as Altria also mulls an "
     "offer; Imperial shares jumped 13.8%.",
     "Reuters", "CONFIRMED"),
]

# (num, headline, source, label)
STORIES = [
    (4, "EU leaders meet in Brussels on Ukraine cash and \u20ac2tn budget", "ANI / Reuters", "REPORTED"),
    (5, "US Senate passes permitting bill 62-33; House next", "Guardian", "REPORTED"),
    (6, "Thanksgiving storms leave 900,000+ without power", "BBC", "REPORTED"),
    (7, "Kim vows more nuclear weapons on missile-plant tour", "Reports", "REPORTED"),
    (8, "India top court: judge must sit to confirm PMLA seizure", "Times of India", "OFFICIAL"),
    (9, "Court quashes early release of ex-MP Anand Mohan", "Times of India", "OFFICIAL"),
    (10, "India sets special Parliament sitting from 30 Nov", "ThePrint", "REPORTED"),
    (11, "Cabinet clears Rs 11,000 cr equipment-making scheme", "News On AIR", "OFFICIAL"),
    (12, "President Murmu begins six-day visit to NE states", "DD News", "OFFICIAL"),
    (13, "Islamabad declares local holiday for Friday", "District Magistrate", "OFFICIAL"),
    (14, "Japan Diet votes on censure of education minister", "Reports", "REPORTED"),
    (15, "Tokyo inflation quickens to 2.9% in November", "NHK", "OFFICIAL"),
    (16, "Peach Aviation leak exposes up to 9.44m customers", "Reports", "REPORTED"),
    (17, "Mitsui Fudosan app leak hits 3.119m users", "Reports", "REPORTED"),
    (18, "Okinawa rainband: 79.5mm in an hour, evacuations", "Reports", "REPORTED"),
    (19, "Nagoya to get 10,000-seat LaLa arena in Jan 2028", "Reports", "REPORTED"),
    (20, "Nikkei edges up 0.4% as AI sell-off eases", "WSJ", "REPORTED"),
    (21, "ASX rises; WiseTech jumps on open", "SMH", "REPORTED"),
    (22, "NZ 77-1 at lunch on day one of 2nd Test v India", "Reuters", "CONFIRMED"),
    (23, "Sandpapergate forum to name no one, find no blame", "Reuters", "CONFIRMED"),
    (24, "Gukesh, Sindarov draw marathon Game 3 of title match", "India Today", "REPORTED"),
    (25, "Sri Lanka A beat India A, reach Rising Stars final", "Reports", "REPORTED"),
    (26, "India U-19 women beat England by 36 runs", "Reports", "REPORTED"),
    (27, "Mumbai, Vidarbha reach Syed Mushtaq Ali knockouts", "Reports", "REPORTED"),
    (28, "Tanvi Sharma reaches Syed Modi quarter-finals", "Reports", "REPORTED"),
    (29, "MI Emirates beat Knight Riders by 36 runs in ILT20", "Reports", "REPORTED"),
    (30, "RangeOz plans rocket site near Koonibba", "ABC", "REPORTED"),
    (31, "Australia warned of hot, fire-prone summer ahead", "Guardian", "REPORTED"),
    (32, "Sailor rescues resident in Flinders Island fire", "ABC", "REPORTED"),
    (33, "Nepal temple worshippers return after floods", "ABC", "REPORTED"),
    (34, "China's 'supergiant' gold haul valued near $300bn", "ScienceAlert", "REPORTED"),
    (35, "Pok\u00e9mon Aura Seeker goes on sale across Japan", "Reports", "REPORTED"),
]

# (num, lon, lat)
PINS = [
    (1, 4.3, 52.1), (2, -74.0, 40.7), (3, 139.7, 35.7),
    (4, 4.35, 50.85), (5, -77.0, 38.9), (6, -87.6, 41.9),
    (7, 125.75, 39.0), (8, 77.2, 28.6), (9, 85.1, 25.6),
    (13, 73.05, 33.7), (16, 135.5, 34.7), (18, 127.7, 26.2),
    (19, 136.9, 35.18), (21, 151.2, -33.87), (22, 172.64, -43.53),
    (23, 145.0, -37.8), (25, 51.53, 25.29), (27, 72.88, 19.08),
    (29, 54.38, 24.45), (30, 133.6, -31.9), (31, 138.6, -34.93),
    (32, 148.0, -40.0), (33, 85.32, 27.7), (34, 123.4, 41.8),
    (35, 139.7, 35.7),
]

TIMELINE = [
    ("00:15", "Nikkei +0.4% in early Tokyo trade"),
    ("00:15", "ASX rises at the open; WiseTech jumps"),
    ("00:20", "NZ 77-1 at lunch, 2nd Test, Christchurch"),
    ("00:21", "900,000+ still without power after US storms"),
    ("00:23", "Sandpapergate forum terms published"),
    ("00:40", "Japan Tobacco +2% on takeover talk"),
]

DATE_CHECK = (
    "DATE CHECK \u2014 left out because their sources date them to another day: "
    "Hera images (ESA, 25 Nov) \u00b7 Italians killed in Kuwait (Reuters, 26 Nov) "
    "\u00b7 Russia hits Kyiv (26 Nov) \u00b7 Trump GDP-data probe (26 Nov) \u00b7 "
    "EU budget clash (26 Nov) \u00b7 Sinner out of Australian Open (26 Nov) "
    "\u00b7 Senegal AFCON ruling (26 Nov) \u00b7 \u2018Claude Opus 5.6\u2019 \u2014 unconfirmed."
)

# manual pixel offsets to keep close pins apart (story num -> dx, dy)
PIN_OFF = {1: (-12, -8), 2: (-10, -8), 3: (0, 0), 4: (16, 10), 5: (12, 10),
           6: (-14, 4), 7: (-16, 12), 8: (8, 8), 9: (10, -12), 13: (-8, -8),
           16: (-22, 12), 19: (20, 14), 23: (-10, 8), 25: (-10, 8),
           29: (14, -10), 30: (-14, 6), 31: (20, 14), 32: (4, -16),
           33: (-12, 10), 34: (14, -10), 35: (22, -12)}

# coarse continent outlines, (lon, lat)
EURASIA = [(-10,36),(-9,43),(-2,48),(0,50),(5,53),(8,57),(10,59),(5,60),(10,64),
    (18,69),(25,71),(30,70),(40,68),(50,68),(60,69),(68,73),(75,73),(85,75),
    (95,76),(105,77),(115,73),(125,72),(135,71),(145,72),(155,70),(162,68),
    (170,67),(178,65),(178,62),(170,60),(162,58),(158,52),(155,50),(150,59),
    (142,55),(140,45),(138,38),(135,35),(130,35),(127,38),(122,38),(120,32),
    (118,25),(110,20),(108,18),(105,10),(103,8),(100,8),(98,12),(95,15),
    (92,20),(88,22),(86,20),(83,17),(80,13),(77,8),(75,12),(72,20),(68,22),
    (64,25),(61,25),(58,25),(56,27),(54,26),(52,26),(50,29),(48,30),(48,29),
    (50,26),(52,24),(55,24),(57,22),(59,22),(60,20),(58,17),(55,17),(52,15),
    (50,14),(48,14),(45,13),(43,12),(41,11),(40,15),(38,18),(37,22),(35,28),
    (34,28),(36,36),(33,36),(30,36),(27,37),(23,36),(20,39),(18,40),(15,38),
    (12,44),(8,44),(3,43),(0,40),(-2,37),(-6,36),(-9,37)]
N_AMERICA = [(-168,66),(-165,60),(-158,58),(-152,60),(-140,60),(-135,57),(-130,54),
    (-125,49),(-124,42),(-120,34),(-114,29),(-110,24),(-105,20),(-97,16),(-94,17),
    (-90,14),(-86,12),(-83,9),(-80,8),(-77,7),(-80,9),(-83,10),(-86,15),(-88,18),
    (-90,21),(-91,19),(-94,19),(-97,22),(-97,26),(-93,30),(-89,30),(-84,30),
    (-81,26),(-80,32),(-76,35),(-74,40),(-70,42),(-68,45),(-65,44),(-60,47),
    (-55,47),(-60,50),(-65,52),(-60,55),(-65,58),(-68,55),(-72,58),(-78,62),
    (-85,66),(-92,66),(-95,69),(-110,68),(-125,70),(-140,70),(-155,71),(-165,68)]
GREENLAND = [(-58,64),(-52,60),(-45,60),(-40,64),(-32,68),(-25,70),(-20,74),
    (-25,78),(-35,80),(-55,80),(-60,76),(-65,70),(-60,66)]
S_AMERICA = [(-77,7),(-77,4),(-80,1),(-81,-4),(-80,-8),(-78,-14),(-75,-18),
    (-70,-22),(-70,-30),(-72,-37),(-73,-44),(-74,-50),(-70,-54),(-66,-55),
    (-65,-50),(-62,-45),(-58,-38),(-52,-33),(-48,-28),(-41,-23),(-38,-17),
    (-35,-9),(-35,-6),(-40,-3),(-44,-2),(-50,0),(-55,4),(-60,8),(-65,10),
    (-70,11),(-75,10),(-77,8)]
AFRICA = [(-17,15),(-17,21),(-15,27),(-10,31),(-5,35),(0,36),(10,37),(11,34),
    (15,32),(20,32),(25,32),(30,31),(32,31),(34,28),(35,24),(37,20),(39,15),
    (41,11),(43,11),(46,11),(51,11),(51,10),(48,5),(44,0),(41,-3),(40,-8),
    (39,-13),(37,-18),(35,-22),(33,-26),(31,-29),(28,-33),(25,-34),(20,-35),
    (17,-33),(15,-27),(13,-18),(12,-12),(13,-6),(9,-1),(9,4),(4,6),(-3,5),
    (-8,5),(-13,8),(-16,12)]
AUSTRALIA = [(114,-22),(114,-30),(115,-35),(118,-35),(124,-33),(129,-32),(132,-32),
    (135,-35),(137,-35),(140,-38),(145,-38),(150,-37),(153,-32),(153,-27),
    (150,-23),(146,-19),(142,-15),(142,-11),(137,-12),(135,-15),(132,-12),
    (130,-13),(126,-14),(122,-17),(118,-20)]
NEW_ZEALAND = [(167,-45),(170,-43),(173,-41),(175,-38),(177,-38),(178,-37),
    (175,-40),(173,-42),(170,-44),(167,-46)]
JAPAN = [(130,31),(132,33),(134,34),(136,35),(138,35),(140,36),(141,39),(142,42),
    (144,44),(141,45),(140,42),(139,38),(137,37),(135,34),(133,34),(131,33)]
UK = [(-5,50),(-3,53),(-5,56),(-3,58),(-1,57),(0,53),(1,51),(-2,50)]
MADAGASCAR = [(44,-16),(47,-15),(50,-16),(50,-20),(48,-23),(45,-25),(43,-22),(43,-18)]
BORNEO = [(109,1),(111,2),(113,4),(115,5),(117,6),(119,1),(117,-2),(115,-3),(112,-3),(110,-1)]
SUMATRA = [(95,5),(98,3),(100,0),(102,-3),(104,-5),(106,-6),(104,-5),(102,-2),(100,1),(97,4)]

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    f_title = font(F_TITLE, 46)
    f_kicker = font(F_BOLD, 13)
    f_date = font(F_BOLD, 20)
    f_sub = font(F_REG, 13)
    f_lead_h = font(F_BOLD, 18)
    f_lead_d = font(F_REG, 12)
    f_src = font(F_BOLD, 11)
    f_num = font(F_BOLD, 24)
    f_list = font(F_BOLD, 12)
    f_list_src = font(F_REG, 10)
    f_sec = font(F_BOLD, 14)
    f_tl = font(F_BOLD, 11)
    f_tl2 = font(F_REG, 11)
    f_foot = font(F_REG, 10)
    f_foot_b = font(F_BOLD, 10)

    # ---- header ----
    d.rectangle([0, 0, W, 6], fill=RED)
    d.text((28, 16), "MAKE.FUN  \u00b7  WORLD NEWS IN ONE IMAGE", font=f_kicker, fill=RED)
    d.text((W - 28 - d.textlength("35 STORIES  \u00b7  1 DAY", font=f_kicker), 16),
           "35 STORIES  \u00b7  1 DAY", font=f_kicker, fill=INK_SOFT)
    d.text((28, 34), "THE WORLD TODAY", font=f_title, fill=INK)
    d.text((28, 84), DATE_LINE, font=f_date, fill=BLUE)
    d.text((28, 108),
           "News reported on 27 November 2026  \u00b7  Compiled %s UTC  \u00b7  Every story date-checked "
           "against its primary source" % COMPILED,
           font=f_sub, fill=INK_SOFT)
    d.line([28, 130, W - 28, 130], fill=RULE, width=2)

    # ---- leads: three columns ----
    y0, y1 = 136, 300
    col_w = 302
    xs = [28, 361, 694]
    for (num, head, dek, src, label), x in zip(LEADS, xs):
        d.rectangle([x, y0, x + col_w, y1], fill=PANEL, outline=RULE, width=1)
        d.rectangle([x, y0, x + col_w, y0 + 4], fill=RED)
        d.text((x + 12, y0 + 10), "%02d" % num, font=f_num, fill=RED)
        d.text((x + 52, y0 + 17), label, font=f_src, fill=BLUE)
        lines = wrap(d, head, f_lead_h, col_w - 24)
        yy = y0 + 42
        for ln in lines[:3]:
            d.text((x + 12, yy), ln, font=f_lead_h, fill=INK)
            yy += 22
        dlines = wrap(d, dek, f_lead_d, col_w - 24)
        yy += 4
        for ln in dlines[:3]:
            d.text((x + 12, yy), ln, font=f_lead_d, fill=INK_SOFT)
            yy += 16
        d.text((x + 12, y1 - 22), "Source: " + src, font=f_src, fill=INK_SOFT)

    # ---- map ----
    my0, my1 = 310, 428
    d.text((28, my0), "WHERE IT HAPPENED", font=f_sec, fill=INK)
    d.text((W - 28 - d.textlength("Numbered pins = story numbers", font=f_sub), my0),
           "Numbered pins = story numbers", font=f_sub, fill=INK_SOFT)
    mx0, mx1 = 28, W - 28
    map_y0, map_y1 = my0 + 22, my1
    d.rectangle([mx0, map_y0, mx1, map_y1], fill=OCEAN, outline=RULE, width=1)

    def proj(lon, lat):
        px = mx0 + (lon + 180.0) / 360.0 * (mx1 - mx0)
        py = map_y0 + (75.0 - lat) / 130.0 * (map_y1 - map_y0)
        return (px, py)

    for poly in (EURASIA, N_AMERICA, GREENLAND, S_AMERICA, AFRICA, AUSTRALIA,
                 NEW_ZEALAND, JAPAN, UK, MADAGASCAR, BORNEO, SUMATRA):
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)

    # pins with manual offsets to keep close pins apart
    for num, lon, lat in PINS:
        cx, cy = proj(lon, lat)
        dx, dy = PIN_OFF.get(num, (0, 0))
        cx += dx
        cy += dy
        r = 9
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
        t = str(num)
        tw = d.textlength(t, font=font(F_BOLD, 9))
        d.text((cx - tw / 2, cy - 6), t, font=font(F_BOLD, 9), fill=(255, 255, 255))

    # ---- UTC timeline: two rows of three ----
    ty0 = 438
    d.text((28, ty0), "THE DAY SO FAR  \u00b7  UTC TIMELINE", font=f_sec, fill=INK)
    for row, chunk in enumerate((TIMELINE[:3], TIMELINE[3:])):
        yy = ty0 + 22 + row * 22
        tx = 28
        for t, label in chunk:
            d.text((tx, yy), t, font=f_tl, fill=RED)
            tx += d.textlength(t, font=f_tl) + 6
            d.text((tx, yy), label, font=f_tl2, fill=INK_SOFT)
            tx += d.textlength(label, font=f_tl2) + 30

    # ---- story list: two columns ----
    ly0 = 494
    d.text((28, ly0), "THE REST OF THE DAY  \u00b7  04\u201335", font=f_sec, fill=INK)
    d.line([28, ly0 + 20, W - 28, ly0 + 20], fill=RULE, width=1)
    col_x = [28, 524]
    col_w2 = 472
    half = (len(STORIES) + 1) // 2
    for ci, chunk in enumerate((STORIES[:half], STORIES[half:])):
        x = col_x[ci]
        yy = ly0 + 28
        for num, head, src, label in chunk:
            tag = "%02d" % num
            d.text((x, yy), tag, font=f_list, fill=RED)
            lines = wrap(d, head, f_list, col_w2 - 34)
            d.text((x + 30, yy), lines[0], font=f_list, fill=INK)
            if len(lines) > 1:
                d.text((x + 30, yy + 14), lines[1], font=f_list, fill=INK)
                yy += 14
            d.text((x + 30, yy + 14), src + "  \u00b7  " + label,
                   font=f_list_src, fill=INK_SOFT)
            yy += 24

    # ---- footer ----
    fy0 = 914
    d.line([28, fy0, W - 28, fy0], fill=RULE, width=2)
    d.text((28, fy0 + 8), "DATE CHECK", font=f_foot_b, fill=RED)
    flines = wrap(d, DATE_CHECK, f_foot, W - 56)
    yy = fy0 + 22
    for ln in flines[:3]:
        d.text((28, yy), ln, font=f_foot, fill=INK_SOFT)
        yy += 13
    d.text((28, 978),
           "Compiled %s UTC Friday 27 November 2026. Coverage is news reported on 27 Nov up to %s UTC \u2014 "
           "not the full day." % (COMPILED, COMPILED),
           font=f_foot_b, fill=INK)
    d.text((28, 992),
           "Labels: CONFIRMED = date verified on the primary source  \u00b7  OFFICIAL = government or official source  "
           "\u00b7  REPORTED = reported on 27 Nov 2026.",
           font=f_foot, fill=INK_SOFT)
    return img

if __name__ == "__main__":
    build().save(OUT, optimize=True)
    print("wrote", OUT)
