"""Outfits, batch A (SPEC §3.3): Princess, Superhero, Pajama Party and Ballerina, with all
their pieces. Every piece carries its outfit's number as its sortOrder.
"""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, arc_path, blob, darker, document, ellipse, lighter,
                    lune, n, on_ellipse, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)


# --- helpers local to this batch ---------------------------------------------------------

def star_d(cx, cy, r, inner=0.5, rotate=-90):
    """Path data for a five-pointed star, so it can go in a `blob` and get an outline."""
    points = []
    for i in range(10):
        radius = r if i % 2 == 0 else r * inner
        a = math.radians(rotate + i * 36)
        points.append("%s %s" % (n(cx + radius * math.cos(a)), n(cy + radius * math.sin(a))))
    return "M " + " L ".join(points) + " Z"


def sparkle(cx, cy, r, fill, opacity=None):
    """A four-pointed twinkle."""
    k = r * 0.16
    d = "M %s %s Q %s %s %s %s Q %s %s %s %s Q %s %s %s %s Q %s %s %s %s Z" % (
        n(cx), n(cy - r), n(cx + k), n(cy - k), n(cx + r), n(cy),
        n(cx + k), n(cy + k), n(cx), n(cy + r),
        n(cx - k), n(cy + k), n(cx - r), n(cy),
        n(cx - k), n(cy - k), n(cx), n(cy - r))
    return shape(d, fill, opacity)


def moon(cx, cy, r, fill, rotate=-25):
    """A crescent moon, open to the right before rotation."""
    d = "M %s %s A %s %s 0 1 0 %s %s A %s %s 0 0 1 %s %s Z" % (
        n(cx), n(cy - r), n(r), n(r), n(cx), n(cy + r), n(r * 1.35), n(r * 1.35), n(cx), n(cy - r))
    return '<path d="%s" fill="%s" transform="rotate(%s %s %s)"/>' % (d, fill, n(rotate), n(cx + r * 0.3), n(cy))


def heart(cx, cy, s, fill):
    d = "M %s %s C %s %s %s %s %s %s C %s %s %s %s %s %s Z" % (
        n(cx), n(cy + s), n(cx - 1.7 * s), n(cy - 0.1 * s), n(cx - 0.8 * s), n(cy - 1.35 * s), n(cx), n(cy - 0.45 * s),
        n(cx + 0.8 * s), n(cy - 1.35 * s), n(cx + 1.7 * s), n(cy - 0.1 * s), n(cx), n(cy + s))
    return shape(d, fill)


def quad_point(p0, c, p1, t):
    """A point on a quadratic Bézier curve."""
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0], u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1])


def quad_sub(p0, c, p1, a, b):
    """The control point of the piece of a quadratic Bézier between parameters a and b."""
    wa, wb, wc = (1 - a) * (1 - b), a * b, (1 - a) * b + a * (1 - b)
    return (wa * p0[0] + wc * c[0] + wb * p1[0], wa * p0[1] + wc * c[1] + wb * p1[1])


def ellipse_points(cx, cy, rx, ry, count, start=0.0):
    """`count` points spaced evenly by distance (not by angle) around an ellipse."""
    steps = 720
    lengths, total, previous = [0.0], 0.0, on_ellipse(cx, cy, rx, ry, start)
    for i in range(1, steps + 1):
        point = on_ellipse(cx, cy, rx, ry, start + i * 360.0 / steps)
        total += math.hypot(point[0] - previous[0], point[1] - previous[1])
        lengths.append(total)
        previous = point
    points, index = [], 0
    for k in range(count):
        target = total * k / count
        while lengths[index + 1] < target:
            index += 1
        points.append(on_ellipse(cx, cy, rx, ry, start + index * 360.0 / steps))
    return points


def slipper(side, rim=16, lip=332, scoop=-6):
    """A low-cut shoe seen from the front: the foot cover with an opening cut out of the top,
    leaving a thin rim behind the ankle, so the foot shows inside it like a real slipper.
    """
    cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
    rx_, ry_ = rig.FOOT["rx"] + FIT, rig.FOOT["ry"] + FIT
    outer = arc_path(cx, cy, rx_, ry_, 0, 180) + " A %s %s 0 0 1 %s %s Z" % (n(rx_), n(ry_), n(cx + rx_), n(cy))
    ix, iy = rx_ - rim, ry_ - rim
    x0, y0 = on_ellipse(cx, cy, ix, iy, lip)
    x1, y1 = on_ellipse(cx, cy, ix, iy, 540 - lip)
    # The opening is drawn anticlockwise, against the outer edge, so the default fill rule
    # leaves a hole.
    hole = " M %s %s A %s %s 0 0 0 %s %s Q %s %s %s %s Z" % (
        n(x0), n(y0), n(ix), n(iy), n(x1), n(y1), n(cx), n(cy - scoop), n(x0), n(y0))
    return Path(outer + hole)


def bow(cx, cy, w, h, fill, knot=None):
    """A small flat bow: two triangles and a knot."""
    return [
        shape("M %s %s L %s %s L %s %s Z" % (n(cx), n(cy), n(cx - w), n(cy - h), n(cx - w), n(cy + h)), fill),
        shape("M %s %s L %s %s L %s %s Z" % (n(cx), n(cy), n(cx + w), n(cy - h), n(cx + w), n(cy + h)), fill),
        ellipse(cx, cy, h * 0.5, h * 0.5, knot or darker(fill, 0.08)),
    ]


# =========================================================================================
# 10 — Princess
# =========================================================================================

GOWN, GOWN_LIGHT, GOWN_BODICE = "#FFA3C2", "#FFD6E4", LAVENDER
GOLD_LIGHT = "#FFEFB5"


def princess_gown():
    waist_y, hem_y, hem_half, hem_drop = 972, 1252, 338, 76
    lx, ly = rig.torso_point(waist_y, LEFT)
    rx_, ry_ = rig.torso_point(waist_y, RIGHT)
    grown_rx, grown_ry = rig.TORSO["rx"] + FIT, rig.TORSO["ry"] + FIT
    hem_l, hem_c, hem_r = (500 - hem_half, hem_y), (500, hem_y + hem_drop), (500 + hem_half, hem_y)

    parts = []
    # Puff sleeves, each gathered into a little band, behind the bodice.
    for side in SIDES:
        px, py = rig.arm_point(side, 0.16)
        parts += [
            blob([rig.arm_band(side, 0.34, 0.5)], "#FFF7FB", "#E9B9CE"),
            blob(rig.sleeve(side, 0.2) + [Ellipse(px, py, 94, 76, rotate=-side * 31.8)], GOWN_BODICE),
            sparkle(px + side * 36, py - 14, 18, WHITE),
        ]

    # Petticoat ruffle peeking out under the hem.
    ruffle = [Ellipse(x, y, 32) for x, y in (quad_point(hem_l, hem_c, hem_r, 0.035 + 0.93 * i / 12.0)
                                              for i in range(13))]
    parts.append(blob(ruffle, "#FFF7FB", "#E9B9CE"))

    # Bell-shaped skirt (it contains rig.dress(waist_y, hem_y, ...), so the body is covered).
    skirt = Path("M %s %s C %s %s %s %s %s %s A %s %s 0 1 1 %s %s C %s %s %s %s %s %s Q %s %s %s %s Z" % (
        n(hem_l[0]), n(hem_l[1]), n(hem_l[0] + 4), n(hem_y - 130), n(lx - 44), n(ly + 76), n(lx), n(ly),
        n(grown_rx), n(grown_ry), n(rx_), n(ry_),
        n(rx_ + 44), n(ry_ + 76), n(hem_r[0] - 4), n(hem_y - 130), n(hem_r[0]), n(hem_r[1]),
        n(hem_c[0]), n(hem_c[1]), n(hem_l[0]), n(hem_l[1])))
    parts.append(blob([skirt], GOWN))

    # Lighter front panel, opening like curtains from the waist.
    a, b = 0.27, 0.73
    p_l, p_r = quad_point(hem_l, hem_c, hem_r, a), quad_point(hem_l, hem_c, hem_r, b)
    p_c = quad_sub(hem_l, hem_c, hem_r, a, b)
    left_edge = "C 432 1090 %s %s %s %s" % (n(p_l[0] + 26), n(p_l[1] - 120), n(p_l[0]), n(p_l[1]))
    parts.append(shape("M 500 960 %s Q %s %s %s %s C %s %s 568 1090 500 960 Z" % (
        left_edge, n(p_c[0]), n(p_c[1]), n(p_r[0]), n(p_r[1]), n(p_r[0] - 26), n(p_r[1] - 120)), GOWN_LIGHT))
    parts.append(stroke("M 500 960 %s" % left_edge, SUNSHINE, 9, cap="butt"))
    parts.append(stroke("M 500 960 C 568 1090 %s %s %s %s" % (n(p_r[0] - 26), n(p_r[1] - 120), n(p_r[0]), n(p_r[1])),
                        SUNSHINE, 9, cap="butt"))
    for x, y, r in ((300, 1090, 22), (248, 1200, 17), (352, 1220, 20)):
        parts += [sparkle(x, y, r, WHITE), sparkle(1000 - x, y, r, WHITE)]
    for x, y, r in ((500, 1120, 20), (462, 1220, 15), (538, 1220, 15)):
        parts.append(sparkle(x, y, r, SUNSHINE))

    # Bodice with a golden sash and a gem.
    bodice_y = waist_y + 6
    bx, _ = rig.torso_point(bodice_y, LEFT)
    parts += [
        blob([rig.torso_cover(bodice_y, hem_drop=46)], GOWN_BODICE),
        stroke("M %s %s Q 500 %s %s %s" % (n(bx + 2), bodice_y - 9, bodice_y + 37, n(1000 - bx - 2), bodice_y - 9),
               SUNSHINE, 18, cap="butt"),
        sparkle(500, 858, 34, WHITE),
        blob([Ellipse(500, bodice_y + 12, 22)], BUBBLEGUM, darker(SUNSHINE, 0.2)),
        ellipse(493, bodice_y + 5, 7, 5, WHITE, opacity=0.8),
    ]
    return parts


wearable("princess-gown", "Princess Gown", "fullBody", 10, princess_gown(), crop=[70, 610, 860, 860])


def tiara():
    gold = SUNSHINE
    band = Path("M 384 280 L 376 226 L 392 200 L 418 228 L 444 168 L 470 214 L 500 118 L 530 214 L 556 168 "
                "L 582 228 L 608 200 L 624 226 L 616 280 Q 500 238 384 280 Z")
    tips = [Ellipse(x, y, 11) for x, y in ((392, 198), (444, 166), (500, 116), (556, 166), (608, 198))]
    return [
        blob([band] + tips, gold),
        stroke("M 394 264 Q 500 226 606 264", GOLD_LIGHT, 9),
        blob([Ellipse(500, 196, 19, 22)], BUBBLEGUM, BERRY),
        ellipse(494, 188, 6, 5, WHITE, opacity=0.85),
        ellipse(444, 212, 10, 10, LAVENDER),
        ellipse(556, 212, 10, 10, LAVENDER),
    ]


wearable("tiara", "Tiara", "head", 10, tiara(), crop=[330, 30, 340, 340])


def sparkle_slippers():
    glass = "#BFE5FA"
    parts = []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        parts += [
            blob([slipper(side)], glass),
            ellipse(cx, cy + 34, 78, 30, lighter(glass, 0.07)),
            blob([Path(star_d(cx, cy + 30, 25))], SUNSHINE),
            sparkle(cx - 64, cy + 22, 15, WHITE),
            sparkle(cx + 62, cy + 34, 12, WHITE),
        ]
    return parts


wearable("sparkle-slippers", "Sparkle Slippers", "feet", 10, sparkle_slippers(), crop=[250, 1110, 500, 500])


def star_wand():
    px, py = mx(rig.PAW[0], RIGHT), rig.PAW[1]
    cx, cy, r = px + 40, py - 192, 84
    return [
        blob([Capsule(px + 4, py + 46, cx - 6, cy + 30, 16)], "#FFA3C2"),
        blob([Path(star_d(cx, cy, r, inner=0.52))], SUNSHINE),
        shape(star_d(cx, cy + 2, r * 0.5, inner=0.52), GOLD_LIGHT),
        sparkle(cx - 96, cy - 62, 22, SUNSHINE),
        sparkle(cx + 86, cy + 70, 17, SUNSHINE),
        sparkle(cx + 92, cy - 78, 13, BUBBLEGUM),
    ]


wearable("star-wand", "Star Wand", "heldRight", 10, star_wand(), crop=[628, 705, 390, 390])

outfit("princess", "Princess", 10, ["princess-gown", "tiara", "sparkle-slippers", "star-wand"])


# =========================================================================================
# 20 — Superhero
# =========================================================================================

HERO_BLUE, HERO_RED = "#7DBDF2", "#F2666F"


def hero_suit():
    parts = []
    for side in SIDES:
        parts += [blob(rig.sleeve(side, 0.82), HERO_BLUE), cuff(side, 0.765, SUNSHINE, 24)]
    shapes = [rig.torso(FIT)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, 0.64)
    parts.append(blob(shapes, HERO_BLUE))
    belt_y = 1044
    bx, _ = rig.torso_point(belt_y, LEFT)
    parts += [
        # Belt with a buckle.
        stroke("M %s %s Q 500 %s %s %s" % (n(bx + 2), belt_y, belt_y + 26, n(1000 - bx - 2), belt_y),
               SUNSHINE, 26, cap="butt"),
        blob([Rect(474, belt_y - 7, 52, 40, 10)], GOLD_LIGHT, darker(SUNSHINE, 0.2)),
        # Star emblem.
        blob([Ellipse(500, 900, 70)], HERO_RED),
        star(500, 903, 50, SUNSHINE, inner=0.5),
    ]
    return parts


wearable("hero-suit", "Hero Suit", "fullBody", 20, hero_suit(), crop=[110, 610, 780, 780])


def hero_mask():
    red = HERO_RED
    outer = ("M 292 432 C 326 388 432 386 500 420 C 568 386 674 388 708 432 C 722 492 668 540 600 536 "
             "C 556 534 530 500 500 494 C 470 500 444 534 400 536 C 332 540 278 492 292 432 Z")
    holes = ""
    for side in SIDES:
        x, y, hx, hy = mx(rig.EYE[0], side), rig.EYE[1] + 2, 47, 43
        # Drawn anticlockwise, against the outer edge, so the default fill rule leaves a hole.
        holes += " M %s %s A %s %s 0 1 0 %s %s A %s %s 0 1 0 %s %s Z" % (
            n(x + hx), n(y), hx, hy, n(x - hx), n(y), hx, hy, n(x + hx), n(y))
    parts = []
    for side in SIDES:
        parts.append(stroke("M %s 446 L %s 432" % (n(mx(300, side)), n(mx(240, side))), darker(red, 0.1), 20, cap="butt"))
    parts.append(blob([Path(outer + holes)], red))
    for side in SIDES:
        parts.append(stroke("M %s 420 Q %s 404 %s 408" % (n(mx(330, side)), n(mx(360, side)), n(mx(396, side))),
                            WHITE, 7, opacity=0.6))
    return parts


wearable("hero-mask", "Hero Mask", "face", 20, hero_mask(), crop=[220, 190, 560, 560])


def hero_cape_back():
    red = HERO_RED

    def hem_y(x):
        return 1236 + 34 * (1 - ((x - 500) / 420.0) ** 2)

    scallops, x_left, x_right = 5, 80, 920
    # The stand-up collar at the top is hidden behind the head when worn; it shows on the tile.
    d = ("M 380 700 C 350 672 338 642 346 606 C 390 642 440 668 500 676 C 560 668 610 642 654 606 "
         "C 662 642 650 672 620 700 C 800 740 940 1000 %s %s" % (x_right, n(hem_y(x_right))))
    xs = [x_right - i * (x_right - x_left) / float(scallops) for i in range(scallops + 1)]
    for a, b in zip(xs, xs[1:]):
        d += " Q %s %s %s %s" % (n((a + b) / 2), n(hem_y((a + b) / 2) + 40), n(b), n(hem_y(b)))
    d += " C 60 1000 200 740 380 700 Z"
    return [
        blob([Path(d)], red),
        stroke("M 432 716 C 392 900 340 1080 322 1262", darker(red, 0.1), 7),
        stroke("M 568 716 C 608 900 660 1080 678 1262", darker(red, 0.1), 7),
        stroke("M 330 760 C 240 900 180 1080 174 1250", darker(red, 0.1), 7),
        stroke("M 670 760 C 760 900 820 1080 826 1250", darker(red, 0.1), 7),
    ]


def hero_cape_clasp():
    return [
        blob([Path("M 362 698 Q 500 752 638 698 L 650 738 Q 500 802 350 738 Z")], HERO_RED),
        blob([Ellipse(500, 768, 27)], SUNSHINE),
        star(500, 769, 17, WHITE),
    ]


wearable("hero-cape", "Hero Cape", "back", 20, crop=[60, 510, 880, 880],
         layers=[("cape", hero_cape_back(), None), ("clasp", hero_cape_clasp(), "neck")])


def hero_boots():
    red = HERO_RED
    parts = []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        rx_, ry_ = rig.FOOT["rx"] + FIT, rig.FOOT["ry"] + FIT
        parts += [
            blob([rig.leg_band(side, 0.4, 1.0), rig.foot_cover(side)], red),
            cuff(side, 0.465, SUNSHINE, 26, rig.leg_point, rig.LEG_WIDTH),
            lune(cx, cy, rx_, ry_, 14, 166, darker(red, 0.1), flatness=1.5),
            ellipse(cx - 34, cy - 8, 30, 14, WHITE, opacity=0.45, rotate=-14),
        ]
    return parts


wearable("hero-boots", "Hero Boots", "feet", 20, hero_boots(), crop=[240, 1070, 520, 520])

outfit("superhero", "Superhero", 20, ["hero-suit", "hero-mask", "hero-cape", "hero-boots"])


# =========================================================================================
# 30 — Pajama Party
# =========================================================================================

PJ = "#A9D6F7"
PJ_TRIM = "#FFFDF8"


def pj_top():
    parts = []
    for side in SIDES:
        sx, sy = rig.arm_point(side, 0.42)
        parts += [blob(rig.sleeve(side, 0.82), PJ), cuff(side, 0.77, PJ_TRIM, 22), star(sx, sy, 17, SUNSHINE)]
    hem_y = 1040
    hx, _ = rig.torso_point(hem_y, LEFT)
    parts += [
        blob([rig.torso_cover(hem_y, hem_drop=24)], PJ),
        stroke("M %s %s Q 500 %s %s %s" % (n(hx + 6), hem_y - 15, hem_y + 9, n(1000 - hx - 6), hem_y - 15),
               PJ_TRIM, 11, cap="butt"),
        stroke("M 500 760 L 500 1040", darker(PJ, 0.1), 5, cap="butt"),
    ]
    # Notched collar tucked under the chin.
    collar = [Path("M 500 768 L %s 706 Q %s 768 %s 812 Z" % (n(mx(424, side)), n(mx(398, side)), n(mx(446, side))))
              for side in SIDES]
    parts.append(blob(collar, PJ_TRIM, darker(PJ, 0.14)))
    for y in (842, 914, 986):
        parts.append(blob([Ellipse(500, y, 13)], PJ_TRIM, darker(PJ, 0.14)))
    for x, y, r in ((396, 862, 21), (612, 938, 21), (352, 968, 15), (640, 838, 15)):
        parts.append(star(x, y, r, SUNSHINE))
    for x, y, r in ((600, 866, 19), (404, 950, 19)):
        parts.append(moon(x, y, r, WHITE))
    return parts


wearable("pj-top", "Starry Pajama Top", "top", 30, pj_top(), crop=[150, 580, 700, 700])


def pj_bottoms():
    shapes = [rig.pelvis(985)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, 0.84)
    parts = [blob(shapes, PJ)]
    parts.append(stroke("M 284 994 L 716 994", PJ_TRIM, 18, cap="butt"))
    parts += [cuff(side, 0.79, PJ_TRIM, 20, rig.leg_point, rig.LEG_WIDTH) for side in SIDES]
    # Drawstring bow.
    parts += [
        stroke("M 500 1006 Q 478 1046 470 1062 M 500 1006 Q 522 1046 530 1062", SUNSHINE, 8),
        stroke("M 500 1006 C 440 980 440 1036 500 1006 C 560 980 560 1036 500 1006", SUNSHINE, 8),
    ]
    for x, y, r in ((372, 1070, 19), (628, 1160, 19), (420, 1232, 15), (560, 1090, 13), (356, 1236, 12)):
        parts.append(star(x, y, r, SUNSHINE))
    for x, y, r in ((618, 1068, 17), (388, 1158, 17), (590, 1232, 14)):
        parts.append(moon(x, y, r, WHITE))
    return parts


wearable("pj-bottoms", "Starry Pajama Pants", "bottom", 30, pj_bottoms())


def fuzzy_slippers():
    fabric, fluff, fluff_line = MINT, "#FFFDF8", "#DCCFC0"
    parts = []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        rx_, ry_ = rig.FOOT["rx"] + FIT, rig.FOOT["ry"] + FIT
        # The inside of the slipper above the fluffy trim, then the toe below it.
        trim = [quad_point((cx - 104, cy - 34), (cx, cy + 4), (cx + 104, cy - 34), i / 6.0) for i in range(7)]
        parts += [
            blob([rig.foot_cover(side)], fabric),
            lune(cx, cy, rx_, ry_, 200, 340, darker(fabric, 0.12), flatness=0.9),
            blob([Ellipse(x, y, 24) for x, y in trim], fluff, fluff_line),
            blob([Ellipse(cx, cy + 34, 23)], fluff, fluff_line),
        ]
    return parts


wearable("fuzzy-slippers", "Fuzzy Slippers", "feet", 30, fuzzy_slippers(), crop=[250, 1110, 500, 500])


def sleep_cap():
    fluff, fluff_line = "#FFFDF8", "#DCCFC0"
    body = Path("M 326 312 C 322 190 410 92 540 88 C 640 85 724 132 752 214 C 716 176 676 168 644 188 "
                "C 664 222 674 266 674 312 Q 500 276 326 312 Z")
    return [
        blob([body], PJ),
        stroke("M 644 188 C 612 176 584 180 560 196", darker(PJ, 0.12), 6),
        star(430, 206, 24, SUNSHINE),
        star(548, 150, 18, SUNSHINE),
        moon(592, 244, 17, WHITE),
        blob([Ellipse(756, 236, 40)], fluff, fluff_line),
        blob([Ellipse(x, y, 28) for x, y in (quad_point((334, 302), (500, 250), (666, 302), i / 9.0)
                                             for i in range(10))], fluff, fluff_line),
    ]


wearable("sleep-cap", "Sleepy Cap", "head", 30, sleep_cap(), crop=[285, 0, 530, 530])


def storybook():
    px, py = rig.PAW
    cover, pages = "#B59AF0", "#FFF9EE"
    x, y, w, h = px - 94, py - 4, 164, 204
    ribbon_x, ribbon_y = x + 112, y + h + 6
    return [
        '<g transform="rotate(8 %s %s)">' % (n(px), n(py)),
        blob([Path("M %s %s L %s %s L %s %s L %s %s L %s %s Z" % (
            n(ribbon_x), n(ribbon_y), n(ribbon_x + 24), n(ribbon_y), n(ribbon_x + 24), n(ribbon_y + 50),
            n(ribbon_x + 12), n(ribbon_y + 36), n(ribbon_x), n(ribbon_y + 50)))], BUBBLEGUM),
        blob([Rect(x + 12, y + 12, w, h, 14)], pages, "#D9CDBE"),
        stroke("M %s %s L %s %s" % (n(x + w + 4), n(y + 30), n(x + w + 4), n(y + h - 4)), "#D9CDBE", 3),
        blob([Rect(x, y, w, h, 16)], cover),
        shape("M %s %s L %s %s L %s %s L %s %s Q %s %s %s %s L %s %s Q %s %s %s %s Z" % (
            n(x + 16), n(y), n(x + 30), n(y), n(x + 30), n(y + h), n(x + 16), n(y + h),
            n(x), n(y + h), n(x), n(y + h - 16), n(x), n(y + 16), n(x), n(y), n(x + 16), n(y)),
            darker(cover, 0.08)),
        moon(x + 84, y + 96, 40, SUNSHINE),
        star(x + 128, y + 52, 17, WHITE),
        star(x + 62, y + 164, 13, WHITE),
        star(x + 132, y + 152, 10, WHITE),
        '</g>',
    ]


wearable("storybook", "Storybook", "heldLeft", 30, storybook(), crop=[40, 965, 330, 330])

outfit("pajama-party", "Pajama Party", 30, ["pj-top", "pj-bottoms", "fuzzy-slippers", "sleep-cap", "storybook"])


# =========================================================================================
# 40 — Ballerina
# =========================================================================================

LEOTARD, TULLE, TULLE_LIGHT, SATIN = "#FF8FB1", "#FFC0D5", "#FFE2EC", "#FFB1C8"


def tutu_layer(cx, cy, rx_, ry_, bump, count, fill, line):
    shapes = [Ellipse(cx, cy, rx_, ry_)]
    shapes += [Ellipse(x, y, bump) for x, y in ellipse_points(cx, cy, rx_, ry_, count, start=90)]
    return blob(shapes, fill, line)


def tutu_leotard():
    waist_y = 1052
    wx, _ = rig.torso_point(waist_y, LEFT)
    parts = [
        blob([rig.torso(FIT)], LEOTARD),
        tutu_layer(500, 1100, 316, 62, 34, 26, TULLE, darker(TULLE, 0.14)),
        tutu_layer(500, 1080, 258, 44, 28, 24, TULLE_LIGHT, darker(TULLE, 0.1)),
    ]
    # Pleats fanning out from the waist.
    for dx in (-190, -120, -55, 0, 55, 120, 190):
        parts.append(stroke("M %s %s L %s %s" % (n(500 + dx * 0.55), n(1088 - abs(dx) * 0.05),
                                                 n(500 + dx), n(1132 - abs(dx) * 0.12)),
                            darker(TULLE, 0.06), 5))
    parts += [
        blob([rig.torso_cover(waist_y, hem_drop=40)], LEOTARD),
        stroke("M %s %s Q 500 %s %s %s" % (n(wx + 2), waist_y - 10, waist_y + 30, n(1000 - wx - 2), waist_y - 10),
               BERRY, 14, cap="butt"),
    ]
    parts += bow(500, waist_y + 12, 40, 24, BERRY)
    parts.append(heart(500, 872, 30, WHITE))
    return parts


wearable("tutu-leotard", "Ballet Tutu", "fullBody", 40, tutu_leotard(), crop=[110, 560, 780, 780])


def ballet_slippers():
    parts = []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        top, low = rig.leg_point(side, 0.47), rig.leg_point(side, 0.8)
        half, band = rig.LEG_WIDTH / 2 + 8, 18
        ribbons = []
        for direction in (-1, 1):
            x0, x1 = top[0] + direction * half, low[0] - direction * half
            ribbons.append(Path("M %s %s L %s %s L %s %s L %s %s Z" % (
                n(x0), n(top[1]), n(x1), n(low[1]), n(x1), n(low[1] + band), n(x0), n(top[1] + band))))
        parts += [
            blob(ribbons, SATIN),
            blob([slipper(side)], SATIN),
            ellipse(cx, cy + 34, 74, 28, lighter(SATIN, 0.06)),
        ]
        parts += bow(cx, cy - 8, 26, 15, BERRY)
    return parts


wearable("ballet-slippers", "Ballet Slippers", "feet", 40, ballet_slippers(), crop=[240, 1060, 520, 520])


def bun_bow():
    fabric = "#FF9DBB"
    loops = [Path("M 500 226 C %s 150 %s 112 %s 166 C %s 214 %s 292 %s 302 C %s 312 %s 274 500 226 Z" % (
        n(mx(440, side)), n(mx(346, side)), n(mx(330, side)), n(mx(318, side)), n(mx(326, side)), n(mx(358, side)),
        n(mx(398, side)), n(mx(458, side)))) for side in SIDES]
    parts = [blob(loops, fabric)]
    for side in SIDES:
        parts += [
            shape("M 500 226 L %s 190 Q %s 228 %s 268 Z" % (n(mx(424, side)), n(mx(410, side)), n(mx(424, side))),
                  darker(fabric, 0.09)),
            stroke("M %s 176 Q %s 150 %s 150" % (n(mx(352, side)), n(mx(364, side)), n(mx(392, side))),
                   WHITE, 8, opacity=0.7),
        ]
    parts += [
        blob([Ellipse(500, 228, 36, 44)], fabric),
        ellipse(492, 214, 10, 13, WHITE, opacity=0.5),
    ]
    return parts


wearable("bun-bow", "Ballet Bow", "head", 40, bun_bow(), crop=[300, 20, 400, 400])

outfit("ballerina", "Ballerina", 40, ["tutu-leotard", "ballet-slippers", "bun-bow"])
