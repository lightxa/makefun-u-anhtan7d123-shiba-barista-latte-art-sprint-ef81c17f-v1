#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint.

One original, deterministic, code-drawn picture: a focused Shiba Inu
barista in an apron carefully pouring a rosetta into a big ceramic cup.
No external assets. Rendered at 2x and downsampled to 1024x1024.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2                      # supersample factor
W = H = 1024
OUT = 1024

# palette
INK = (74, 44, 32)
WALL_TOP = (250, 226, 190)
WALL_BOT = (243, 196, 152)
TEAL = (38, 110, 108)
TEAL_D = (27, 82, 84)
TEAL_L = (86, 156, 150)
CREAM = (255, 244, 224)
ORANGE = (222, 128, 54)
ORANGE_D = (196, 100, 40)
ORANGE_L = (240, 160, 84)
FUR_CREAM = (255, 236, 205)
PINK = (244, 150, 140)
WOOD = (146, 92, 58)
WOOD_D = (116, 68, 42)
WOOD_L = (184, 126, 82)
COFFEE = (122, 72, 40)
COFFEE_D = (94, 52, 28)
MILK = (255, 250, 238)
STEEL = (196, 205, 210)
STEEL_D = (138, 150, 158)
STEEL_L = (232, 238, 240)
RED = (196, 72, 58)
GOLD = (238, 178, 76)


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, size * S)
    return ImageFont.load_default()


def bez(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def smooth(pts, closed=False):
    """Catmull-Rom smoothing through control points."""
    if len(pts) < 3:
        return pts
    ext = ([pts[-1]] + list(pts) + [pts[0], pts[1]]) if closed else \
          ([pts[0]] + list(pts) + [pts[-1]])
    out = []
    rng = range(len(pts)) if closed else range(len(ext) - 3)
    for i in rng:
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(14):
            t = j / 14
            t2, t3 = t * t, t * t * t
            out.append((
                0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)))
    if not closed:
        out.append(pts[-1])
    return out


def poly(d, pts, fill=None, outline=None, width=5):
    sp = [P(x, y) for x, y in pts]
    if fill:
        d.polygon(sp, fill=fill)
    if outline:
        d.line(sp + [sp[0]], fill=outline, width=width * S, joint="curve")
        for x, y in sp[::6]:
            r = width * S / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=outline)


def thick(d, pts, fill, width):
    sp = [P(x, y) for x, y in pts]
    d.line(sp, fill=fill, width=width * S, joint="curve")
    for x, y in (sp[0], sp[-1]):
        r = width * S / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def ell(d, cx, cy, rx, ry, fill=None, outline=None, width=5):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
              fill=fill, outline=outline, width=width * S if outline else 1)


def heart(cx, cy, size, squash=1.0):
    pts = []
    for i in range(61):
        t = i / 60 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 16, cy - y * size / 16 * squash))
    return pts


def draw():
    img = Image.new("RGB", (W * S, H * S), WALL_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- wall gradient + soft vignette glow behind the dog
    for y in range(H):
        t = y / H
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
        d.line([(0, y * S), (W * S, y * S)], fill=c, width=S)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(60, 60, 700, 700), fill=(255, 246, 214, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(60 * S))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- arched window, right background
    poly(d, smooth([(742, 470), (742, 250), (800, 150), (880, 118),
                    (952, 160), (982, 260), (982, 470)], closed=True),
         fill=(190, 224, 222), outline=TEAL_D, width=7)
    d.line([P(862, 128), P(862, 470)], fill=TEAL_D, width=6 * S)
    d.line([P(744, 300), P(980, 300)], fill=TEAL_D, width=6 * S)
    ell(d, 920, 205, 34, 34, fill=(255, 214, 120))          # sun
    poly(d, smooth([(760, 470), (820, 392), (880, 440), (930, 398), (980, 450),
                    (980, 470)], closed=True), fill=(140, 190, 160))
    # small potted plant on the sill
    poly(d, [(800, 470), (852, 470), (844, 430), (808, 430)],
         fill=RED, outline=INK, width=4)
    for ang in (-50, -20, 15, 45):
        ex = 826 + 34 * math.sin(math.radians(ang))
        ey = 430 - 40 * math.cos(math.radians(ang))
        thick(d, bez((826, 432), (826, 408), (ex, ey + 18), (ex, ey)),
              (74, 150, 96), 9)

    # ---- menu board, top left
    d.rounded_rectangle(box(32, 40, 306, 212), radius=18 * S,
                        fill=TEAL_D, outline=WOOD_D, width=8 * S)
    d.text(P(54, 78), "SHIBA CAFÉ", font=font(30), fill=CREAM, anchor="lm")
    d.line([P(56, 104), P(196, 104)], fill=GOLD, width=4 * S)
    d.text(P(54, 132), "latte art  ♥", font=font(25, bold=False), fill=(214, 238, 230), anchor="lm")
    d.text(P(54, 172), "focus: max", font=font(19, bold=False),
           fill=(170, 210, 202), anchor="lm")

    # ---- hanging lamps
    for lx in (430, 660):
        d.line([P(lx, 0), P(lx, 74)], fill=INK, width=5 * S)
        poly(d, smooth([(lx - 52, 128), (lx - 30, 78), (lx + 30, 78),
                        (lx + 52, 128)], closed=True), fill=TEAL, outline=INK, width=5)
        ell(d, lx, 140, 17, 15, fill=(255, 220, 130), outline=INK, width=3)
        ell(d, lx, 150, 66, 34, fill=(255, 224, 150, 70))

    # ---- shelf with cups, left
    d.rounded_rectangle(box(44, 452, 268, 472), radius=8 * S, fill=WOOD, outline=INK, width=4 * S)
    for i, (cx, col) in enumerate([(92, RED), (152, TEAL_L), (212, GOLD)]):
        poly(d, [(cx - 24, 404), (cx + 24, 404), (cx + 19, 450), (cx - 19, 450)],
             fill=col, outline=INK, width=4)
        d.arc(box(cx + 16, 412, cx + 42, 442), -70, 80, fill=INK, width=5 * S)
        ell(d, cx, 404, 24, 7, fill=COFFEE, outline=INK, width=3)

    # ================= SHIBA =================
    # (tail stays hidden behind the counter)

    # torso: cream shirt
    poly(d, smooth([(238, 782), (232, 640), (272, 552), (360, 516),
                    (478, 522), (548, 580), (566, 700), (560, 782)], closed=True),
         fill=CREAM, outline=INK, width=6)
    # apron
    poly(d, smooth([(292, 782), (296, 648), (330, 578), (396, 560),
                    (478, 566), (516, 620), (524, 782)], closed=True),
         fill=TEAL, outline=INK, width=6)
    thick(d, bez((330, 578), (372, 540), (446, 538), (478, 566)), TEAL_D, 13)
    # apron stitching: dashed cream seams down both sides
    for sx in (316, 504):
        for sy in range(624, 768, 24):
            thick(d, [(sx, sy), (sx, sy + 12)], (190, 226, 220), 3)
    # apron pocket + paw print
    d.rounded_rectangle(box(372, 634, 460, 706), radius=14 * S,
                        fill=TEAL_D, outline=CREAM, width=4 * S)
    d.rounded_rectangle(box(380, 642, 452, 698), radius=10 * S,
                        outline=(190, 226, 220), width=2 * S)
    ell(d, 416, 678, 16, 12, fill=CREAM)
    for dx, dy in [(-23, -13), (-8, -20), (8, -20), (23, -12)]:
        ell(d, 416 + dx, 678 + dy, 6, 8, fill=CREAM)
    # neckerchief
    poly(d, smooth([(332, 536), (402, 574), (474, 540), (452, 596),
                    (404, 640), (356, 594)], closed=True), fill=RED, outline=INK, width=5)
    ell(d, 404, 580, 15, 13, fill=(168, 54, 44), outline=INK, width=4)

    # left arm resting toward counter (drawn before counter top edge detail)
    thick(d, bez((282, 610), (222, 668), (206, 726), (232, 770)), ORANGE, 62)
    thick(d, bez((282, 610), (222, 668), (206, 726), (232, 770)), INK, 66)
    thick(d, bez((282, 610), (222, 668), (206, 726), (232, 770)), ORANGE, 54)
    ell(d, 238, 776, 40, 27, fill=FUR_CREAM, outline=INK, width=5)
    for dx in (-18, 0, 18):
        thick(d, [(238 + dx, 760), (238 + dx, 778)], INK, 4)

    # ---- ears
    for pts, inner in [
            ([(238, 300), (196, 128), (214, 96), (300, 150), (348, 238)],
             [(246, 262), (226, 152), (292, 196), (316, 244)]),
            ([(520, 252), (566, 108), (592, 92), (628, 196), (612, 310)],
             [(542, 246), (574, 146), (602, 220), (590, 278)])]:
        poly(d, smooth(pts, closed=True), fill=ORANGE, outline=INK, width=6)
        poly(d, smooth(inner, closed=True), fill=PINK)

    # ---- head
    poly(d, smooth([(214, 392), (226, 268), (312, 186), (432, 168),
                    (548, 210), (612, 308), (600, 438), (520, 536),
                    (408, 568), (300, 532), (232, 470)], closed=True),
         fill=ORANGE, outline=INK, width=7)
    # (flat forehead, no sheen patch)
    # cream cheeks / muzzle mask (classic shiba urajiro)
    poly(d, smooth([(240, 430), (300, 380), (384, 372), (478, 386),
                    (566, 424), (556, 500), (478, 552), (386, 560),
                    (298, 530), (250, 486)], closed=True), fill=FUR_CREAM)
    # soft cheek fluff bumps
    ell(d, 248, 478, 26, 20, fill=FUR_CREAM)
    ell(d, 568, 472, 26, 20, fill=FUR_CREAM)
    # short fur strokes on the orange cap and ear bases, kept subtle
    for (fx, fy, dx) in [(286, 250, 26), (330, 216, 30), (398, 198, 34),
                         (470, 206, 30), (530, 244, 24), (258, 312, 20),
                         (566, 316, -20)]:
        thick(d, bez((fx, fy), (fx + dx * 0.4, fy + 10),
                     (fx + dx * 0.8, fy + 12), (fx + dx, fy + 22)),
              ORANGE_L, 5)
    # warm rim light along the right side of the head
    thick(d, bez((566, 252), (600, 320), (600, 396), (574, 452)),
          (255, 196, 120, 160), 7)
    # brow spots (cream dots above eyes)
    ell(d, 336, 330, 26, 15, fill=FUR_CREAM)
    ell(d, 508, 330, 26, 15, fill=FUR_CREAM)
    # raised, angled focus brows
    thick(d, bez((300, 316), (332, 300), (366, 300), (388, 314)), INK, 9)
    thick(d, bez((462, 314), (492, 298), (528, 300), (550, 316)), INK, 9)
    # eyes: half-lidded, pupils locked down-right on the cup
    for cx in (344, 506):
        ell(d, cx, 368, 30, 27, fill=(255, 255, 255), outline=INK, width=5)
        ell(d, cx + 13, 382, 14, 15, fill=(46, 30, 24))
        ell(d, cx + 18, 375, 5, 5, fill=(255, 255, 255))
        # upper lid line pressing down in concentration
        thick(d, bez((cx - 30, 366), (cx - 8, 348), (cx + 18, 348), (cx + 31, 364)), INK, 9)
    # blush
    ell(d, 292, 452, 30, 16, fill=(246, 164, 140, 170))
    ell(d, 548, 452, 30, 16, fill=(246, 164, 140, 170))
    # nose + muzzle
    ell(d, 424, 452, 34, 25, fill=(52, 34, 30), outline=INK, width=4)
    ell(d, 412, 442, 11, 7, fill=(140, 110, 104))
    thick(d, [(424, 476), (424, 494)], INK, 5)
    thick(d, bez((424, 494), (404, 512), (378, 512), (364, 498)), INK, 6)
    thick(d, bez((424, 494), (444, 512), (470, 512), (484, 498)), INK, 6)
    # tongue tip poking out sideways: peak concentration
    poly(d, smooth([(468, 506), (512, 500), (530, 520), (512, 548),
                    (478, 544), (462, 526)], closed=True),
         fill=(240, 122, 138), outline=INK, width=5)
    thick(d, bez((478, 522), (496, 524), (512, 522), (522, 520)), (204, 84, 102), 4)
    # one sweat drop of effort
    poly(d, smooth([(636, 300), (654, 338), (646, 366), (622, 366),
                    (614, 338)], closed=True), fill=(140, 205, 235), outline=INK, width=4)
    ell(d, 630, 346, 5, 8, fill=(225, 245, 255))

    # ================= COUNTER =================
    poly(d, [(0, 782), (1024, 782), (1024, 1024), (0, 1024)], fill=WOOD_D)
    poly(d, [(0, 712), (1024, 712), (1024, 792), (0, 792)], fill=WOOD_L, outline=INK, width=6)
    for i in range(5):  # plank lines on counter front
        x = 90 + i * 210
        d.line([P(x, 800), P(x - 26, 1010)], fill=(96, 56, 34), width=5 * S)
    d.line([P(0, 806), P(1024, 806)], fill=(96, 56, 34), width=4 * S)
    # wood grain streaks on top
    for (x0, y0, x1) in [(60, 742, 300), (120, 768, 420), (820, 748, 990), (60, 726, 210)]:
        thick(d, bez((x0, y0), ((x0 + x1) // 2, y0 - 6), ((x0 + x1) // 2, y0 + 6), (x1, y0)),
              (164, 108, 68), 5)

    # left paw planted on the counter top, steadying the workspace
    ell(d, 236, 740, 44, 27, fill=FUR_CREAM, outline=INK, width=5)
    for dx in (-16, 6):
        thick(d, bez((236 + dx, 724), (232 + dx, 738), (234 + dx, 750), (240 + dx, 756)), INK, 4)

    # hanging sign on the counter front
    d.line([P(306, 806), P(326, 848)], fill=INK, width=4 * S)
    d.line([P(452, 806), P(434, 848)], fill=INK, width=4 * S)
    d.rounded_rectangle(box(286, 848, 474, 946), radius=16 * S,
                        fill=CREAM, outline=WOOD_D, width=6 * S)
    d.text(P(380, 884), "today's special", font=font(22, bold=False), fill=TEAL_D, anchor="mm")
    d.text(P(380, 920), "rosetta  ♥", font=font(28), fill=RED, anchor="mm")

    # croissant plate, front left (cafe warmth, kept small)
    ell(d, 150, 918, 118, 30, fill=CREAM, outline=INK, width=5)
    ell(d, 150, 910, 92, 22, fill=(238, 226, 204))
    poly(d, smooth([(76, 900), (104, 856), (158, 842), (212, 858),
                    (228, 898), (196, 916), (110, 918)], closed=True),
         fill=(216, 150, 76), outline=INK, width=5)
    for x in (112, 150, 188):
        thick(d, bez((x, 856), (x - 8, 880), (x - 6, 900), (x + 2, 914)), (172, 106, 48), 6)

    # scattered coffee beans
    for (bx, by, ang) in [(436, 756, 20), (486, 736, -30), (392, 742, 55),
                          (956, 756, 15), (610, 962, -45), (300, 966, 35)]:
        bean = Image.new("RGBA", (64 * S, 64 * S), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bean)
        bd.ellipse(box(10, 20, 54, 44), fill=(96, 56, 34, 255), outline=INK + (255,), width=4 * S)
        bd.arc(box(16, 16, 48, 48), 100, 260, fill=(60, 34, 20, 255), width=4 * S)
        bean = bean.rotate(ang, resample=Image.BICUBIC, expand=False)
        img.paste(bean, (int((bx - 32) * S), int((by - 32) * S)), bean)
    d = ImageDraw.Draw(img, "RGBA")

    # ================= CUP (foreground hero) =================
    # soft shadow
    ell(d, 724, 934, 252, 40, fill=(70, 40, 24, 90))
    # saucer
    ell(d, 724, 920, 244, 44, fill=CREAM, outline=INK, width=6)
    ell(d, 724, 914, 188, 32, fill=(240, 228, 206))
    ell(d, 724, 912, 244, 44, outline=TEAL_L, width=4)
    # handle (behind body right side)
    d.arc(box(852, 760, 982, 884), -78, 86, fill=INK, width=34 * S)
    d.arc(box(852, 760, 982, 884), -78, 86, fill=(250, 246, 236), width=22 * S)
    # cup body: teal ceramic with cream band
    poly(d, smooth([(540, 742), (908, 742), (892, 842), (838, 908),
                    (724, 926), (612, 908), (558, 842)], closed=True),
         fill=TEAL, outline=INK, width=7)
    poly(d, [(556, 800), (892, 800), (886, 848), (838, 862),
             (612, 862), (562, 848)], fill=CREAM)
    # little paw print on the band
    ell(d, 724, 840, 16, 12, fill=TEAL_D)
    for dx, dy in [(-23, -12), (-8, -19), (8, -19), (23, -12)]:
        ell(d, 724 + dx, 840 + dy, 6, 8, fill=TEAL_D)
    # glossy highlight
    thick(d, bez((596, 772), (588, 820), (600, 866), (628, 892)),
          (190, 226, 220, 200), 15)
    # rim + coffee surface
    ell(d, 724, 742, 186, 60, fill=CREAM, outline=INK, width=7)
    ell(d, 724, 742, 168, 50, fill=COFFEE)
    ell(d, 724, 738, 168, 50, outline=COFFEE_D, width=4)
    # crema swirl ring
    d.arc(box(724 - 150, 742 - 43, 724 + 150, 742 + 43), 15, 200,
          fill=(196, 138, 84), width=7 * S)
    # latte art: rosetta leaves + heart, squashed for perspective
    for i in range(5):
        t = i / 4
        cy = 764 - t * 36
        spread = 66 - t * 36
        for side in (-1, 1):
            leaf = smooth([(724, cy + 4), (724 + side * spread, cy - 6),
                           (724 + side * (spread - 16), cy + 6),
                           (724, cy + 9)], closed=True)
            poly(d, leaf, fill=MILK)
        # coffee gap between leaf rows keeps the rosetta readable
        thick(d, bez((724 - spread + 8, cy + 10), (724, cy + 16),
                     (724, cy + 16), (724 + spread - 8, cy + 10)), COFFEE, 3)
    thick(d, [(724, 772), (724, 724)], MILK, 7)
    poly(d, heart(724, 716, 30, squash=0.62), fill=MILK)
    # stream landing ripple
    ell(d, 724, 768, 26, 8, outline=MILK, width=4)
    # tiny foam bubbles hugging the crema edge
    for (bx, by, br) in [(612, 724, 6), (646, 708, 5), (800, 712, 6),
                         (832, 732, 5), (770, 700, 4), (676, 700, 4)]:
        ell(d, bx, by, br, br * 0.55, fill=(232, 196, 150))
        ell(d, bx - 2, by - 1, 2, 1, fill=MILK)

    # ================= PITCHER + ARM =================
    # right arm reaching from apron to pitcher handle
    arm = bez((512, 620), (566, 596), (592, 574), (618, 556))
    thick(d, arm, INK, 64)
    thick(d, arm, ORANGE, 54)
    thick(d, bez((512, 620), (540, 606), (560, 592), (578, 580)), CREAM, 58)

    # pitcher body, tilted toward cup (spout lower right)
    poly(d, smooth([(596, 486), (676, 452), (742, 486), (756, 560),
                    (724, 648), (652, 676), (600, 636), (584, 556)], closed=True),
         fill=STEEL, outline=INK, width=7)
    # milk surface inside, tilted ellipse
    poly(d, smooth([(600, 492), (672, 460), (736, 490), (724, 518),
                    (656, 536), (606, 522)], closed=True), fill=MILK, outline=STEEL_D, width=4)
    # spout lip pointing at the cup
    poly(d, smooth([(724, 560), (786, 596), (792, 618), (748, 624),
                    (722, 600)], closed=True), fill=STEEL_L, outline=INK, width=6)
    # steel shading + highlight
    poly(d, smooth([(612, 540), (646, 532), (650, 640), (618, 622)], closed=True),
         fill=STEEL_L)
    poly(d, smooth([(700, 540), (736, 560), (718, 642), (692, 652)], closed=True),
         fill=STEEL_D)
    # etched measurement ticks on the pitcher wall
    for i, ty in enumerate((566, 592, 618)):
        tick = 26 if i == 1 else 18
        thick(d, [(668, ty), (668 + tick, ty - 4)], STEEL_D, 4)
    # crisp vertical shine so the steel reads as metal, not plastic
    thick(d, bez((634, 548), (630, 588), (634, 624), (644, 646)),
          (255, 255, 255, 190), 7)
    # handle arc on left, paw gripping it
    d.arc(box(520, 496, 636, 632), 96, 268, fill=INK, width=30 * S)
    d.arc(box(520, 496, 636, 632), 96, 268, fill=STEEL_D, width=18 * S)
    ell(d, 566, 566, 42, 34, fill=FUR_CREAM, outline=INK, width=6)
    for dx in (-20, 0, 20):
        thick(d, bez((566 + dx, 540), (560 + dx, 562), (562 + dx, 584), (570 + dx, 596)), INK, 5)
    ell(d, 596, 540, 20, 16, fill=FUR_CREAM, outline=INK, width=5)  # thumb

    # milk stream: bright ribbon from spout tip into the rosetta base
    stream = bez((788, 614), (796, 672), (764, 724), (726, 764), n=40)
    thick(d, stream, (214, 196, 170), 15)
    thick(d, stream, MILK, 10)
    thick(d, bez((784, 620), (790, 670), (760, 718), (730, 756), n=40),
          (255, 255, 255), 4)
    # a couple of stray droplets
    ell(d, 806, 668, 6, 9, fill=MILK, outline=(214, 196, 170), width=2)
    ell(d, 770, 706, 5, 7, fill=MILK, outline=(214, 196, 170), width=2)

    # steam curls rising right of the stream
    for (sx, sy, ph) in [(842, 700, 0), (896, 690, 2)]:
        pts = [(sx + 16 * math.sin((sy - y) / 34 + ph), y)
               for y in range(sy, sy - 150, -6)]
        thick(d, pts, (255, 252, 244, 120), 13)
        thick(d, pts, (255, 255, 255, 170), 6)

    # tiny sparkle of pride near finished heart
    for (sx, sy, r) in [(610, 664, 16), (884, 620, 12)]:
        poly(d, [(sx, sy - r), (sx + r * 0.28, sy - r * 0.28), (sx + r, sy),
                 (sx + r * 0.28, sy + r * 0.28), (sx, sy + r),
                 (sx - r * 0.28, sy + r * 0.28), (sx - r, sy),
                 (sx - r * 0.28, sy - r * 0.28)], fill=GOLD, outline=INK, width=3)

    return img.resize((OUT, OUT), Image.LANCZOS)


def main():
    img = draw()
    here = os.path.dirname(os.path.abspath(__file__))
    targets = [os.path.join(here, "output", "entry.png"), "/output/entry.png"]
    for path in targets:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            img.save(path, "PNG", optimize=True)
            print("wrote", path, img.size, os.path.getsize(path), "bytes")
        except OSError as exc:
            print("skip", path, exc)


if __name__ == "__main__":
    main()
