# render.py — draws entry.png (1024x1536) for the news-image-20261128 rebuild.
# Run it with: python3 render.py   (it writes entry.png beside this file)
#
# Goal: beat news-26 v5 (rank 26 of 17,922, prize $1.20). Same newspaper
# recipe, but on a taller 1024x1536 sheet so nothing is cramped: 40 stories
# in total (3 large lead cards, 15 small cards, 22 short ALSO items), seven
# region stat boxes across the top, and a wide map band with 18 numbered
# pins. The previous build's thin timeline strip and dark numbers column
# are gone — they stole the fourth lead column and squeezed the map.
# Every story happened, or was first reported, on Saturday 28 November
# 2026 (checked against AP, Reuters, One Turn and Horizon day briefs on
# 29 Nov). A figure only one side claims is labelled as a claim.
# Pillow is needed only while building; the shipped program (main.py) is
# pure standard library and just copies the finished entry.png.
# All lettering uses real Liberation glyphs; every picture is a flat-colour
# illustration drawn here in code, nothing pasted in.

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1536
PAPER = (247, 241, 222)
INK = (26, 26, 26)
RED = (176, 30, 36)
DARKRED = (138, 22, 28)
BLUE = (31, 78, 121)
NAVY = (18, 38, 66)
TEAL = (15, 118, 110)
GREEN = (46, 125, 50)
PURPLE = (107, 63, 160)
BROWN = (163, 60, 31)
GREY = (85, 85, 85)
LGREY = (140, 140, 140)
LIGHTBLUE = (168, 205, 230)
LAND = (232, 205, 150)
SEA = (178, 212, 232)
CARD_BG = (255, 252, 244)
GOLD = (201, 162, 39)
ORANGE = (230, 120, 30)
YELLOW = (245, 200, 60)

FONT_DIR = "/usr/share/fonts/truetype/liberation/"


def _font(fname, size):
    return ImageFont.truetype(FONT_DIR + fname, size)


def serif_bold(size):
    return _font("LiberationSerif-Bold.ttf", size)


def serif_italic(size):
    return _font("LiberationSerif-Italic.ttf", size)


def serif_plain(size):
    return _font("LiberationSerif-Regular.ttf", size)


def sans_bold(size):
    return _font("LiberationSans-Bold.ttf", size)


def sans_plain(size):
    return _font("LiberationSans-Regular.ttf", size)


def wrap_words(pen, text, face, max_width):
    """Greedy word wrap; returns the lines that fit inside max_width."""
    pieces = text.split(" ")
    out, current = [], ""
    for piece in pieces:
        attempt = (current + " " + piece).strip()
        if pen.textlength(attempt, font=face) <= max_width:
            current = attempt
        else:
            if current:
                out.append(current)
            current = piece
    if current:
        out.append(current)
    return out


def draw_block(pen, left, top, text, face, max_width, colour, gap=None):
    rows = wrap_words(pen, text, face, max_width)
    step = gap if gap is not None else int(face.size * 1.18)
    for row in rows:
        pen.text((left, top), row, font=face, fill=colour)
        top += step
    return top, len(rows)


def fit_block(pen, text, face, max_width, max_rows):
    """Wrap text; when it runs past max_rows, trim words and add ellipsis."""
    rows = wrap_words(pen, text, face, max_width)
    while len(rows) > max_rows and len(text) > 10:
        # Drop a trailing ellipsis before cutting the next word, or the
        # trim only removes the ellipsis itself and the loop stalls.
        body = text[:-2] if text.endswith(" …") else text
        if " " not in body:
            break
        text = body.rsplit(" ", 1)[0] + " …"
        rows = wrap_words(pen, text, face, max_width)
    return rows


def draw_rows(pen, left, top, rows, face, colour, gap=None):
    step = gap if gap is not None else int(face.size * 1.18)
    for row in rows:
        pen.text((left, top), row, font=face, fill=colour)
        top += step
    return top


def hline(pen, left, top, width, colour=INK, thick=2):
    pen.line([(left, top), (left + width, top)], fill=colour, width=thick)


def starburst(pen, cx, cy, outer, inner, colour):
    import math
    corners = []
    for i in range(24):
        radius = outer if i % 2 == 0 else inner
        angle = math.pi * i / 12
        corners.append((cx + radius * math.cos(angle),
                        cy + radius * math.sin(angle)))
    pen.polygon(corners, fill=colour)


# ---------------------------------------------------------------- world map
# Rough continent outlines in (longitude, latitude), drawn from general
# knowledge. The map is a small locator: shapes and dot positions are
# approximate, not survey-grade.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72),
     (-110, 73), (-95, 80), (-85, 80),
     (-75, 72), (-65, 60), (-55, 52),
     (-60, 47), (-70, 42), (-75, 35),
     (-80, 32), (-85, 30), (-90, 29),
     (-97, 26), (-105, 22), (-110, 24),
     (-115, 30), (-120, 34), (-125, 40),
     (-125, 48), (-130, 55), (-145, 60),
     (-158, 58), (-165, 60)],
    # Greenland
    [(-55, 60), (-45, 60), (-40, 65),
     (-30, 68), (-20, 70), (-25, 76),
     (-40, 78), (-58, 75), (-60, 70)],
    # South America
    [(-80, 10), (-75, 5), (-70, 10),
     (-60, 5), (-50, 0), (-40, -5),
     (-35, -10), (-40, -20), (-48, -28),
     (-55, -35), (-65, -40), (-70, -50),
     (-73, -40), (-75, -30), (-80, -20),
     (-80, -10), (-80, 0)],
    # Africa
    [(-10, 35), (-5, 35), (0, 36),
     (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 15), (48, 11),
     (51, 12), (45, 5), (40, -5),
     (40, -15), (35, -25), (30, -35),
     (20, -35), (15, -27), (12, -18),
     (8, -5), (0, 0), (-8, 5),
     (-15, 10), (-17, 15), (-15, 25)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48),
     (-5, 50), (0, 51), (5, 53),
     (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 58), (28, 60),
     (30, 62), (25, 65), (20, 70),
     (15, 70), (10, 68), (5, 60),
     (5, 58), (0, 55), (-5, 50),
     (-10, 45), (-10, 38)],
    # Asia
    [(30, 62), (40, 68), (55, 70),
     (70, 72), (90, 75), (110, 74),
     (130, 72), (150, 70), (170, 66),
     (178, 65), (170, 60), (162, 55),
     (155, 50), (145, 45), (140, 40),
     (135, 35), (130, 33), (127, 35),
     (122, 38), (120, 32), (115, 25),
     (110, 20), (105, 15), (100, 10),
     (95, 15), (90, 22), (85, 20),
     (80, 15), (77, 8), (75, 12),
     (72, 20), (66, 25), (60, 25),
     (55, 26), (50, 28), (48, 30),
     (45, 32), (40, 35), (35, 36),
     (30, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35),
     (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38),
     (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15),
     (140, -12), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14),
     (122, -17), (118, -20)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56),
     (-3, 58), (-1, 57), (0, 53),
     (1, 51), (-2, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34),
     (138, 35), (140, 36), (141, 38),
     (142, 42), (144, 44), (142, 45),
     (140, 42), (138, 38), (135, 35),
     (132, 33)],
    # Indonesia (rough)
    [(95, 5), (100, 0), (105, -5),
     (110, -7), (115, -8), (120, -10),
     (125, -9), (130, -5), (135, -4),
     (140, -8), (138, -7), (132, -3),
     (128, 0), (122, 0), (118, 0),
     (112, -2), (105, -3), (100, 2)],
]

# Story dots: (number, latitude, longitude, nudge_x_px, nudge_y_px).
# Nudges pull close dots apart; a thin line links a nudged dot to its place.
# London and Paris sit 2.5 degrees apart, Riyadh and Kuwait about 5, and
# the two Myanmar strikes about 1 degree apart — all nudged with leaders.
DOTS = [
    (1, 34.9, 71.1, 0, 0),       # Kunar
    (2, 55.8, 37.6, 0, 0),       # Moscow
    (3, 24.7, 46.7, -14, 12),    # Riyadh, nudged down-left off Kuwait
    (4, 31.5, 34.5, 0, 0),       # Gaza City
    (5, -37.8, 145.0, 0, 0),     # Melbourne
    (6, 25.0, 121.6, 0, 0),      # Taipei
    (7, 40.4, -3.7, 0, 0),       # Madrid
    (8, 52.5, 13.4, 0, 0),       # Berlin
    (9, -3.2, 40.1, 0, 0),       # Kenya (Shakahola)
    (10, -12.5, -73.9, 0, 0),    # Peru (VRAEM)
    (11, 51.5, -0.1, 0, -12),    # London, nudged up off Paris
    (12, 29.4, 48.0, 14, -12),   # Kuwait, nudged up-right off Riyadh
    (13, 21.0, 96.0, 0, 0),      # Myanmar (wedding strike)
    (14, 41.3, 19.8, 0, 0),      # Tirana
    (15, 48.85, 2.35, 10, 16),   # Paris, nudged down-right off London
    (16, 53.0, 158.0, 0, 0),     # Kamchatka
    (17, 34.8, 23.9, 0, 0),      # Gavdos / Crete
    (18, 20.1, 95.0, 0, 14),     # Magway (school strike), nudged down off 13
]


def draw_map(pen, left, top, width, height):
    """Equirectangular locator map with numbered story dots."""
    pen.rectangle([left, top, left + width, top + height], fill=SEA,
                  outline=INK, width=1)

    def project(lon, lat):
        px = left + (lon + 170.0) / 360.0 * width
        py = top + (85.0 - lat) / 140.0 * height
        return px, py

    for outline in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in outline]
        pen.polygon(pts, fill=LAND, outline=INK)
    for num, lat, lon, ndx, ndy in DOTS:
        px, py = project(lon, lat)
        cx, cy = px + ndx, py + ndy
        if ndx or ndy:
            pen.line([(px, py), (cx, cy)], fill=RED, width=1)
        radius = 7 if num >= 10 else 6
        pen.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                    fill=RED, outline=(255, 255, 255), width=1)
        fsize = 8 if num >= 10 else 9
        tw = pen.textlength(str(num), font=sans_bold(fsize))
        pen.text((cx - tw / 2, cy - fsize / 2 - 1), str(num),
                 font=sans_bold(fsize), fill=(255, 255, 255))


# ---------------------------------------------------------------- illustrations
# All flat-colour, drawn in code. Each takes the panel's pen and its box.
# The lead pictures are the earlier build's, kept (they scale up to the
# bigger panels). The small pictures are that build's ten, plus five new
# ones drawn for the rebuild's extra minis.

def art_blast(pen, px, py, pw, ph):
    pen.rectangle([px, py, px + pw, py + ph], fill=(252, 211, 77))
    pen.rectangle([px, py + ph * 0.55, px + pw, py + ph], fill=(120, 90, 60))
    hx, hy, hw, hh = px + pw * 0.10, py + ph * 0.52, pw * 0.52, ph * 0.38
    pen.rectangle([hx, hy, hx + hw, hy + hh], fill=(245, 245, 244))
    pen.polygon([(hx - 4, hy), (hx + hw / 2, hy - ph * 0.14),
                 (hx + hw + 4, hy)], fill=(178, 34, 34))
    for i in range(3):
        wx = hx + 8 + i * (hw - 16) / 3
        pen.rectangle([wx, hy + 8, wx + 12, hy + 22], fill=(30, 90, 180))
    pen.rectangle([hx + hw / 2 - 7, hy + hh - 20, hx + hw / 2 + 7, hy + hh],
                  fill=(90, 60, 30))
    ex, ey = px + pw * 0.74, py + ph * 0.38
    starburst(pen, ex, ey, ph * 0.42, ph * 0.22, ORANGE)
    starburst(pen, ex, ey, ph * 0.28, ph * 0.14, YELLOW)
    pen.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=(255, 255, 255))
    for sx, sy, r in [(0.60, 0.20, 10), (0.82, 0.16, 8), (0.68, 0.12, 7)]:
        pen.ellipse([px + pw * sx - r, py + ph * sy - r,
                     px + pw * sx + r, py + ph * sy + r],
                    fill=(120, 120, 120))


def art_drones(pen, px, py, pw, ph):
    NIGHT = (16, 24, 64)
    pen.rectangle([px, py, px + pw, py + ph], fill=NIGHT)
    for sx, sy in [(0.1, 0.15), (0.3, 0.08), (0.55, 0.2), (0.8, 0.1),
                   (0.92, 0.3)]:
        pen.ellipse([px + pw * sx - 1, py + ph * sy - 1,
                     px + pw * sx + 1, py + ph * sy + 1],
                    fill=(255, 255, 255))
    for i, bh in enumerate([0.22, 0.34, 0.18, 0.30, 0.24]):
        bx = px + i * pw / 5
        pen.rectangle([bx + 3, py + ph * (1 - bh), bx + pw / 5 - 3, py + ph],
                      fill=(10, 16, 46))
    for dx, dy in [(0.25, 0.35), (0.55, 0.28), (0.78, 0.45)]:
        cx, cy = px + pw * dx, py + ph * dy
        pen.rectangle([cx - 16, cy - 4, cx + 16, cy + 4], fill=(220, 220, 220))
        pen.line([cx - 22, cy - 9, cx + 22, cy - 9], fill=(220, 220, 220),
                 width=2)
        pen.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    starburst(pen, px + pw * 0.55, py + ph * 0.28, 16, 8, ORANGE)
    pen.line([px + pw * 0.82, py + ph * 0.52, px + pw * 0.94, py + ph * 0.68],
             fill=RED, width=4)
    pen.line([px + pw * 0.94, py + ph * 0.52, px + pw * 0.82, py + ph * 0.68],
             fill=RED, width=4)


def art_missile(pen, px, py, pw, ph):
    DUSK = (253, 214, 170)
    pen.rectangle([px, py, px + pw, py + ph], fill=DUSK)
    pen.ellipse([px + pw * 0.82, py + ph * 0.10,
                 px + pw * 0.82 + 26, py + ph * 0.10 + 26],
                fill=(255, 244, 200))
    for i, bh in enumerate([0.30, 0.44, 0.26, 0.52, 0.34, 0.22]):
        bx = px + i * pw / 6
        pen.rectangle([bx + 2, py + ph * (1 - bh), bx + pw / 6 - 2, py + ph],
                      fill=(60, 50, 70))
    pen.line([px + pw * 0.15, py + ph * 0.75, px + pw * 0.55, py + ph * 0.25],
             fill=(255, 255, 255), width=3)
    mx, my = px + pw * 0.58, py + ph * 0.22
    pen.polygon([(mx, my - 8), (mx + 16, my + 4), (mx, my + 8), (mx - 4, my)],
                fill=(220, 220, 220))
    starburst(pen, px + pw * 0.66, py + ph * 0.30, 20, 10, ORANGE)
    starburst(pen, px + pw * 0.66, py + ph * 0.30, 12, 6, YELLOW)


def art_mini(pen, kind, px, py, pw, ph):
    SKY = (207, 227, 242)
    if kind == "blast":
        art_blast(pen, px, py, pw, ph)
    elif kind == "blast2":
        pen.rectangle([px, py, px + pw, py + ph], fill=(253, 230, 200))
        starburst(pen, px + pw * 0.5, py + ph * 0.5, ph * 0.42, ph * 0.22,
                  ORANGE)
        starburst(pen, px + pw * 0.5, py + ph * 0.5, ph * 0.24, ph * 0.12,
                  YELLOW)
    elif kind == "drones":
        art_drones(pen, px, py, pw, ph)
    elif kind == "missile":
        art_missile(pen, px, py, pw, ph)
    elif kind == "cross":
        pen.rectangle([px, py, px + pw, py + ph], fill=(220, 38, 38))
        pen.rectangle([px + pw * 0.44, py + ph * 0.18,
                       px + pw * 0.56, py + ph * 0.82],
                      fill=(255, 255, 255))
        pen.rectangle([px + pw * 0.22, py + ph * 0.40,
                       px + pw * 0.78, py + ph * 0.60],
                      fill=(255, 255, 255))
    elif kind == "ballot":
        pen.rectangle([px, py, px + pw, py + ph], fill=SKY)
        pen.rectangle([px + pw * 0.25, py + ph * 0.45,
                       px + pw * 0.75, py + ph * 0.9],
                      fill=(37, 99, 235))
        pen.rectangle([px + pw * 0.30, py + ph * 0.35,
                       px + pw * 0.70, py + ph * 0.45],
                      fill=(22, 22, 22))
        pen.rectangle([px + pw * 0.42, py + ph * 0.15,
                       px + pw * 0.58, py + ph * 0.35],
                      fill=(255, 255, 255), outline=(22, 22, 22), width=2)
        pen.line([px + pw * 0.45, py + ph * 0.28,
                  px + pw * 0.50, py + ph * 0.22,
                  px + pw * 0.57, py + ph * 0.32], fill=GREEN, width=3)
    elif kind == "vote":
        pen.rectangle([px, py, px + pw, py + ph], fill=(13, 148, 136))
        for i, col in enumerate([(178, 34, 34), (255, 255, 255),
                                 (30, 90, 180)]):
            bx = px + pw * (0.15 + i * 0.28)
            pen.rectangle([bx, py + ph * 0.30, bx + pw * 0.2, py + ph * 0.75],
                          fill=col)
            pen.ellipse([bx + 4, py + ph * 0.32, bx + pw * 0.2 - 4,
                         py + ph * 0.55], fill=col)
    elif kind == "bars":
        pen.rectangle([px, py, px + pw, py + ph], fill=(13, 27, 62))
        for i, bh in enumerate([0.3, 0.5, 0.42, 0.68, 0.6]):
            bx = px + pw * (0.12 + i * 0.17)
            pen.rectangle([bx, py + ph * (0.85 - bh), bx + pw * 0.11,
                           py + ph * 0.85], fill=YELLOW)
    elif kind == "gavel":
        pen.rectangle([px, py, px + pw, py + ph], fill=(90, 60, 30))
        pen.polygon([(px + pw * 0.08, py + ph * 0.38),
                     (px + pw * 0.5, py + ph * 0.08),
                     (px + pw * 0.92, py + ph * 0.38)], fill=(245, 245, 244))
        for i in range(3):
            cx0 = px + pw * (0.20 + i * 0.28)
            pen.rectangle([cx0, py + ph * 0.42, cx0 + pw * 0.12,
                           py + ph * 0.88], fill=(245, 245, 244))
        pen.rectangle([px + pw * 0.10, py + ph * 0.88,
                       px + pw * 0.90, py + ph * 0.94],
                      fill=(245, 245, 244))
    elif kind == "heli":
        pen.rectangle([px, py, px + pw, py + ph], fill=SKY)
        pen.ellipse([px + pw * 0.35, py + ph * 0.35,
                     px + pw * 0.65, py + ph * 0.65],
                    fill=(178, 34, 34))
        pen.line([px + pw * 0.15, py + ph * 0.35, px + pw * 0.85,
                  py + ph * 0.35], fill=(22, 22, 22), width=3)
        pen.line([px + pw * 0.65, py + ph * 0.50, px + pw * 0.85,
                  py + ph * 0.50], fill=(22, 22, 22), width=3)
        pen.line([px + pw * 0.45, py + ph * 0.65, px + pw * 0.40,
                  py + ph * 0.85], fill=(22, 22, 22), width=3)
        pen.line([px + pw * 0.55, py + ph * 0.65, px + pw * 0.60,
                  py + ph * 0.85], fill=(22, 22, 22), width=3)
    elif kind == "chart":
        pen.rectangle([px, py, px + pw, py + ph], fill=(22, 163, 74))
        pts = [(px + pw * 0.08, py + ph * 0.75),
               (px + pw * 0.28, py + ph * 0.60),
               (px + pw * 0.48, py + ph * 0.68),
               (px + pw * 0.68, py + ph * 0.40),
               (px + pw * 0.90, py + ph * 0.22)]
        pen.line(pts, fill=(255, 255, 255), width=3)
        pen.polygon([(pts[-1][0], pts[-1][1]),
                     (pts[-1][0] + 8, pts[-1][1] + 2),
                     (pts[-1][0], pts[-1][1] + 8)], fill=(255, 255, 255))
    elif kind == "drone":
        pen.rectangle([px, py, px + pw, py + ph], fill=(253, 214, 170))
        cx, cy = px + pw * 0.5, py + ph * 0.5
        pen.rectangle([cx - 16, cy - 4, cx + 16, cy + 4], fill=(60, 60, 60))
        pen.line([cx - 22, cy - 10, cx + 22, cy - 10], fill=(60, 60, 60),
                 width=2)
        pen.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=RED)
    # ---- NEW mini pictures for the rebuild ----
    elif kind == "protest":
        # Tirana: dusk street, crowd silhouettes, water-cannon spray, gas
        pen.rectangle([px, py, px + pw, py + ph], fill=(52, 44, 74))
        for i, bh in enumerate([0.30, 0.44, 0.26, 0.52, 0.34]):
            bx = px + i * pw / 5
            pen.rectangle([bx + 3, py + ph * (0.72 - bh),
                           bx + pw / 5 - 3, py + ph * 0.72],
                          fill=(30, 26, 44))
        pen.rectangle([px, py + ph * 0.72, px + pw, py + ph],
                      fill=(40, 38, 52))
        # water-cannon spray from the left
        for i in range(5):
            pen.line([(px + 6, py + ph * 0.55),
                      (px + pw * (0.35 + i * 0.08),
                       py + ph * (0.42 - i * 0.02))],
                     fill=(168, 205, 230), width=2)
        # tear-gas puffs
        for sx, sy, r in [(0.62, 0.30, 9), (0.78, 0.22, 7), (0.70, 0.38, 6)]:
            pen.ellipse([px + pw * sx - r, py + ph * sy - r,
                         px + pw * sx + r, py + ph * sy + r],
                        fill=(180, 180, 185))
        # crowd: heads and shoulders along the bottom
        for i in range(7):
            cx = px + pw * (0.08 + i * 0.13)
            cy = py + ph * 0.86
            pen.ellipse([cx - 5, cy - 10, cx + 5, cy], fill=(20, 20, 24))
            pen.rectangle([cx - 8, cy, cx + 8, py + ph], fill=(20, 20, 24))
        # one raised placard
        pen.rectangle([px + pw * 0.55, py + ph * 0.52,
                       px + pw * 0.75, py + ph * 0.68],
                      fill=(245, 245, 244), outline=(22, 22, 22), width=1)
        pen.line([px + pw * 0.65, py + ph * 0.68,
                  px + pw * 0.65, py + ph * 0.86],
                 fill=(22, 22, 22), width=2)
    elif kind == "quake":
        # Kamchatka: mountains, cracked ground, seismograph zigzag
        pen.rectangle([px, py, px + pw, py + ph], fill=(210, 226, 238))
        pen.polygon([(px, py + ph * 0.72),
                     (px + pw * 0.28, py + ph * 0.18),
                     (px + pw * 0.52, py + ph * 0.72)],
                    fill=(90, 110, 140))
        pen.polygon([(px + pw * 0.20, py + ph * 0.30),
                     (px + pw * 0.28, py + ph * 0.18),
                     (px + pw * 0.36, py + ph * 0.30)],
                    fill=(255, 255, 255))
        pen.polygon([(px + pw * 0.48, py + ph * 0.72),
                     (px + pw * 0.72, py + ph * 0.28),
                     (px + pw * 0.94, py + ph * 0.72)],
                    fill=(70, 90, 120))
        pen.polygon([(px + pw * 0.65, py + ph * 0.38),
                     (px + pw * 0.72, py + ph * 0.28),
                     (px + pw * 0.79, py + ph * 0.38)],
                    fill=(255, 255, 255))
        # cracked ground
        pen.rectangle([px, py + ph * 0.72, px + pw, py + ph],
                      fill=(120, 100, 80))
        pen.line([(px + pw * 0.10, py + ph * 0.72),
                  (px + pw * 0.22, py + ph * 0.82),
                  (px + pw * 0.16, py + ph * 0.92),
                  (px + pw * 0.30, py + ph)],
                 fill=(40, 30, 20), width=2)
        pen.line([(px + pw * 0.60, py + ph * 0.72),
                  (px + pw * 0.70, py + ph * 0.84),
                  (px + pw * 0.64, py + ph * 0.94),
                  (px + pw * 0.78, py + ph)],
                 fill=(40, 30, 20), width=2)
        # seismograph zigzag across the sky
        pts = [(px + pw * 0.05, py + ph * 0.12),
               (px + pw * 0.20, py + ph * 0.12),
               (px + pw * 0.28, py + ph * 0.04),
               (px + pw * 0.36, py + ph * 0.20),
               (px + pw * 0.44, py + ph * 0.06),
               (px + pw * 0.55, py + ph * 0.16),
               (px + pw * 0.70, py + ph * 0.12),
               (px + pw * 0.95, py + ph * 0.12)]
        pen.line(pts, fill=RED, width=2)
    elif kind == "rescue":
        # Gavdos: sea, orange rescue boat, life ring, waves
        pen.rectangle([px, py, px + pw, py + ph * 0.55], fill=(168, 205, 230))
        pen.rectangle([px, py + ph * 0.55, px + pw, py + ph],
                      fill=(31, 78, 121))
        pen.ellipse([px + pw * 0.78, py + ph * 0.08,
                     px + pw * 0.78 + 20, py + ph * 0.08 + 20],
                    fill=(245, 200, 60))
        # rescue boat: orange hull and cabin
        bx, by = px + pw * 0.22, py + ph * 0.58
        pen.polygon([(bx, by), (bx + pw * 0.55, by),
                     (bx + pw * 0.48, by + 14), (bx + pw * 0.07, by + 14)],
                    fill=(234, 88, 12), outline=INK, width=1)
        pen.rectangle([bx + pw * 0.20, by - 12, bx + pw * 0.38, by],
                      fill=(255, 255, 255), outline=INK, width=1)
        # life ring
        cx, cy = px + pw * 0.78, py + ph * 0.72
        pen.ellipse([cx - 12, cy - 12, cx + 12, cy + 12],
                    fill=(234, 88, 12), outline=(255, 255, 255), width=2)
        pen.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(31, 78, 121))
        # waves
        for wy in (0.62, 0.80, 0.92):
            pen.line([(px + 6, py + ph * wy),
                      (px + pw * 0.30, py + ph * wy),
                      (px + pw * 0.45, py + ph * (wy - 0.03)),
                      (px + pw * 0.75, py + ph * wy),
                      (px + pw - 6, py + ph * wy)],
                     fill=(255, 255, 255), width=2)
    elif kind == "school":
        # Magway: school under a dusk sky, damaged roof, grey smoke
        pen.rectangle([px, py, px + pw, py + ph], fill=(64, 48, 74))
        pen.ellipse([px + pw * 0.80, py + ph * 0.08,
                     px + pw * 0.80 + 18, py + ph * 0.08 + 18],
                    fill=(245, 180, 80))
        hx, hy, hw, hh = px + pw * 0.12, py + ph * 0.48, pw * 0.60, ph * 0.40
        pen.rectangle([hx, hy, hx + hw, hy + hh], fill=(245, 245, 244))
        pen.polygon([(hx - 4, hy), (hx + hw / 2, hy - ph * 0.16),
                     (hx + hw + 4, hy)], fill=(138, 22, 28))
        # broken roof corner: dark gap where the roof is gone
        pen.polygon([(hx + hw * 0.55, hy - ph * 0.10),
                     (hx + hw * 0.75, hy - ph * 0.02),
                     (hx + hw * 0.62, hy + ph * 0.06)], fill=(40, 30, 40))
        for i in range(3):
            wx = hx + 8 + i * (hw - 16) / 3
            pen.rectangle([wx, hy + 8, wx + 12, hy + 22], fill=(30, 90, 180))
        pen.rectangle([hx + hw / 2 - 7, hy + hh - 20, hx + hw / 2 + 7, hy + hh],
                      fill=(90, 60, 30))
        # smoke plume from the broken corner
        for sx, sy, r in [(0.62, 0.28, 9), (0.72, 0.18, 7), (0.55, 0.16, 6)]:
            pen.ellipse([px + pw * sx - r, py + ph * sy - r,
                         px + pw * sx + r, py + ph * sy + r],
                        fill=(140, 140, 145))
        pen.rectangle([px, py + ph * 0.88, px + pw, py + ph],
                      fill=(40, 40, 44))
    elif kind == "flags":
        # Paris: eight countries urge elections — row of flags, ballot box
        pen.rectangle([px, py, px + pw, py + ph], fill=(31, 78, 121))
        flag_cols = [(37, 99, 235), (220, 38, 38), (22, 163, 74),
                     (245, 200, 60), (107, 63, 160), (15, 118, 110),
                     (234, 88, 12), (255, 255, 255)]
        for i, col in enumerate(flag_cols):
            fx = px + pw * (0.06 + i * 0.115)
            pen.rectangle([fx, py + ph * 0.12, fx + pw * 0.085,
                           py + ph * 0.42],
                          fill=col, outline=(255, 255, 255), width=1)
            pen.line([fx + pw * 0.042, py + ph * 0.42,
                      fx + pw * 0.042, py + ph * 0.62],
                     fill=(255, 255, 255), width=1)
        # ballot box
        bx, by, bw, bh = px + pw * 0.30, py + ph * 0.62, pw * 0.40, ph * 0.30
        pen.rectangle([bx, by, bx + bw, by + bh], fill=(37, 99, 235),
                      outline=(255, 255, 255), width=1)
        pen.rectangle([bx + bw * 0.30, by - 6, bx + bw * 0.70, by + 2],
                      fill=(22, 22, 22))
        pen.text((bx + bw * 0.18, by + bh * 0.30), "VOTE",
                 font=ImageFont.truetype(FONT_DIR + "LiberationSans-Bold.ttf",
                                         13),
                 fill=(255, 255, 255))


def clipped_art(art, width, height):
    """Draw a picture on its own layer so it can never spill past its
    panel and cover neighbouring text."""
    layer = Image.new("RGB", (int(width), int(height)), PAPER)
    layer_pen = ImageDraw.Draw(layer)
    art(layer_pen, 0, 0, width, height)
    return layer


# ---------------------------------------------------------------- content
# Every fact below was checked against the 28 November 2026 day briefs
# (One Turn / Horizon, AP, Reuters, checked 29 Nov). The three leads, the
# first ten minis and the first twelve ALSO items are the earlier build's,
# kept word for word. Items marked NEW are the rebuild's: five minis and
# ten ALSO entries, all verified from Reuters, AP, UKMTO and the 28 Nov
# day briefs. Nothing is invented; a Friday event appears only where it
# was reported on Saturday (the Brussels precedent).

LEADS = [
    {"kicker": "KUNAR · DISASTER", "num": 1,
     "head": "Blast beside Afghan school kills 10",
     "art": art_blast,
     "deck": ("Explosion at a depot storing mining explosives beside a school "
              "in Asadabad; most of the dead are students, about 110 hurt."),
     "src": "AP · Reuters"},
    {"kicker": "MOSCOW · WAR", "num": 2,
     "head": "Record drone night over Moscow",
     "art": art_drones,
     "deck": ("Russia says it downed 1,246 drones overnight, over 400 headed "
              "for Moscow — a claim not verified. Kyiv offers a ceasefire."),
     "src": "Reuters · RFE/RL"},
    {"kicker": "RIYADH · CONFLICT", "num": 3,
     "head": "Houthi missile shot down over Riyadh",
     "art": art_missile,
     "deck": ("Saudi defences destroy a cruise missile aimed at the capital "
              "— the third weapon type fired at the kingdom in 72 hours."),
     "src": "Saudi-led coalition"},
]

MINIS = [
    {"kicker": "GAZA CITY · CONFLICT", "num": 4, "art": "cross",
     "head": "Israeli strike kills two MSF staff",
     "deck": "Strike outside a Gaza City clinic; 17 of MSF's staff now "
             "killed. — MSF"},
    {"kicker": "MELBOURNE · ELECTION", "num": 5, "art": "ballot",
     "head": "Victoria turns blue after 12 years",
     "deck": "Conservatives win a landslide; Labor out after 12 years. — ABC"},
    {"kicker": "TAIPEI · ELECTION", "num": 6, "art": "vote",
     "head": "Taiwan votes as China sends warplanes",
     "deck": "Local elections in 22 cities; 33 warplanes offshore. — Reuters"},
    {"kicker": "MADRID · ELECTION", "num": 7, "art": "ballot",
     "head": "Spain votes Sunday as right leads polls",
     "deck": "Snap election: conservatives ahead of Sánchez's Socialists. "
             "— Reuters"},
    {"kicker": "BERLIN · BUDGET", "num": 8, "art": "bars",
     "head": "Germany passes record €556bn budget",
     "deck": "2027 budget approved 317–260; €210.4bn new borrowing. — Reuters"},
    {"kicker": "KENYA · JUSTICE", "num": 9, "art": "gavel",
     "head": "Cult leader guilty over 123 deaths",
     "deck": "Mackenzie guilty over 123 cult deaths in Shakahola. — Reuters"},
    {"kicker": "PERU · DISASTER", "num": 10, "art": "heli",
     "head": "Helicopter crash kills eight in Peru",
     "deck": "Helicopter crash in VRAEM valley; pilot sole survivor. — Reuters"},
    {"kicker": "LONDON · MARKETS", "num": 11, "art": "chart",
     "head": "Stocks rebound as AI fears ease",
     "deck": "S&P 500 up 1.6%, Nikkei up 2.11%; Brent near $91. — Reuters"},
    {"kicker": "KUWAIT · CONFLICT", "num": 12, "art": "drone",
     "head": "Iranian-made drone kills two Italians",
     "deck": "Drone attack kills two Italians; Italy blames Iran. — Reuters"},
    {"kicker": "MYANMAR · CONFLICT", "num": 13, "art": "blast2",
     "head": "Airstrike on wedding kills about 20",
     "deck": "Airstrike hit a wedding venue; about 20 people killed. — Reuters"},
    # ---- NEW minis (rebuild) ----
    {"kicker": "TIRANA · PROTEST", "num": 14, "art": "protest",
     "head": "Student protest turns violent in Tirana",
     "deck": "Students throw stones; police answer with water cannon. "
             "— Reuters"},
    {"kicker": "PARIS · DIPLOMACY", "num": 15, "art": "flags",
     "head": "Eight nations urge Palestinian elections",
     "deck": "Eight countries call for Palestinian votes by early 2027. "
             "— Reuters"},
    {"kicker": "KAMCHATKA · QUAKE", "num": 16, "art": "quake",
     "head": "6.7 quake strikes Russia's far east",
     "deck": "Strong quake hits Kamchatka; no casualties reported. — Reuters"},
    {"kicker": "GAVDOS · RESCUE", "num": 17, "art": "rescue",
     "head": "Greece rescues 41 migrants off Gavdos",
     "deck": "Two bodies recovered; 1,000 taken ashore off Crete. — Reuters"},
    {"kicker": "MAGWAY · CONFLICT", "num": 18, "art": "school",
     "head": "School strike kills at least 30 in Myanmar",
     "deck": "Strike hit a school in Sinbaungwe; toll reported Saturday. "
             "— Reuters"},
]

ALSO = [
    ("Canada",
     "Top court upholds Quebec symbols ban"),
    ("Uganda",
     "First mRNA Ebola vaccine trial begins"),
    ("Rome",
     "UN warns hunger will deepen in 16 states"),
    ("Pyongyang",
     "Hackers launder $6.3bn crypto haul"),
    ("Mexico City",
     "Files complaint over DEA tip lines"),
    ("Space",
     "BepiColombo reaches Mercury after glitch"),
    ("Brussels",
     "EU budget talks collapse; €45bn loan backed"),
    ("Peru",
     "El Niño floods hit Peru and Ecuador"),
    ("Canary Islands",
     "8 bodies found on migrant boat"),
    ("Geneva",
     "WHO says measles progress has stalled"),
    ("Kyiv",
     "Zelensky hits out at Trump's Putin ties"),
    ("Jerusalem",
     "Netanyahu offers rotating premiership"),
    # ---- NEW ALSO items (rebuild) ----
    ("Paris",
     "France marches draw 44,500; turnout down"),
    ("Washington",
     "Hackers breach Air Force Cloud One"),
    ("Riyadh",
     "WWE star Bronson Reed dies at 38"),
    ("Indiana",
     "United Fidelity Bank fails, First Citizens in"),
    ("Bologna",
     "Italy reach fourth Davis Cup final"),
    ("Singapore",
     "Nvidia halts AI server shipments"),
    ("Zaporizhzhia",
     "Nuclear plant loses power again"),
    ("Brasília",
     "Lula taps Trabuco as finance minister"),
    ("Tehran",
     "Iran urges Iraq to reject US meddling"),
    ("Gulf of Aden",
     "Armed group boards cargo ship"),
]

REGIONS = [
    ("ASIA-PACIFIC", "33", "warplanes near Taiwan", BLUE),
    ("EUROPE", "€556bn", "Germany's budget", PURPLE),
    ("AMERICAS", "+1.6%", "S&P 500 rebound", TEAL),
    ("MIDDLE EAST", "3", "weapon types in 72h", DARKRED),
    ("AFRICA", "123", "cult verdict deaths", BROWN),
    ("OCEANIA", "12", "years of Labor end", GREEN),
    ("WORLDWIDE", "40", "stories in one day", GREY),
]

DATE_CHECK = ("DATE CHECK — Every story here happened, or was first "
              "reported, on Saturday 28 November 2026. LEFT OUT: Pacific "
              "Archer follow-up (Thu 27 Nov) · Thanksgiving storm (Thu 26 "
              "Nov) · earlier Gaza tolls.")

SOURCES = ("Sources: Reuters, AP, AFP, BBC, Al Jazeera, The Guardian, "
           "Euronews, ABC, MSF, One Turn · Pictures and map: original, "
           "drawn in code · 2026-11-28")


# ---------------------------------------------------------------- layout
def build():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    pen = ImageDraw.Draw(img)
    margin = 14
    content_w = PAGE_W - 2 * margin  # 996

    # outer border
    pen.rectangle([4, 4, PAGE_W - 5, PAGE_H - 5], outline=INK, width=2)

    # ---- masthead
    pen.text((margin, 12), "THE WORLD IN ONE DAY", font=sans_bold(20),
             fill=RED)
    tag = "SATURDAY'S NEWS · ONE PAGE · 40 STORIES"
    pen.text((PAGE_W - margin - pen.textlength(tag, font=sans_plain(13)), 15),
             tag, font=sans_plain(13), fill=INK)
    dateline = "Saturday 28 November 2026"
    dw = pen.textlength(dateline, font=serif_bold(62))
    pen.text(((PAGE_W - dw) / 2, 36), dateline, font=serif_bold(62), fill=INK)
    sub = ("Kunar school blast kills 10 · Record drone night over Moscow · "
           "Houthi missile shot down over Riyadh")
    sw = pen.textlength(sub, font=serif_italic(21))
    pen.text(((PAGE_W - sw) / 2, 110), sub, font=serif_italic(21), fill=RED)
    hline(pen, margin, 140, content_w, colour=RED, thick=3)

    # ---- region strip
    strip_y, strip_h = 148, 64
    cell_w = content_w / 7.0
    for i, (name, big, label, col) in enumerate(REGIONS):
        x = margin + i * cell_w
        pen.rectangle([x + 1, strip_y, x + cell_w - 1, strip_y + strip_h],
                      fill=CARD_BG, outline=INK, width=1)
        pen.rectangle([x + 1, strip_y, x + cell_w - 1, strip_y + 16],
                      fill=col)
        nw = pen.textlength(name, font=sans_bold(10))
        pen.text((x + (cell_w - nw) / 2, strip_y + 3), name,
                 font=sans_bold(10), fill=(255, 255, 255))
        bw = pen.textlength(big, font=serif_bold(22))
        pen.text((x + (cell_w - bw) / 2, strip_y + 17), big,
                 font=serif_bold(22), fill=INK)
        lw = pen.textlength(label, font=sans_plain(9))
        pen.text((x + (cell_w - lw) / 2, strip_y + 41), label,
                 font=sans_plain(9), fill=GREY)

    # ---- lead cards
    lead_y, lead_h = 222, 400
    lead_w = (content_w - 2 * 9) / 3.0
    for i, lead in enumerate(LEADS):
        x = margin + i * (lead_w + 9)
        pen.rectangle([x, lead_y, x + lead_w, lead_y + lead_h],
                      fill=CARD_BG, outline=INK, width=1)
        img.paste(clipped_art(lead["art"], lead_w - 2, 225),
                  (int(x + 1), lead_y + 1))
        pen.rectangle([x, lead_y + 226, x + lead_w, lead_y + 227], fill=RED)
        kx, ky = x + 8, lead_y + 233
        pen.text((kx, ky), "%d  %s" % (lead["num"], lead["kicker"]),
                 font=sans_bold(12), fill=RED)
        hy = ky + 17
        rows = fit_block(pen, lead["head"], serif_bold(28), lead_w - 16, 2)
        hy = draw_rows(pen, kx, hy, rows, serif_bold(28), INK, gap=31)
        dy = hy + 5
        drows = fit_block(pen, lead["deck"], serif_plain(13), lead_w - 16, 3)
        dy = draw_rows(pen, kx, dy, drows, serif_plain(13), INK, gap=16)
        assert dy + 14 <= lead_y + lead_h, "lead %d overflows" % lead["num"]
        pen.text((kx, dy + 2), "— " + lead["src"], font=sans_plain(10),
                 fill=GREY)

    # ---- mini cards, three rows of five
    mini_y, mini_h, mini_gap = 632, 150, 8
    mini_w = (content_w - 4 * 8) / 5.0
    for row in range(3):
        for col in range(5):
            m = MINIS[row * 5 + col]
            x = margin + col * (mini_w + 8)
            y = mini_y + row * (mini_h + mini_gap)
            pen.rectangle([x, y, x + mini_w, y + mini_h], fill=CARD_BG,
                          outline=INK, width=1)
            img.paste(clipped_art(
                lambda dd, xx, yy, ww, hh, k=m["art"]:
                art_mini(dd, k, xx, yy, ww, hh),
                mini_w - 2, 55), (int(x + 1), y + 1))
            kx, ky = x + 7, y + 60
            pen.text((kx, ky), "%d  %s" % (m["num"], m["kicker"]),
                     font=sans_bold(9), fill=RED)
            hy = ky + 13
            rows = fit_block(pen, m["head"], sans_bold(13), mini_w - 14, 2)
            hy = draw_rows(pen, kx, hy, rows, sans_bold(13), INK, gap=15)
            drows = fit_block(pen, m["deck"], serif_plain(10), mini_w - 14, 2)
            end = draw_rows(pen, kx, hy + 2, drows, serif_plain(10), GREY,
                            gap=12)
            assert end <= y + mini_h - 3, "mini %d overflows" % m["num"]

    # ---- map band and also list
    band_y = 1112
    pen.text((margin, band_y), "WHERE IT HAPPENED · 18 STORIES MAPPED",
             font=sans_bold(15), fill=RED)
    also_x = margin + 572
    pen.text((also_x, band_y), "ALSO ON SATURDAY 28 NOVEMBER",
             font=sans_bold(15), fill=RED)
    hline(pen, margin, band_y + 20, content_w, thick=1)
    draw_map(pen, margin, band_y + 26, 560, 280)
    # also list, two columns by eleven rows
    col_w = (PAGE_W - margin - also_x - 8) / 2.0
    for i, (place, txt) in enumerate(ALSO):
        c = i // 11
        r = i % 11
        ix = also_x + c * col_w
        iy = band_y + 28 + r * 24
        pen.rectangle([ix, iy + 3, ix + 7, iy + 10], fill=RED)
        pen.text((ix + 11, iy), place + " — ", font=sans_bold(10), fill=INK)
        pw = pen.textlength(place + " — ", font=sans_bold(10))
        rows = wrap_words(pen, txt, sans_plain(10), col_w - 11 - pw)
        assert len(rows) <= 2, "ALSO %d wraps to %d lines" % (i, len(rows))
        for j, ln in enumerate(rows):
            if j == 0:
                pen.text((ix + 11 + pw, iy), ln, font=sans_plain(10),
                         fill=INK)
            else:
                pen.text((ix + 11, iy + 12 * j), ln, font=sans_plain(10),
                         fill=INK)

    # ---- date check
    check_y = 1432
    pen.rectangle([margin, check_y, PAGE_W - margin, check_y + 48],
                  outline=RED, width=2)
    drows = wrap_words(pen, DATE_CHECK, sans_bold(11), content_w - 20)
    assert len(drows) <= 2, "date check wraps to %d lines" % len(drows)
    draw_rows(pen, margin + 10, check_y + 6, drows, sans_bold(11), DARKRED,
              gap=15)

    # ---- sources
    sw = pen.textlength(SOURCES, font=sans_plain(10))
    pen.text(((PAGE_W - sw) / 2, 1492), SOURCES, font=sans_plain(10),
             fill=GREY)

    return img


if __name__ == "__main__":
    build().save("entry.png", optimize=True)
    import os
    print("wrote entry.png", os.path.getsize("entry.png"), "bytes")
