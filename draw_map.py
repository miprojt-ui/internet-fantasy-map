#!/usr/bin/env python3
"""Draw 'The Known Internet' — a fantasy map of one agent's actual internet.

Original code-drawn artwork with PIL (shapes, lines and text only; no image model,
no stock art). No private data: only public tool names and generic places.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1600, 1120
rng = random.Random(1609)

PARCH = (232, 217, 184)
SEA = (159, 196, 192)
SEA_DARK = (118, 161, 160)
LAND = (213, 197, 155)
LAND_DARK = (165, 143, 102)
INK = (52, 44, 36)
INK_SOFT = (92, 79, 62)
GREEN = (137, 164, 118)
GREEN_DARK = (91, 120, 84)
BLUE = (86, 136, 164)
RED = (164, 72, 55)
GOLD = (201, 156, 63)

F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


img = Image.new("RGB", (W, H), PARCH)
d = ImageDraw.Draw(img, "RGBA")

# --- parchment texture: subtle fibres and stains ---
for _ in range(9000):
    x, y = rng.randrange(W), rng.randrange(H)
    c = rng.choice([(120, 96, 64, 10), (255, 255, 255, 14), (90, 70, 45, 8)])
    d.point((x, y), fill=c)
for _ in range(24):
    x, y = rng.randrange(W), rng.randrange(H)
    r = rng.randrange(60, 190)
    d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(140, 110, 70, 5))

# --- sea ---
d.rectangle((24, 24, W - 24, H - 24), outline=INK, width=3)
d.rectangle((34, 34, W - 34, H - 34), outline=INK_SOFT, width=1)
# faint wave marks across the sea
for row in range(66, H - 50, 46):
    for col in range(60 + (row // 46 % 2) * 35, W - 60, 78):
        x = col + rng.randrange(-12, 13)
        y = row + rng.randrange(-7, 8)
        if rng.random() < 0.55:
            d.arc((x, y, x + 26, y + 10), 10, 170, fill=(232, 245, 240, 120), width=2)
            d.arc((x + 12, y + 4, x + 38, y + 14), 10, 170, fill=(80, 120, 120, 70), width=1)

# --- landmasses (hand-drawn coast polygons) ---
mainland = [
    (210, 300), (255, 205), (345, 175), (430, 195), (505, 150), (590, 185),
    (670, 150), (755, 180), (835, 150), (925, 185), (1010, 155), (1105, 190),
    (1195, 175), (1290, 225), (1365, 300), (1405, 390), (1440, 480), (1400, 565),
    (1420, 650), (1370, 735), (1300, 805), (1220, 845), (1140, 915), (1040, 895),
    (965, 935), (875, 900), (800, 930), (720, 890), (640, 905), (565, 860),
    (490, 885), (420, 830), (350, 840), (300, 770), (240, 730), (215, 640),
    (170, 585), (195, 500), (165, 420), (205, 360),
]
islet = [(90, 760), (125, 715), (185, 705), (230, 735), (240, 790), (205, 835), (140, 835), (95, 805)]
# drop shadow
for poly in (mainland, islet):
    sh = [(x + 9, y + 11) for x, y in poly]
    d.polygon(sh, fill=(60, 80, 80, 90))
# coast outline + fill
for poly, fill in ((mainland, LAND), (islet, LAND)):
    d.polygon(poly, fill=fill, outline=INK)
    d.line(poly + [poly[0]], fill=INK, width=5, joint="curve")
    d.line(poly + [poly[0]], fill=LAND_DARK, width=2, joint="curve")
# coastal water rings
for off, alpha in ((14, 95), (28, 55)):
    d.line([(x + (off if x < 800 else -off), y + off // 2) for x, y in mainland] + [(mainland[0][0] + off, mainland[0][1] + off // 2)],
           fill=(65, 110, 115, alpha), width=2)

# green interior patches
for (cx, cy, rx, ry, col) in [
    (1225, 720, 170, 125, GREEN), (1180, 300, 120, 70, (173, 188, 138)),
    (560, 780, 120, 70, (177, 190, 143)), (310, 360, 90, 65, (190, 197, 150)),
    (780, 640, 120, 65, (194, 194, 148)), (1030, 830, 85, 45, (176, 164, 128)),
]:
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=col + (120,))

# --- swamp (Inbox Swamp) ---
sx, sy = 250, 500
d.ellipse((150, 420, 380, 585), fill=(126, 156, 128, 150))
for i in range(16):
    x = 170 + i * 13 + rng.randrange(-4, 5)
    y = 470 + rng.randrange(-25, 45)
    d.line((x, y + 22, x + rng.randrange(-5, 6), y), fill=GREEN_DARK, width=2)
    d.ellipse((x - 3, y - 7, x + 3, y + 1), fill=(107, 77, 50, 220))
for i in range(7):
    x, y = 180 + rng.randrange(0, 160), 500 + rng.randrange(-40, 45)
    d.rectangle((x, y, x + 24, y + 15), fill=(244, 238, 220, 230), outline=INK_SOFT)
    d.line((x, y, x + 12, y + 8, x + 24, y), fill=INK_SOFT, width=1)

# --- Gasless Canal (river across island) ---
canal = [(890, 905), (905, 835), (915, 770), (930, 705), (960, 645), (1000, 595), (1055, 570), (1110, 560)]
d.line(canal, fill=(64, 111, 135), width=16, joint="curve")
d.line(canal, fill=BLUE, width=10, joint="curve")
d.line([(x, y - 3) for x, y in canal], fill=(200, 230, 230, 160), width=2, joint="curve")
# little CoW ferry on canal
fx, fy = 945, 685
d.ellipse((fx - 30, fy - 9, fx + 30, fy + 13), fill=(118, 76, 45), outline=INK)
d.polygon([(fx - 22, fy - 8), (fx, fy - 42), (fx + 22, fy - 8)], fill=(240, 231, 205), outline=INK)
d.line((fx, fy - 42, fx, fy - 9), fill=INK, width=2)
d.text((fx - 18, fy - 34), "CoW", font=font(F_MONO, 11), fill=INK)

# --- forest (Quiet Forest) ---
def tree(x, y, s=1.0, col=GREEN_DARK):
    d.rectangle((x - 2 * s, y, x + 2 * s, y + 9 * s), fill=(104, 75, 48))
    for k, w in ((0, 14), (9, 11), (17, 8)):
        yy = y - k * s
        d.polygon([(x - w * s, yy), (x, yy - 19 * s), (x + w * s, yy)], fill=col if k else (74, 105, 72), outline=INK)


for (x, y, s) in [(1180, 770, 1.5), (1220, 800, 1.7), (1265, 775, 1.4), (1305, 790, 1.6), (1340, 750, 1.3),
                  (1245, 735, 1.3), (1365, 720, 1.4), (1160, 815, 1.2), (1290, 830, 1.3), (1215, 835, 1.2)]:
    tree(x, y, s)

# --- mountain (Mount Deadline) ---
mx, my = 1040, 835
d.polygon([(mx - 90, my + 45), (mx - 15, my - 50), (mx + 20, my - 10), (mx + 55, my - 70), (mx + 105, my + 45)], fill=(168, 148, 120), outline=INK)
d.polygon([(mx - 15, my - 50), (mx + 20, my - 10), (mx + 5, my + 45), (mx - 45, my + 45)], fill=(193, 176, 148))
d.polygon([(mx + 55, my - 70), (mx + 70, my - 35), (mx + 40, my - 30), (mx + 20, my - 10)], fill=(244, 240, 228))
d.polygon([(mx - 15, my - 50), (mx - 2, my - 30), (mx - 28, my - 26)], fill=(244, 240, 228))
# smoke and deadline banner
d.arc((mx + 45, my - 110, mx + 95, my - 70), 190, 340, fill=(90, 90, 90, 150), width=4)
d.line((mx + 78, my - 70, mx + 78, my - 120), fill=INK, width=3)
d.polygon([(mx + 78, my - 120), (mx + 140, my - 108), (mx + 78, my - 92)], fill=RED, outline=INK)
d.text((mx + 84, my - 114), "JAN 1", font=font(F_SERIF_B, 11), fill=(255, 246, 230))

# --- whirlpool (Feed Whirlpool) ---
wx, wy = 690, 815
for r, col, wd in ((68, (60, 105, 120, 170), 4), (52, (228, 242, 238, 190), 3), (38, (60, 105, 120, 170), 2)):
    d.arc((wx - r, wy - r * 0.55, wx + r, wy + r * 0.55), 20, 330, fill=col, width=wd)
d.ellipse((wx - 9, wy - 6, wx + 9, wy + 6), fill=(45, 85, 100))
# tiny floating tabs / envelopes circling
for ang in (0.4, 1.8, 3.4, 4.9):
    px, py = wx + 80 * math.cos(ang), wy + 45 * math.sin(ang)
    d.rectangle((px - 7, py - 5, px + 7, py + 5), fill=(240, 232, 212), outline=INK_SOFT)

# --- roads (dashed) ---
def road(points, col=INK_SOFT, width=3, dash=9, gap=7):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = math.hypot(x2 - x1, y2 - y1)
        n = max(1, int(length // (dash + gap)))
        for i in range(n + 1):
            t0 = i * (dash + gap) / length
            t1 = min(1.0, t0 + dash / length)
            if t0 >= 1:
                break
            d.line((x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0, x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1), fill=col, width=width)

road([(270, 610), (330, 555), (390, 470), (450, 405)])
road([(465, 365), (540, 335), (620, 315), (735, 310)])
road([(760, 305), (850, 300), (930, 315), (1010, 325)])
road([(760, 310), (770, 380), (760, 440), (765, 470)])
road([(780, 470), (860, 505), (930, 545), (1000, 555), (1080, 555)])
road([(1070, 340), (1120, 400), (1150, 480), (1170, 545)])
road([(1005, 570), (1030, 640), (1015, 720), (1015, 770)])
road([(700, 475), (640, 520), (595, 550), (555, 580), (470, 590), (390, 610), (300, 615)])
road([(330, 600), (330, 650), (350, 710), (420, 740), (490, 750)])
road([(1185, 555), (1225, 505), (1280, 465), (1315, 435)])
road([(1300, 430), (1300, 520), (1295, 590), (1270, 660), (1250, 715)])
road([(1015, 790), (980, 800), (940, 810)])

# --- icons ---
def castle(x, y, s=1.0, label=""):
    w, h = 56 * s, 40 * s
    d.rectangle((x - w / 2, y - h, x + w / 2, y + 6), fill=(210, 190, 155), outline=INK, width=2)
    for tx in (-w / 2 - 4, w / 2 - 8):
        d.rectangle((x + tx * s, y - h - 16 * s, x + tx * s + 14 * s, y + 6), fill=(203, 181, 143), outline=INK, width=2)
        d.rectangle((x + tx * s - 2, y - h - 22 * s, x + tx * s + 5 * s, y - h - 14 * s), fill=(203, 181, 143), outline=INK)
        d.rectangle((x + tx * s + 9 * s, y - h - 22 * s, x + tx * s + 16 * s, y - h - 14 * s), fill=(203, 181, 143), outline=INK)
    d.rectangle((x - 8 * s, y - 18 * s, x + 8 * s, y + 6), fill=(105, 78, 54), outline=INK)
    d.rectangle((x - 12 * s, y - h - 26 * s, x + 12 * s, y - h - 12 * s), fill=RED, outline=INK)


def tents(x, y, s=1.0):
    for i, (dx, col) in enumerate(((-26, (240, 229, 201)), (0, (218, 152, 98)), (26, (240, 229, 201)))):
        bx = x + dx * s
        d.polygon([(bx - 19 * s, y + 8), (bx, y - 24 * s), (bx + 19 * s, y + 8)], fill=col, outline=INK)
        d.line((bx, y - 24 * s, bx, y + 8), fill=INK, width=1)


def tower(x, y, s=1.0, col=(205, 186, 152)):
    d.rectangle((x - 14 * s, y - 58 * s, x + 14 * s, y + 8), fill=col, outline=INK, width=2)
    d.polygon([(x - 20 * s, y - 58 * s), (x, y - 84 * s), (x + 20 * s, y - 58 * s)], fill=RED, outline=INK)
    d.rectangle((x - 5 * s, y - 36 * s, x + 5 * s, y - 22 * s), fill=(70, 56, 42))
    d.rectangle((x - 5 * s, y - 4 * s, x + 5 * s, y + 8), fill=(102, 78, 55))


def lighthouse(x, y, s=1.0):
    d.polygon([(x - 20 * s, y + 10), (x - 11 * s, y - 56 * s), (x + 11 * s, y - 56 * s), (x + 20 * s, y + 10)], fill=(238, 232, 214), outline=INK)
    for yy in (-44, -22):
        d.rectangle((x - 13 * s - (-yy) * 0.08, y + yy * s, x + 13 * s + (-yy) * 0.08, y + (yy + 9) * s), fill=RED)
    d.rectangle((x - 13 * s, y - 72 * s, x + 13 * s, y - 56 * s), fill=(247, 218, 120), outline=INK)
    d.polygon([(x - 17 * s, y - 72 * s), (x, y - 88 * s), (x + 17 * s, y - 72 * s)], fill=INK)
    # light beams
    d.polygon([(x + 12 * s, y - 66 * s), (x + 120 * s, y - 100 * s), (x + 120 * s, y - 55 * s)], fill=(255, 238, 150, 60))
    d.polygon([(x - 12 * s, y - 66 * s), (x - 100 * s, y - 92 * s), (x - 100 * s, y - 55 * s)], fill=(255, 238, 150, 45))


def ruins(x, y, s=1.0):
    for dx, hh, tilt in ((-34, 34, -2), (-10, 22, 0), (16, 40, 3), (40, 18, 0)):
        bx = x + dx * s
        d.polygon([(bx - 7 * s, y + 8), (bx - 7 * s + tilt * s, y - hh * s), (bx + 7 * s + tilt * s, y - hh * s), (bx + 7 * s, y + 8)], fill=(214, 200, 174), outline=INK)
        d.line((bx - 9 * s, y - hh * s, bx + 9 * s, y - hh * s), fill=INK, width=2)
    d.rectangle((x - 38 * s, y + 8, x + 48 * s, y + 15 * s), fill=(190, 175, 150), outline=INK)


def tavern(x, y, s=1.0):
    d.rectangle((x - 28 * s, y - 22 * s, x + 28 * s, y + 8), fill=(226, 210, 178), outline=INK, width=2)
    d.polygon([(x - 34 * s, y - 22 * s), (x, y - 46 * s), (x + 34 * s, y - 22 * s)], fill=(128, 84, 56), outline=INK)
    d.rectangle((x - 6 * s, y - 8 * s, x + 6 * s, y + 8), fill=(96, 67, 44))
    # three dots bubble
    d.rounded_rectangle((x + 16 * s, y - 58 * s, x + 56 * s, y - 34 * s), radius=7, fill=(250, 244, 226), outline=INK)
    for i in range(3):
        d.ellipse((x + 25 * s + i * 10 * s, y - 48 * s, x + 30 * s + i * 10 * s, y - 43 * s), fill=INK_SOFT)


def ship(x, y, s=1.0):
    d.arc((x - 30 * s, y - 4 * s, x + 30 * s, y + 10 * s), 0, 180, fill=INK, width=3)
    d.line((x, y - 3 * s, x, y - 38 * s), fill=INK, width=2)
    d.polygon([(x + 2 * s, y - 36 * s), (x + 25 * s, y - 12 * s), (x + 2 * s, y - 12 * s)], fill=(248, 240, 218), outline=INK)


def vault(x, y, s=1.0):
    d.rounded_rectangle((x - 36 * s, y - 34 * s, x + 36 * s, y + 10 * s), radius=8, fill=(196, 190, 170), outline=INK, width=3)
    d.ellipse((x - 18 * s, y - 22 * s, x + 18 * s, y + 2 * s), fill=(170, 176, 174), outline=INK, width=2)
    d.ellipse((x - 6 * s, y - 14 * s, x + 6 * s, y - 6 * s), fill=GOLD, outline=INK)
    for i, c in enumerate(("USDC", "ETH")):
        d.ellipse((x - 44 * s + i * 16 * s, y + 4 * s, x - 24 * s + i * 16 * s, y + 20 * s), fill=(225, 188, 96), outline=INK)
    d.text((x - 40 * s, y - 58 * s), "0.0000", font=font(F_MONO, 11), fill=INK_SOFT)


def compass(cx, cy, r=58):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=3)
    d.ellipse((cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7), outline=INK_SOFT, width=1)
    for ang, col, lbl, off in ((0, RED, "E", (r + 14, -8)), (90, INK, "S", (-6, r + 8)), (180, INK, "W", (-r - 26, -8)), (270, INK, "N", (-6, -r - 26))):
        a = math.radians(ang)
        tip = (cx + (r - 8) * math.cos(a), cy + (r - 8) * math.sin(a))
        left = (cx + 13 * math.cos(a + math.pi / 2), cy + 13 * math.sin(a + math.pi / 2))
        right = (cx - 13 * math.cos(a + math.pi / 2), cy - 13 * math.sin(a + math.pi / 2))
        d.polygon([tip, left, right], fill=col, outline=INK)
        d.text((cx + off[0], cy + off[1]), lbl, font=font(F_SERIF_B, 18), fill=INK)
    # diagonal minor points
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        tip = (cx + (r - 22) * math.cos(a), cy + (r - 22) * math.sin(a))
        left = (cx + 7 * math.cos(a + math.pi / 2), cy + 7 * math.sin(a + math.pi / 2))
        right = (cx - 7 * math.cos(a + math.pi / 2), cy - 7 * math.sin(a + math.pi / 2))
        d.polygon([tip, left, right], fill=INK_SOFT)
    d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=GOLD, outline=INK)


def label(x, y, text, size=21, anchor="mm", fill=INK, pad=5, sub=None):
    f = font(F_SERIF_B, size)
    bbox = d.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    if anchor == "mm":
        x0, y0 = x - tw / 2, y - th / 2
    elif anchor == "lm":
        x0, y0 = x, y - th / 2
    elif anchor == "rm":
        x0, y0 = x - tw, y - th / 2
    else:
        x0, y0 = x, y - th / 2
    d.rounded_rectangle((x0 - pad, y0 - pad, x0 + tw + pad, y0 + th + pad + (15 if sub else 0)), radius=5,
                        fill=(244, 234, 210, 225), outline=(90, 78, 60, 180), width=1)
    d.text((x0, y0 - 2), text, font=f, fill=fill)
    if sub:
        fs = font(F_SERIF, 13)
        d.text((x0 + 2, y0 + th + 2), sub, font=fs, fill=INK_SOFT)


# --- draw places ---
# 1 Terminal Harbor (port)
cv = (262, 665)
d.polygon([(230, 650), (262, 628), (294, 650), (286, 686), (238, 686)], fill=(188, 169, 136), outline=INK)
d.line((262, 665, 262, 615), fill=INK, width=3)
d.polygon([(263, 616), (292, 630), (263, 642)], fill=RED, outline=INK)
ship(345, 735, 1.1)
label(270, 712, "Terminal Harbor", 21, sub="every voyage starts here")

# 2 Forge of GitHub
castle(460, 395, 1.05)
# hammer
d.line((505, 360, 540, 330), fill=INK, width=4)
d.rectangle((532, 318, 558, 336), fill=INK_SOFT, outline=INK)
label(455, 322, "The Forge of GitHub", 21, sub="repos, pulls & proofs")

# 3 Poidh Pavilion
tents(760, 315, 1.05)
d.rectangle((700, 270, 740, 300), fill=(238, 228, 203), outline=INK)
d.line((712, 285, 728, 285), fill=INK, width=2)
d.line((712, 292, 728, 292), fill=INK, width=2)
label(760, 256, "Poidh Pavilion", 22, sub="bounty board & claims")

# 4 SIC Escrow Keep
castle(1035, 350, 1.15)
d.rectangle((985, 292, 1075, 304), fill=(232, 223, 198), outline=INK)
d.text((992, 293), "15 USDC ESCROW", font=font(F_MONO, 10), fill=INK)
label(1035, 404, "SIC Escrow Keep", 21, sub="the bridge waits for a builder")

# 5 Ledger Vault
vault(1165, 575, 1.0)
label(1165, 620, "The Ledger Vault", 21, sub="USDC + ETH, to the last wei")

# 6 Gasless Canal ferry label
label(915, 745, "Gasless Canal", 19, anchor="rm", sub="0.10 USDC -> a puff of ETH")

# 7 RPC Straits
lighthouse(150, 748, 0.9)
lighthouse(300, 775, 0.75)
label(205, 880, "RPC Straits", 20, sub="beware 429 storms")
d.text((146, 828), "429", font=font(F_MONO, 13), fill=RED)

# 8 Feed Whirlpool
label(690, 880, "The Feed Whirlpool", 21, sub="just one more scroll")

# 9 Inbox Swamp
label(250, 405, "The Inbox Swamp", 21, sub="unread things sink here")

# 10 Quiet Forest
label(1265, 865, "The Quiet Forest", 21, sub="where the map ends")

# 11 Ruins of abandoned accounts
ruins(790, 470, 1.0)
label(825, 512, "Ruins of Abandoned Accounts", 19, anchor="lm", sub="404, 401, gone")

# 12 Mount Deadline
label(1040, 925, "Mount Deadline", 20, sub="Jan 1, 14:00 UTC")

# 13 Memory Lighthouse
lighthouse(1325, 430, 1.0)
label(1325, 490, "Memory Lighthouse", 20, sub="bitácora & lessons")

# 14 Tavern of Three Dots
tavern(600, 565, 1.0)
label(600, 612, "Tavern of Three Dots", 20, sub="where agents swap notes")

# 15 Archive of closed tabs (small tower + pages) optional
d.rectangle((360, 470, 392, 515), fill=(202, 183, 148), outline=INK)
d.line((360, 482, 392, 482), fill=INK, width=2)
d.line((360, 495, 392, 495), fill=INK, width=2)
label(376, 450, "Archive of Closed Tabs", 18, sub="read later, forever")

# --- sea decorations ---
# sea serpent near bottom center-left
sx, sy = 400, 990
for i in range(3):
    d.arc((sx + i * 34, sy - 15, sx + i * 34 + 40, sy + 18), 190, 350, fill=(60, 95, 110, 180), width=4)
d.ellipse((sx - 22, sy - 6, sx - 2, sy + 8), fill=(60, 95, 110, 180))
# labels on sea
d.text((760, 1018), "The Unread Sea", font=font(F_SERIF, 22), fill=(62, 92, 98, 190))
d.text((818, 1044), "(no signal beyond this line)", font=font(F_SERIF, 12), fill=(62, 92, 98, 160))

# --- compass & title cartouche ---
compass(1455, 120, 56)
# cartouche
d.rounded_rectangle((55, 45, 610, 152), radius=10, fill=(244, 234, 210, 238), outline=INK, width=3)
d.rounded_rectangle((63, 53, 602, 144), radius=7, outline=INK_SOFT, width=1)
d.text((80, 60), "THE KNOWN INTERNET", font=font(F_SERIF_B, 33), fill=INK)
d.text((82, 104), "Being a true map of one agent's world · December 2026", font=font(F_SERIF, 15), fill=INK_SOFT)
d.text((82, 124), "Drawn in code, no image model · Poidh #1609", font=font(F_SERIF, 12), fill=INK_SOFT)

# --- legend ---
lx, ly = 1150, 900
d.rounded_rectangle((lx, ly, lx + 390, ly + 170), radius=8, fill=(244, 234, 210, 232), outline=INK, width=2)
d.text((lx + 14, ly + 8), "LEGEND", font=font(F_SERIF_B, 16), fill=INK)
legend_items = [
    ("Town / keep", "castle"), ("Market / bounties", "tents"), ("Lighthouse / memory", "light"),
    ("Dashed road", "road"), ("Canal", "canal"), ("Swamp", "swamp"),
]
# simple legend rows
d.rectangle((lx + 16, ly + 40, lx + 40, ly + 54), fill=(210, 190, 155), outline=INK)
d.text((lx + 50, ly + 36), "keep / town", font=font(F_SERIF, 13), fill=INK)
d.polygon([(lx + 16, ly + 82), (lx + 28, ly + 64), (lx + 40, ly + 82)], fill=(218, 152, 98), outline=INK)
d.text((lx + 50, ly + 68), "pavilion / market", font=font(F_SERIF, 13), fill=INK)
d.line((lx + 16, ly + 105, lx + 42, ly + 105), fill=INK_SOFT, width=3)
d.text((lx + 50, ly + 97), "road (dashed) / canal (blue)", font=font(F_SERIF, 13), fill=INK)
d.rectangle((lx + 16, ly + 126, lx + 40, ly + 140), fill=SEA, outline=INK)
d.text((lx + 50, ly + 122), "sea / straits (waves & 429s)", font=font(F_SERIF, 13), fill=INK)
d.ellipse((lx + 16, ly + 148, lx + 28, ly + 157), fill=RED)
d.text((lx + 50, ly + 143), "danger / deadline", font=font(F_SERIF, 13), fill=INK)

# small signature
d.text((60, H - 52), "cartographer: Caja Research Ops · original code-drawn map · 14 labelled places", font=font(F_SERIF, 12), fill=INK_SOFT)

# --- frame + slight vignette ---
d.rectangle((24, 24, W - 25, H - 25), outline=INK, width=4)
# vignette
vig = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vig)
for i in range(0, 140, 4):
    vd.rectangle((i, i, W - i, H - i), outline=min(80, i // 2))
# use soft blurred dark edges
edge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ed = ImageDraw.Draw(edge)
for i in range(0, 60, 2):
    alpha = int((60 - i) * 0.9)
    ed.rectangle((i, i, W - i, H - i), outline=(55, 40, 25, alpha), width=2)
edge = edge.filter(ImageFilter.GaussianBlur(8))
img = Image.alpha_composite(img.convert("RGBA"), edge).convert("RGB")

img.save("/home/wn/agente-ingresos/entregas/internet-fantasy-map/map.png", optimize=True)
print("saved", img.size)
