#!/usr/bin/env python3
"""
Loaf Achieved: A Flour-Dusted Robot's First Sourdough.

A tiny earnest kitchen robot, on tiptoe on a wooden counter, hoists a
sourdough loaf nearly as big as itself. The loaf sags over the edge of
its board; one glowing eye squints with pride while the other stays wide,
watching the slide. Flour is everywhere it should be: face, apron
(handprint included), and a small cloud around the board.

Rendered procedurally with PIL at 2048x2048 and downscaled to exactly
1024x1024 for smooth, film-like edges. Fully deterministic (fixed seed).

Usage:  python3 main.py [output_path]
Default output is /output/entry.png (the harness path); an explicit
argument or the ENTRY_OUTPUT environment variable overrides it for
local previews.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 2048          # supersample canvas
OUT = 1024        # final size
CX = S // 2


# ---------------------------------------------------------------- helpers
def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    """Vertical gradient image."""
    w, h = size
    img = Image.new("RGB", (1, h))
    for y in range(h):
        img.putpixel((0, y), lerp(top, bottom, y / max(h - 1, 1)))
    return img.resize((w, h))


def layer():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def paste(base, over, blur=0):
    if blur:
        over = over.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(over)


def soft_ellipse(base, box, colour, blur=30):
    lay = layer()
    ImageDraw.Draw(lay).ellipse(box, fill=colour)
    paste(base, lay, blur)


def capsule(draw, p1, p2, width, colour):
    draw.line([p1, p2], fill=colour, width=width)
    r = width // 2
    for p in (p1, p2):
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=colour)


def smooth_poly(points, samples=14):
    """Catmull-Rom spline through points, returned as a polygon."""
    pts = points
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    return out


def clip_shading(shape_mask, top, bottom, highlight_xy=None):
    """Gradient-filled shape with an optional soft top-left highlight."""
    grad = vgrad((S, S), top, bottom).convert("RGBA")
    if highlight_xy:
        hl = layer()
        ImageDraw.Draw(hl).ellipse(
            [highlight_xy[0] - 420, highlight_xy[1] - 300,
             highlight_xy[0] + 420, highlight_xy[1] + 300],
            fill=(255, 246, 224, 110))
        grad.alpha_composite(hl.filter(ImageFilter.GaussianBlur(120)))
    grad.putalpha(shape_mask)
    return grad


def mask_of(draw_fn):
    m = Image.new("L", (S, S), 0)
    draw_fn(ImageDraw.Draw(m))
    return m


# ---------------------------------------------------------------- backdrop
def draw_kitchen(img, rng):
    # warm wall
    img.alpha_composite(vgrad((S, S), (252, 222, 178), (214, 146, 96)).convert("RGBA"))

    # arched window, left, pouring in morning light
    win = layer()
    d = ImageDraw.Draw(win)
    d.rounded_rectangle([140, 210, 610, 1000], radius=150, fill=(255, 238, 196, 255))
    d.rounded_rectangle([175, 245, 575, 965], radius=125, fill=(255, 247, 214, 255))
    d.line([(375, 240), (375, 975)], fill=(214, 160, 110, 255), width=22)
    d.line([(190, 600), (560, 600)], fill=(214, 160, 110, 255), width=22)
    d.rounded_rectangle([140, 210, 610, 1000], radius=150,
                        outline=(176, 112, 70, 255), width=26)
    # morning sun smudge + a little plant on the sill
    d.ellipse([390, 300, 545, 455], fill=(255, 255, 240, 200))
    paste(img, win, blur=3)

    # light beam slanting toward the robot
    beam = layer()
    ImageDraw.Draw(beam).polygon(
        [(260, 300), (590, 420), (1500, 1500), (760, 1560)],
        fill=(255, 240, 200, 52))
    paste(img, beam, blur=70)

    # shelf with jars, right, kept soft and out of focus
    shelf = layer()
    d = ImageDraw.Draw(shelf)
    d.rounded_rectangle([1430, 520, 1960, 562], radius=18, fill=(150, 94, 58, 255))
    jars = [(1470, 360, 160, (196, 116, 78)), (1660, 320, 190, (146, 162, 128)),
            (1830, 380, 140, (222, 178, 120))]
    for x, y, w, c in jars:
        d.rounded_rectangle([x, y, x + w, 522], radius=34, fill=c + (255,))
        d.rounded_rectangle([x + 14, y - 30, x + w - 14, y + 14], radius=14,
                            fill=(120, 76, 48, 255))
        d.rounded_rectangle([x + 22, y + 40, x + 52, 480], radius=14,
                            fill=(255, 240, 214, 90))
    paste(img, shelf, blur=7)


    # faint backsplash tiles
    tiles = layer()
    d = ImageDraw.Draw(tiles)
    for y in range(1120, 1580, 115):
        d.line([(0, y), (S, y)], fill=(255, 236, 205, 46), width=6)
    for x in range(60, S, 230):
        d.line([(x, 1080), (x, 1580)], fill=(255, 236, 205, 30), width=6)
    paste(img, tiles, blur=2)

    # wooden counter the robot stands on
    counter = vgrad((S, 500), (176, 116, 70), (122, 74, 42)).convert("RGBA")
    img.alpha_composite(counter, (0, S - 500))
    d = ImageDraw.Draw(img)
    d.rectangle([0, S - 500, S, S - 478], fill=(226, 168, 108, 255))
    for i, y in enumerate(range(S - 400, S - 40, 105)):
        d.line([(0, y), (S, y + (14 if i % 2 else -10))],
               fill=(96, 58, 32, 120), width=7)
    # warm pool of window light on the counter
    soft_ellipse(img, [240, 1560, 1500, 1900], (255, 226, 170, 70), blur=90)


# ---------------------------------------------------------------- the loaf
def draw_loaf_and_board():
    """Board + sagging loaf on its own layer, tilted as if about to slide."""
    lay = layer()
    d = ImageDraw.Draw(lay)

    # board: thick wooden paddle, handle poking out left
    d.rounded_rectangle([470, 600, 1600, 706], radius=52, fill=(122, 76, 42, 255))
    d.rounded_rectangle([470, 584, 1600, 682], radius=52, fill=(188, 130, 80, 255))
    for i, y in enumerate((612, 638, 660)):
        d.line([(520, y), (1550, y + (6 if i % 2 else -6))],
               fill=(150, 98, 58, 160), width=6)
    # flour smear on the board
    soft_ellipse(lay, [560, 580, 1500, 690], (255, 250, 238, 90), blur=26)

    # loaf outline: high proud dome on the left, long slump on the right
    # that droops past the board's edge like it might slide off.
    soft_ellipse(lay, [540, 560, 1580, 700], (96, 54, 26, 110), blur=30)
    outline = [
        (580, 600), (540, 458), (624, 330), (806, 242), (1024, 232),
        (1224, 302), (1402, 422), (1562, 542), (1652, 664), (1582, 776),
        (1432, 764), (1332, 662), (1120, 622), (830, 610), (660, 618),
    ]
    poly = smooth_poly(outline)
    loaf_mask = mask_of(lambda dd: dd.polygon(poly, fill=255))
    loaf = clip_shading(loaf_mask, (238, 170, 88), (166, 96, 40),
                        highlight_xy=(820, 360))
    # toasted darker underside of the sagging flap
    under = layer()
    ImageDraw.Draw(under).ellipse([1240, 560, 1700, 800], fill=(120, 64, 26, 120))
    under.putalpha(Image.composite(
        under.split()[3], Image.new("L", (S, S), 0), loaf_mask))
    loaf.alpha_composite(under.filter(ImageFilter.GaussianBlur(40)))
    lay.alpha_composite(loaf)

    d = ImageDraw.Draw(lay)
    d.line(poly + [poly[0]], fill=(132, 74, 30, 200), width=7, joint="curve")

    # flour dusting across the crown
    dust = layer()
    dd = ImageDraw.Draw(dust)
    rng = random.Random(7)
    for _ in range(46):
        x = rng.gauss(950, 300)
        y = rng.gauss(380, 95)
        r = rng.randint(26, 86)
        dd.ellipse([x - r, y - r // 2, x + r, y + r // 2],
                   fill=(255, 250, 240, rng.randint(50, 130)))
    dust.putalpha(Image.composite(
        dust.split()[3], Image.new("L", (S, S), 0), loaf_mask))
    paste(lay, dust, blur=16)

    # scoring slashes: pale opened cuts with a crisp ear along each
    for (x1, y1, x2, y2) in [(726, 462, 896, 372), (986, 500, 1176, 404)]:
        curve = []
        for i in range(21):
            t = i / 20
            curve.append((x1 + (x2 - x1) * t,
                          y1 + (y2 - y1) * t - 20 * math.sin(math.pi * t)))
        d.line([(x, y + 15) for x, y in curve], fill=(146, 84, 34, 210),
               width=24, joint="curve")
        d.line(curve, fill=(252, 234, 200, 235), width=19, joint="curve")
        d.line([(x + 4, y - 20) for x, y in curve[2:-2]],
               fill=(210, 132, 54, 255), width=8, joint="curve")

    # flour cloud puffing off both ends of the board
    rng = random.Random(11)
    for cx, cy, spread in [(520, 610, 90), (1590, 640, 110), (1050, 600, 160)]:
        for _ in range(9):
            x = cx + rng.gauss(0, spread)
            y = cy + rng.gauss(0, 34)
            r = rng.randint(28, 74)
            soft_ellipse(lay, [x - r, y - r * 0.62, x + r, y + r * 0.62],
                         (255, 252, 244, rng.randint(60, 130)), blur=22)

    # tilt: the whole trophy leans, loaf end dipping
    return lay.rotate(-4.0, resample=Image.BICUBIC, center=(CX, 620))


# ---------------------------------------------------------------- the robot
def draw_robot(img, rng):
    d = ImageDraw.Draw(img)

    # ground shadow
    soft_ellipse(img, [600, 1690, 1460, 1850], (70, 36, 18, 150), blur=42)

    cream, cream_dark = (250, 238, 218, 255), (214, 188, 152, 255)
    copper = (196, 116, 66, 255)

    # ---- legs: one planted, one on tiptoe with the effort
    capsule(d, (905, 1540), (885, 1690), 92, cream_dark)          # left leg
    capsule(d, (1150, 1540), (1245, 1648), 92, cream_dark)        # right thigh
    capsule(d, (1245, 1648), (1218, 1752), 84, cream_dark)        # right shin
    # feet: flat shoe left, toe-down shoe right (heel kicked up)
    d.rounded_rectangle([768, 1692, 1006, 1772], radius=38, fill=copper)
    d.rounded_rectangle([768, 1692, 1006, 1726], radius=17, fill=(222, 146, 88, 255))
    capsule(d, (1292, 1636), (1168, 1756), 86, copper)
    capsule(d, (1278, 1618), (1178, 1722), 34, (222, 146, 88, 255))
    d.ellipse([1124, 1716, 1216, 1792], fill=copper)
    d = ImageDraw.Draw(img)

    # ---- arms hoisting the board overhead, elbows bent with strain
    for shoulder, elbow, hand in [((742, 1170), (548, 962), (648, 700)),
                                  ((1306, 1170), (1508, 986), (1406, 782))]:
        capsule(d, shoulder, elbow, 122, (178, 146, 108, 255))
        capsule(d, elbow, hand, 110, (178, 146, 108, 255))
        capsule(d, shoulder, elbow, 104, cream_dark)
        capsule(d, elbow, hand, 92, cream)
        d.ellipse([elbow[0] - 62, elbow[1] - 62, elbow[0] + 62, elbow[1] + 62],
                  fill=copper)
        d.ellipse([elbow[0] - 24, elbow[1] - 24, elbow[0] + 24, elbow[1] + 24],
                  fill=(150, 84, 44, 255))
    # flour-dusted mitten hands gripping under the board
    for hx, hy in [(648, 700), (1406, 782)]:
        d.ellipse([hx - 74, hy - 58, hx + 74, hy + 58], fill=cream)
        for fx in (-44, 0, 44):
            d.ellipse([hx + fx - 24, hy - 78, hx + fx + 24, hy - 26], fill=cream)
        soft_ellipse(img, [hx - 70, hy - 66, hx + 70, hy + 40],
                     (255, 252, 244, 120), blur=16)
    d = ImageDraw.Draw(img)

    # ---- body: rounded enamel torso
    body_mask = mask_of(lambda dd: dd.rounded_rectangle(
        [688, 1064, 1360, 1620], radius=210, fill=255))
    img.alpha_composite(clip_shading(body_mask, (253, 243, 226), (216, 188, 150),
                                     highlight_xy=(860, 1180)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([688, 1064, 1360, 1620], radius=210,
                        outline=(178, 146, 108, 255), width=8)

    # ---- apron: dusty sage, floury, with a handprint and a pocket
    apron_mask = mask_of(lambda dd: dd.polygon(smooth_poly([
        (852, 1130), (1196, 1130), (1278, 1330), (1264, 1606),
        (1024, 1636), (784, 1606), (770, 1330)]), fill=255))
    img.alpha_composite(clip_shading(apron_mask, (140, 168, 148), (96, 128, 112),
                                     highlight_xy=(920, 1240)))
    d = ImageDraw.Draw(img)
    capsule(d, (880, 1136), (806, 1052), 40, (96, 128, 112, 255))   # straps
    capsule(d, (1168, 1136), (1242, 1052), 40, (96, 128, 112, 255))
    # waist ties bowed at the side
    d.line([(786, 1362), (1262, 1362)], fill=(78, 106, 92, 160), width=16)
    d.ellipse([1236, 1332, 1300, 1396], fill=(110, 144, 126, 255),
              outline=(78, 106, 92, 255), width=6)
    capsule(d, (1268, 1390), (1312, 1486), 34, (96, 128, 112, 255))
    # pocket with a wooden spoon poking out
    capsule(d, (1136, 1466), (1196, 1330), 30, (172, 112, 64, 255))
    d.ellipse([1166, 1284, 1246, 1376], fill=(196, 138, 82, 255))
    d.rounded_rectangle([906, 1418, 1150, 1578], radius=26,
                        fill=(110, 144, 126, 255), outline=(78, 106, 92, 255),
                        width=7)
    for x in range(922, 1140, 34):  # stitching
        d.line([(x, 1440), (x + 18, 1440)], fill=(238, 240, 220, 200), width=6)
    # flour handprint pressed proudly into the apron
    hx, hy = 902, 1306
    print_lay = layer()
    pd = ImageDraw.Draw(print_lay)
    pd.ellipse([hx - 56, hy - 20, hx + 56, hy + 96], fill=(255, 252, 244, 130))
    for fx, fy, fl in [(-62, -34, 66), (-24, -62, 84), (16, -66, 88),
                       (54, -46, 72)]:
        capsule(pd, (hx + fx, hy + fy + fl), (hx + fx, hy + fy), 30,
                (255, 252, 244, 130))
    capsule(pd, (hx - 52, hy + 52), (hx - 96, hy + 6), 30, (255, 252, 244, 115))
    paste(img, print_lay, blur=7)
    d = ImageDraw.Draw(img)
    # broad flour smears across the apron front
    for _ in range(14):
        x, y = rng.gauss(1024, 190), rng.gauss(1400, 150)
        r = rng.randint(30, 90)
        soft_ellipse(img, [x - r, y - r // 3, x + r, y + r // 3],
                     (255, 252, 244, rng.randint(36, 84)), blur=20)
    d = ImageDraw.Draw(img)
    # little heart gauge above the bib
    d.ellipse([974, 1164, 1074, 1264], fill=(250, 240, 220, 255),
              outline=copper, width=9)
    heart = [(1024, 1242), (994, 1214), (986, 1192), (1003, 1178),
             (1024, 1193), (1045, 1178), (1062, 1192), (1054, 1214)]
    d.polygon(smooth_poly(heart, samples=8), fill=(222, 96, 84, 255))

    # ---- head
    # ear knobs
    for ex in (700, 1348):
        d.ellipse([ex - 58, 872, ex + 58, 988], fill=copper)
        d.ellipse([ex - 26, 904, ex + 26, 956], fill=(150, 84, 44, 255))
    head_mask = mask_of(lambda dd: dd.rounded_rectangle(
        [706, 640, 1342, 1136], radius=230, fill=255))
    img.alpha_composite(clip_shading(head_mask, (254, 245, 228), (218, 190, 152),
                                     highlight_xy=(880, 760)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([706, 640, 1342, 1136], radius=230,
                        outline=(178, 146, 108, 255), width=8)

    # face plate: deep warm brown so the glowing eyes carry the expression
    face_mask = mask_of(lambda dd: dd.rounded_rectangle(
        [788, 724, 1260, 1052], radius=150, fill=255))
    img.alpha_composite(clip_shading(face_mask, (96, 62, 48), (58, 36, 30),
                                     highlight_xy=(930, 800)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([788, 724, 1260, 1052], radius=150,
                        outline=(150, 104, 70, 255), width=7)

    # rosy cheeks
    soft_ellipse(img, [818, 926, 934, 1000], (250, 140, 112, 185), blur=22)
    soft_ellipse(img, [1114, 926, 1230, 1000], (250, 140, 112, 185), blur=22)
    d = ImageDraw.Draw(img)

    # left eye: wide and round, watching the loaf; right eye: squinting
    # shut in a proud happy arc. Amber glow on both.
    soft_ellipse(img, [842, 796, 992, 946], (255, 186, 92, 150), blur=36)
    soft_ellipse(img, [1064, 796, 1214, 946], (255, 186, 92, 150), blur=36)
    d = ImageDraw.Draw(img)
    d.ellipse([872, 826, 962, 916], fill=(255, 196, 96, 255))
    d.ellipse([896, 850, 938, 892], fill=(74, 40, 22, 255))
    d.ellipse([904, 838, 928, 862], fill=(255, 250, 230, 255))
    d.arc([1078, 818, 1200, 928], start=195, end=345,
          fill=(255, 196, 96, 255), width=34)
    # raised hopeful brows
    d.arc([858, 772, 976, 856], start=200, end=330,
          fill=(255, 224, 170, 255), width=17)
    d.arc([1072, 766, 1206, 850], start=205, end=335,
          fill=(255, 224, 170, 255), width=17)

    # open proud smile
    d.pieslice([958, 922, 1092, 1036], start=8, end=172, fill=(52, 28, 24, 255))
    d.pieslice([982, 968, 1070, 1034], start=0, end=180, fill=(232, 120, 116, 255))
    d.arc([958, 922, 1092, 1036], start=8, end=172,
          fill=(255, 224, 170, 255), width=10)

    # flour dusted over the face: forehead smudge, cheek patch, nose dot
    for box, a in [([820, 700, 1080, 800], 120), 
                   ([700, 640, 920, 740], 130), ([1150, 660, 1350, 760], 100)]:
        soft_ellipse(img, box, (255, 252, 244, a), blur=24)


# ---------------------------------------------------------------- finishing
def draw_foreground(img, rng):
    d = ImageDraw.Draw(img)
    # small mixing bowl of flour, lower left, kept quiet
    soft_ellipse(img, [196, 1708, 560, 1800], (70, 36, 18, 110), blur=30)
    d = ImageDraw.Draw(img)
    d.pieslice([216, 1452, 540, 1804], start=0, end=180, fill=(168, 84, 62, 255))
    d.ellipse([216, 1566, 540, 1690], fill=(196, 108, 78, 255))
    d.ellipse([246, 1584, 510, 1672], fill=(255, 250, 240, 255))
    d.ellipse([320, 1570, 446, 1638], fill=(255, 253, 246, 255))
    # scattered flour + a few proud sparkles near the loaf
    for _ in range(60):
        x, y = rng.gauss(CX, 430), rng.gauss(1760, 70)
        r = rng.randint(4, 16)
        d.ellipse([x - r, y - r // 2, x + r, y + r // 2],
                  fill=(255, 250, 240, rng.randint(70, 170)))
    for sx, sy, sr in [(430, 330, 34), (1660, 300, 40), (1760, 560, 28),
                       (340, 640, 26)]:
        soft_ellipse(img, [sx - sr, sy - sr, sx + sr, sy + sr],
                     (255, 226, 160, 120), blur=18)
        d = ImageDraw.Draw(img)
        d.polygon([(sx, sy - sr), (sx + sr // 4, sy - sr // 4), (sx + sr, sy),
                   (sx + sr // 4, sy + sr // 4), (sx, sy + sr),
                   (sx - sr // 4, sy + sr // 4), (sx - sr, sy),
                   (sx - sr // 4, sy - sr // 4)], fill=(255, 240, 196, 235))

    # falling flour motes in the window light
    motes = layer()
    md = ImageDraw.Draw(motes)
    for _ in range(90):
        x, y = rng.gauss(CX, 480), rng.gauss(760, 420)
        r = rng.randint(3, 9)
        md.ellipse([x - r, y - r, x + r, y + r],
                   fill=(255, 252, 244, rng.randint(60, 170)))
    paste(img, motes, blur=2)

    # gentle vignette to seat the focal point
    vig = Image.new("L", (S, S), 0)
    ImageDraw.Draw(vig).ellipse([-420, -420, S + 420, S + 420], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(260))
    dark = Image.new("RGBA", (S, S), (64, 30, 16, 255))
    dark.putalpha(Image.composite(
        Image.new("L", (S, S), 0), Image.new("L", (S, S), 96), vig))
    img.alpha_composite(dark)


def render():
    rng = random.Random(20261215)
    img = layer()
    draw_kitchen(img, rng)
    draw_robot(img, rng)
    img.alpha_composite(draw_loaf_and_board())   # trophy on top of hands
    grip = ImageDraw.Draw(img)
    for gx, gy in [(648, 668), (1406, 742)]:
        for fx in (-52, 0, 52):
            grip.rounded_rectangle([gx + fx - 27, gy - 64, gx + fx + 27, gy + 44],
                                   radius=27, fill=(250, 238, 218, 255),
                                   outline=(178, 146, 108, 255), width=6)
        soft_ellipse(img, [gx - 86, gy - 70, gx + 86, gy + 30],
                     (255, 252, 244, 90), blur=16)
    draw_foreground(img, rng)
    return img.convert("RGB").resize((OUT, OUT), Image.LANCZOS)


def main():
    out = (sys.argv[1] if len(sys.argv) > 1
           else os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))
    try:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        render().save(out, "PNG", optimize=True)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        render().save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
