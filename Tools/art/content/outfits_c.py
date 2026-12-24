"""Four outfits and their pieces (SPEC §3.3): Fairy, Birthday Party, Snow Day, Beach Day."""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, on_ellipse, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)

# Extra colours used by this batch.
LEAF = "#A9E2A0"          # leaves, stems, watermelon rind
PETAL_PALE = "#FFC4D8"    # lighter pink for petals, tulle and ice cream
CREAM_LINE = "#E6D2BD"    # outline for white and cream things
STRAW = "#F6D88E"
WAFFLE = "#F4C988"
CORAL = "#FF7C86"
TEAL = "#4FC6D6"
GROWN_RX, GROWN_RY = rig.TORSO["rx"] + FIT, rig.TORSO["ry"] + FIT


# --- helpers local to this module ---------------------------------------------------------

def quad_point(p0, c, p1, t):
    """A point on a quadratic curve."""
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0], u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1])


def side_path(side, *segments):
    """Path data from segments such as ("M", x, y) or ("C", x1, y1, x2, y2, x, y), drawn for the
    screen-left side and mirrored for the right. Do not use arcs here (their sweep would flip)."""
    out = []
    for segment in segments:
        numbers = [n(mx(v, side)) if i % 2 == 0 else n(v) for i, v in enumerate(segment[1:])]
        out.append(" ".join([segment[0]] + numbers))
    return " ".join(out)


def flower(cx, cy, r, color, centre=SUNSHINE, line=None, petals=5, turn=-90, width=5):
    """A little daisy of overall radius r: round petals with one shared outline, and a centre."""
    petal_r = r * 0.46
    ring = r - petal_r
    shapes = []
    for i in range(petals):
        a = math.radians(turn + i * 360.0 / petals)
        shapes.append(Ellipse(cx + ring * math.cos(a), cy + ring * math.sin(a), petal_r))
    return [blob(shapes, color, line, width=width), ellipse(cx, cy, r * 0.36, r * 0.36, centre)]


def fluff(cx, cy, r, color, line=None, bumps=8):
    """A fluffy ball (pom-pom) of overall radius r."""
    shapes = [Ellipse(cx, cy, r * 0.8)]
    for i in range(bumps):
        a = math.radians(i * 360.0 / bumps + 12)
        shapes.append(Ellipse(cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a), r * 0.38))
    return blob(shapes, color, line)


def petal_d(x0, y0, length, width, lean):
    """Path data for a petal hanging from (x0, y0), leaning `lean` degrees (positive = screen right)."""
    a = math.radians(-lean)
    half = width / 2 / 0.74

    def p(x, y):
        return "%s %s" % (n(x0 + x * math.cos(a) - y * math.sin(a)), n(y0 + x * math.sin(a) + y * math.cos(a)))

    return "M %s C %s %s %s C %s %s %s Z" % (
        p(0, 0), p(half * 0.9, length * 0.2), p(half * 1.05, length * 0.82), p(0, length),
        p(-half * 1.05, length * 0.82), p(-half * 0.9, length * 0.2), p(0, 0))


def torso_stripe(y0, y1, color):
    """A horizontal band across the clothed torso from y0 down to y1, following its edge exactly."""
    lx0, _ = rig.torso_point(y0, LEFT)
    rx0, _ = rig.torso_point(y0, RIGHT)
    lx1, _ = rig.torso_point(y1, LEFT)
    rx1, _ = rig.torso_point(y1, RIGHT)
    return shape("M %s %s L %s %s A %s %s 0 0 1 %s %s L %s %s A %s %s 0 0 1 %s %s Z" % (
        n(lx0), n(y0), n(rx0), n(y0), n(GROWN_RX), n(GROWN_RY), n(rx1), n(y1),
        n(lx1), n(y1), n(GROWN_RX), n(GROWN_RY), n(lx0), n(y0)), color)


def band_across(x0, y0, x1, y1, t, length, width, color):
    """A flat band of `length` across a strip that runs from (x0, y0) to (x1, y1), centred at t."""
    total = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / total, (y1 - y0) / total
    cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
    return Stick(cx - ux * length / 2, cy - uy * length / 2, cx + ux * length / 2, cy + uy * length / 2,
                 width).fill(color)


# ==========================================================================================
# Fairy
# ==========================================================================================

def petal_dress():
    deep, pale, bodice = BUBBLEGUM, PETAL_PALE, LEAF
    waist_y = 985
    # A plain dress underneath guarantees the body is covered; the petals hang over it.
    parts = [blob([rig.dress(waist_y - 10, 1180, 236, hem_drop=30)], darker(deep, 0.07))]
    # Outer petals first, so the overlaps come out the same on both sides.
    for x, lean, length in ((-160, -22, 246), (160, 22, 246), (-98, -14, 258), (98, 14, 258), (-34, -5, 264), (34, 5, 264)):
        parts.append(blob([Path(petal_d(500 + x, waist_y - 14, length, 120, lean))], deep))
    for x, lean, length in ((-128, -19, 204), (128, 19, 204), (-66, -10, 214), (66, 10, 214), (0, 0, 222)):
        parts.append(blob([Path(petal_d(500 + x, waist_y - 14, length, 114, lean))], pale))
        tip = (500 + x + (length - 44) * math.sin(math.radians(lean)), waist_y - 14 + (length - 44) * math.cos(math.radians(lean)))
        base = (500 + x + 70 * math.sin(math.radians(lean)), waist_y - 14 + 70 * math.cos(math.radians(lean)))
        parts.append(stroke("M %s %s L %s %s" % (n(base[0]), n(base[1]), n(tip[0]), n(tip[1])), WHITE, 6, opacity=0.6))
    # Leafy bodice with a scalloped waist.
    lx, _ = rig.torso_point(waist_y, LEFT)
    rx_, _ = rig.torso_point(waist_y, RIGHT)
    shapes = [rig.torso_cover(waist_y, hem_drop=26)]
    for i in range(8):
        x, y = quad_point((lx + 22, waist_y), (500, waist_y + 26), (rx_ - 22, waist_y), i / 7.0)
        shapes.append(Ellipse(x, y + 6, 31))
    parts.append(blob(shapes, bodice))
    parts.append(stitch("M 372 800 Q 500 846 628 800", darker(bodice, 0.2)))
    parts += flower(500, 900, 44, WHITE, line=CREAM_LINE)
    return parts


wearable("petal-dress", "Petal Dress", "fullBody", 90, petal_dress(), crop=[170, 630, 660, 660])


def fairy_wings():
    upper, lower = "#DCCDFB", "#FFCFE0"
    upper_line, lower_line = darker(LAVENDER, 0.05), darker(BUBBLEGUM, 0.02)
    parts = []
    for side in SIDES:
        lower_d = side_path(side, ("M", 470, 900), ("C", 360, 950, 170, 980, 82, 1066),
                            ("C", 22, 1136, 56, 1250, 160, 1246), ("C", 290, 1230, 420, 1100, 470, 980), ("Z",))
        upper_d = side_path(side, ("M", 470, 860), ("C", 400, 720, 250, 420, 132, 356),
                            ("C", 62, 322, 28, 420, 42, 540), ("C", 58, 680, 220, 830, 470, 900), ("Z",))
        parts += [
            shape(lower_d, lower, opacity=0.8), stroke(lower_d, lower_line, 6),
            stroke(side_path(side, ("M", 420, 980), ("C", 300, 1040, 190, 1100, 118, 1168)), WHITE, 6, opacity=0.7),
            shape(upper_d, upper, opacity=0.8), stroke(upper_d, upper_line, 6),
            stroke(side_path(side, ("M", 430, 830), ("C", 330, 690, 220, 520, 138, 432)), WHITE, 6, opacity=0.7),
            stroke(side_path(side, ("M", 420, 852), ("C", 290, 780, 170, 690, 96, 600)), WHITE, 6, opacity=0.7),
            star(mx(98, side), 478, 20, WHITE), star(mx(150, side), 640, 13, WHITE),
            star(mx(120, side), 1120, 14, WHITE),
        ]
    return parts


wearable("fairy-wings", "Fairy Wings", "back", 90, fairy_wings(), crop=[10, 300, 980, 980])


def flower_crown():
    cx, cy, rx_, ry_ = 500, 480, 250, 222
    x0, y0 = on_ellipse(cx, cy, rx_, ry_, 270 - 39)
    x1, y1 = on_ellipse(cx, cy, rx_, ry_, 270 + 39)
    vine = "M %s %s A %s %s 0 0 1 %s %s" % (n(x0), n(y0), rx_, ry_, n(x1), n(y1))
    parts = [stroke(vine, darker(LEAF, 0.2), 24), stroke(vine, LEAF, 12)]
    # Leaves poking out between the flowers.
    leaves = []
    for angle in (-40, -24, -8, 8, 24, 40):
        x, y = on_ellipse(cx, cy, rx_, ry_ + 14, 270 + angle)
        leaves.append(Ellipse(x, y, 15, 27, rotate=angle))
    parts.append(blob(leaves, LEAF, width=5))
    for angle, r, color, line in ((-32, 30, LAVENDER, None), (32, 30, LAVENDER, None),
                                  (-16, 35, WHITE, CREAM_LINE), (16, 35, WHITE, CREAM_LINE),
                                  (0, 42, BUBBLEGUM, None)):
        x, y = on_ellipse(cx, cy, rx_, ry_, 270 + angle)
        parts += flower(x, y, r, color, line=line, turn=-90 + angle)
    return parts


wearable("flower-crown", "Flower Crown", "head", 90, flower_crown(), crop=[295, 70, 410, 410])


def flower_basket():
    px, py = rig.PAW
    straw, weave = STRAW, darker(STRAW, 0.22)
    handle = "M %s %s C %s %s %s %s %s %s" % (px - 60, py + 92, px - 74, py - 38, px + 74, py - 38, px + 60, py + 92)
    parts = [stroke(handle, weave, 24), stroke(handle, straw, 12)]
    # Leaves and flowers peeking over the rim.
    parts.append(blob([Ellipse(px - 78, py + 70, 16, 30, rotate=-50), Ellipse(px + 78, py + 70, 16, 30, rotate=50),
                       Ellipse(px - 2, py + 34, 16, 28)], LEAF, width=5))
    parts += flower(px - 44, py + 62, 34, BUBBLEGUM, turn=-70)
    parts += flower(px + 44, py + 62, 34, LAVENDER, turn=-110)
    parts += flower(px, py + 52, 36, WHITE, line=CREAM_LINE)
    body = Path("M %s %s L %s %s L %s %s Q %s %s %s %s Z" % (
        px - 82, py + 92, px + 82, py + 92, px + 62, py + 176, px, py + 200, px - 62, py + 176))
    parts.append(blob([body], straw, weave))
    for dx in (-40, 0, 40):
        parts.append(stroke("M %s %s L %s %s" % (px + dx, py + 112, n(px + dx * 0.8), py + 176), weave, 5, opacity=0.7))
    parts.append(stroke("M %s %s Q %s %s %s %s" % (px - 66, py + 142, px, py + 158, px + 66, py + 142), weave, 5, opacity=0.7))
    parts.append(blob([Capsule(px - 80, py + 96, px + 80, py + 96, 22)], lighter(straw, 0.04), weave))
    return parts


wearable("flower-basket", "Flower Basket", "heldLeft", 90, flower_basket(), crop=[60, 945, 310, 310])

outfit("fairy", "Fairy", 90, ["petal-dress", "fairy-wings", "flower-crown", "flower-basket"])


# ==========================================================================================
# Birthday Party
# ==========================================================================================

def party_tee():
    fabric, trim = SKY, SUNSHINE
    parts = []
    for side in SIDES:
        parts += [blob(rig.sleeve(side, 0.46), fabric), cuff(side, 0.42, trim, 20)]
    parts.append(blob([rig.torso_cover(1020)], fabric))
    parts.append(stroke("M 300 1012 Q 500 1036 700 1012", trim, 12, cap="butt"))
    # Confetti.
    for x, y, color in ((392, 836, BUBBLEGUM), (612, 842, SUNSHINE), (352, 934, WHITE), (646, 926, BUBBLEGUM),
                        (404, 984, SUNSHINE), (598, 986, WHITE), (560, 800, WHITE), (446, 800, LAVENDER)):
        parts.append(ellipse(x, y, 10, 10, color))
    for x, y, angle, color in ((350, 878, 35, LAVENDER), (652, 872, -40, WHITE), (640, 976, 30, LAVENDER),
                               (362, 986, -30, BUBBLEGUM)):
        dx, dy = 13 * math.cos(math.radians(angle)), 13 * math.sin(math.radians(angle))
        parts.append(stroke("M %s %s L %s %s" % (n(x - dx), n(y - dy), n(x + dx), n(y + dy)), color, 10))
    # A birthday cake with one candle.
    parts += [
        blob([Rect(490, 846, 20, 52, 8)], SUNSHINE),
        ellipse(500, 832, 11, 16, "#FF9A5C"),
        blob([Rect(434, 912, 132, 72, 16)], BUBBLEGUM),
        blob([Rect(428, 892, 144, 34, 17), Ellipse(456, 926, 15), Ellipse(500, 930, 16), Ellipse(544, 926, 15)],
             WHITE, CREAM_LINE),
        ellipse(466, 962, 8, 8, WHITE), ellipse(500, 968, 8, 8, WHITE), ellipse(534, 962, 8, 8, WHITE),
    ]
    return parts


wearable("party-tee", "Party Tee", "top", 100, party_tee())


def tutu_skirt():
    waist_y = 985
    parts = []
    for hem_y, hem_half, drop, r, count, color in ((1196, 282, 40, 37, 10, BUBBLEGUM),
                                                    (1132, 264, 36, 34, 10, lighter(BUBBLEGUM, 0.07)),
                                                    (1070, 246, 30, 31, 10, "#FFD3E1")):
        shapes = [rig.skirt(waist_y, hem_y, hem_half, hem_drop=drop)]
        for i in range(count):
            x, y = quad_point((500 - hem_half + 12, hem_y), (500, hem_y + drop), (500 + hem_half - 12, hem_y),
                              i / (count - 1.0))
            shapes.append(Ellipse(x, y, r))
        parts.append(blob(shapes, color, darker(BUBBLEGUM, 0.06)))
    for x, y, r in ((330, 1168, 13), (448, 1196, 11), (560, 1196, 13), (676, 1166, 11), (388, 1112, 11),
                    (500, 1128, 13), (618, 1110, 11), (440, 1052, 10), (566, 1052, 10)):
        parts.append(star(x, y, r, WHITE))
    # Satin waistband (tucked under most tops, but it shows on the tile and with short tops).
    parts.append(stroke("M 288 986 Q 500 968 712 986", BERRY, 20, cap="butt"))
    return parts


wearable("tutu-skirt", "Tutu Skirt", "bottom", 100, tutu_skirt(), crop=[160, 770, 680, 680])


def party_hat():
    apex_y, base_y, half, sag = 100, 294, 118, 32
    fabric, band = SUNSHINE, BUBBLEGUM

    def row(t):
        y = apex_y + (base_y - apex_y) * t
        return 500 - half * t, 500 + half * t, y, y + sag * t

    parts = [blob([Path("M 500 %s L %s %s Q 500 %s %s %s Z" % (apex_y, 500 + half, base_y, base_y + sag,
                                                              500 - half, base_y))], fabric)]
    for t0, t1 in ((0.3, 0.46), (0.64, 0.8)):
        l0, r0, y0, c0 = row(t0)
        l1, r1, y1, c1 = row(t1)
        parts.append(shape("M %s %s Q 500 %s %s %s L %s %s Q 500 %s %s %s Z" % (
            n(l0), n(y0), n(c0), n(r0), n(y0), n(r1), n(y1), n(c1), n(l1), n(y1)), band))
    for x, y in ((478, 222), (522, 222), (500, 232)):
        parts.append(ellipse(x, y, 8, 8, WHITE))
    # Fluffy trim round the bottom and a pom-pom on top.
    trim = []
    for i in range(7):
        x, y = quad_point((500 - half, base_y), (500, base_y + sag), (500 + half, base_y), i / 6.0)
        trim.append(Ellipse(x, y, 22))
    parts.append(blob(trim, SKY))
    parts.append(fluff(500, apex_y - 12, 40, band))
    return parts


wearable("party-hat", "Party Hat", "head", 100, party_hat(), crop=[310, 20, 380, 380])


def balloon():
    px, py = rig.PAW
    cx, cy, rx_, ry_ = 114, 572, 86, 104
    color = CORAL
    return [
        stroke("M %s %s C %s %s %s %s %s %s" % (cx, cy + ry_ + 22, cx + 46, cy + 220, cx - 20, cy + 310, px - 4, py),
               "#C9B8A6", 5),
        blob([Path("M %s %s L %s %s L %s %s Z" % (cx, cy + ry_ - 6, cx - 15, cy + ry_ + 22, cx + 15, cy + ry_ + 22))], color),
        blob([Ellipse(cx, cy, rx_, ry_)], color),
        lune(cx, cy, rx_, ry_, 10, 110, darker(color, 0.07, 0), flatness=1.35),
        ellipse(cx - 34, cy - 48, 14, 28, WHITE, opacity=0.75, rotate=28),
    ]


wearable("balloon", "Balloon", "heldLeft", 100, balloon(), crop=[-90, 440, 410, 410])

outfit("birthday", "Birthday Party", 100, ["party-tee", "tutu-skirt", "party-hat", "balloon"])


# ==========================================================================================
# Snow Day
# ==========================================================================================

def puffy_coat():
    fabric, dark = SKY, "#5FA9D6"
    seam = darker(fabric, 0.1)
    puff = FIT + 4
    parts = []
    arm_angle = math.degrees(math.atan2(rig.PAW[1] - rig.SHOULDER[1], rig.PAW[0] - rig.SHOULDER[0]))
    for side in SIDES:
        # Knitted cuff, then a sleeve made of three puffs so its outline is scalloped.
        parts.append(blob([rig.arm_band(side, 0.66, 0.9)], dark))
        shapes = rig.sleeve(side, 0.7)
        for t in (0.12, 0.35, 0.58):
            x, y = rig.arm_point(side, t)
            shapes.append(Ellipse(x, y, 47, rig.ARM_WIDTH / 2 + FIT + 11, rotate=arm_angle if side == LEFT else 180 - arm_angle))
        parts.append(blob(shapes, fabric))
        for t in (0.235, 0.465):
            parts.append(cuff(side, t, seam, 5))
    hem_y = 1085
    parts.append(blob([rig.torso_cover(hem_y, grow=puff)], fabric))
    for y in (812, 884, 956, 1028):
        lx, _ = rig.torso_point(y, LEFT, puff)
        rx_, _ = rig.torso_point(y, RIGHT, puff)
        parts.append(stroke("M %s %s Q 500 %s %s %s" % (n(lx + 8), y, y + 22, n(rx_ - 8), y), seam, 5))
    lx, _ = rig.torso_point(hem_y - 14, LEFT, puff)
    rx_, _ = rig.torso_point(hem_y - 14, RIGHT, puff)
    parts.append(stroke("M %s %s Q 500 %s %s %s" % (n(lx + 4), hem_y - 14, hem_y + 9, n(rx_ - 4), hem_y - 14),
                        dark, 22, cap="butt"))
    # Collar (mostly under the chin) and zip.
    parts += [
        blob([Ellipse(500, 742, 136, 46)], dark),
        stroke("M 500 786 L 500 1094", WHITE, 9, cap="butt"),
        blob([Rect(489, 800, 22, 40, 9)], SUNSHINE, width=4),
    ]
    return parts


wearable("puffy-coat", "Puffy Coat", "top", 110, puffy_coat(), crop=[160, 620, 680, 680])


def snow_pants():
    fabric = "#A796EC"
    seam, dark = darker(fabric, 0.1), darker(fabric, 0.08, 0)
    puff = FIT + 4
    length = 0.76
    shapes = [rig.pelvis(985, grow=puff)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, length, grow=puff)
    parts = [blob(shapes, fabric)]
    parts.append(stroke("M 500 1150 L 500 %s" % n(rig.leg_point(LEFT, length)[1]), darker(fabric), 6, cap="butt"))
    parts.append(stroke("M 281 994 L 719 994", lighter(fabric, 0.08), 18, cap="butt"))
    for side in SIDES:
        parts.append(cuff(side, 0.16, seam, 5, rig.leg_point, rig.LEG_WIDTH + 8))
        parts.append(cuff(side, length - 0.07, dark, 30, rig.leg_point, rig.LEG_WIDTH + 8))
        # Knee patch.
        kx, ky = rig.leg_point(side, 0.42)
        parts.append(blob([Rect(kx - 44, ky - 30, 88, 60, 22)], lighter(fabric, 0.08), seam, width=4))
        parts.append(star(kx, ky, 17, WHITE))
    return parts


wearable("snow-pants", "Snow Pants", "bottom", 110, snow_pants(), crop=[220, 900, 560, 560])


def beanie():
    fabric, brim = BUBBLEGUM, CREAM
    parts = [blob([Path("M 334 302 C 334 180 402 128 500 128 C 598 128 666 180 666 302 Q 500 268 334 302 Z")], fabric)]
    # Zigzag stripe.
    points = ["%s %s" % (372 + 32 * i, 240 if i % 2 == 0 else 208) for i in range(9)]
    parts.append(stroke("M " + " L ".join(points), brim, 11))
    parts.append(blob([Path("M 324 292 Q 500 250 676 292 L 676 344 Q 500 302 324 344 Z")], brim, CREAM_LINE))
    for i in range(9):
        x = 348 + 38 * i
        top = 292 - 21 * (1 - ((x - 500) / 176.0) ** 2)
        parts.append(stroke("M %s %s L %s %s" % (x, n(top + 12), x, n(top + 40)), CREAM_LINE, 5))
    parts.append(fluff(500, 118, 46, brim, CREAM_LINE))
    return parts


wearable("beanie", "Cozy Beanie", "head", 110, beanie(), crop=[295, 45, 410, 410])


def scarf():
    fabric, stripe = BUBBLEGUM, CREAM
    in_rx, in_ry = rig.HEAD["rx"] - 8, rig.HEAD["ry"] - 8       # the inner edge hides just under the chin
    end_dx = 152
    end_y = rig.HEAD["cy"] + in_ry * math.sqrt(1 - (end_dx / float(in_rx)) ** 2)
    out_ry = 800 - end_y

    def inner_y(x):
        return rig.HEAD["cy"] + in_ry * math.sqrt(1 - ((x - 500) / float(in_rx)) ** 2)

    def outer_y(x):
        return end_y + out_ry * math.sqrt(1 - ((x - 500) / float(end_dx)) ** 2)

    # The hanging end goes first so the wrap sits over the top of it.
    tx0, ty0, tx1, ty1 = 556, 770, 584, 958
    parts = []
    for i in range(4):
        fx = tx1 - 30 + 20 * i
        parts.append(blob([Capsule(fx, ty1 - 4, fx + 3, ty1 + 26, 12)], darker(fabric, 0.05), width=4))
    parts.append(blob([Stick(tx0, ty0, tx1, ty1, 88)], fabric))
    for t in (0.5, 0.78):
        parts.append(band_across(tx0, ty0, tx1, ty1, t, 24, 88, stripe))
    wrap = "M %s %s A %s %s 0 0 0 %s %s A %s %s 0 0 1 %s %s Z" % (
        n(500 - end_dx), n(end_y), in_rx, in_ry, n(500 + end_dx), n(end_y),
        end_dx, n(out_ry), n(500 - end_dx), n(end_y))
    parts.append(blob([Path(wrap)], fabric))
    for x in (392, 440, 488):
        parts.append(stroke("M %s %s L %s %s" % (x + 9, n(inner_y(x + 9) + 7), x - 9, n(outer_y(x - 9) - 7)),
                            stripe, 20, cap="butt"))
    # Knot.
    parts.append(blob([Ellipse(558, 772, 44, 38, rotate=12)], fabric))
    parts.append(stroke("M 540 752 Q 566 770 562 796", darker(fabric, 0.08), 5))
    return parts


wearable("scarf", "Stripy Scarf", "neck", 110, scarf(), crop=[310, 640, 380, 380])


def snow_boots():
    fabric, fleece = BERRY, CREAM
    parts = []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        rx_, ry_ = rig.FOOT["rx"] + FIT, rig.FOOT["ry"] + FIT
        parts += [
            blob([rig.leg_band(side, 0.72, 1.0), rig.foot_cover(side)], fabric),
            lune(cx, cy, rx_, ry_, 12, 168, fleece, flatness=1.45),
            ellipse(cx - 44, cy - 8, 22, 12, lighter(fabric, 0.14), rotate=-20),
        ]
        # Fluffy cuff, wider than a trouser leg so it still shows when trousers sit over it.
        lx, ly = rig.leg_point(side, 0.79)
        parts.append(blob([Ellipse(lx + dx, ly + (4 if dx else 8), 33) for dx in (-78, -39, 0, 39, 78)],
                          fleece, CREAM_LINE))
    return parts


wearable("snow-boots", "Snow Boots", "feet", 110, snow_boots(), crop=[250, 1085, 500, 500])

outfit("snow-day", "Snow Day", 110, ["puffy-coat", "snow-pants", "beanie", "scarf", "snow-boots"])


# ==========================================================================================
# Beach Day
# ==========================================================================================

def swimsuit():
    flesh, rind, seed = "#FF8C9E", "#8EDB9A", "#9A3D5E"
    # The whole torso with a scooped neckline (the scoop sits under the chin).
    arm_y = 862
    lx, _ = rig.torso_point(arm_y, LEFT)
    rx_, _ = rig.torso_point(arm_y, RIGHT)
    left_armhole = "C 332 852 394 790 404 694"
    right_armhole = "C 606 790 668 852 %s %s" % (n(rx_), arm_y)
    suit = "M %s %s %s L 440 688 C 440 780 560 780 560 688 L 596 694 %s A %s %s 0 1 1 %s %s Z" % (
        n(lx), arm_y, left_armhole, right_armhole, n(GROWN_RX), n(GROWN_RY), n(lx), arm_y)
    parts = [
        blob([Path(suit)], flesh),
        torso_stripe(1092, 1112, CREAM),
        shape("M %s 1112 L %s 1112 A %s %s 0 0 1 %s 1112 Z" % (
            n(rig.torso_point(1112, LEFT)[0]), n(rig.torso_point(1112, RIGHT)[0]), n(GROWN_RX), n(GROWN_RY),
            n(rig.torso_point(1112, LEFT)[0])), rind),
    ]
    for x, y, turn in ((420, 830, -14), (580, 830, 14), (500, 880, 0), (352, 920, -18), (648, 920, 18),
                       (436, 960, -8), (564, 960, 8), (340, 1030, -16), (660, 1030, 16), (500, 1024, 0),
                       (414, 1062, -8), (586, 1062, 8)):
        parts.append(ellipse(x, y, 9, 15, seed, rotate=turn))
    # Neckline trim.
    parts.append(stroke("M 440 692 C 440 780 560 780 560 692", rind, 12, cap="butt"))
    parts.append(stroke("M %s %s %s" % (n(lx + 4), arm_y - 2, left_armhole), rind, 10, cap="butt"))
    parts.append(stroke("M 596 694 " + right_armhole.replace(n(rx_), n(rx_ - 4)), rind, 10, cap="butt"))
    return parts


wearable("swimsuit", "Watermelon Swimsuit", "fullBody", 120, swimsuit(), crop=[215, 645, 570, 570])


def sun_hat():
    straw, weave, ribbon = STRAW, darker(STRAW, 0.2), BUBBLEGUM
    parts = [
        blob([Ellipse(500, 302, 286, 64)], straw),
        stroke("M 268 318 Q 500 392 732 318", weave, 4, opacity=0.8),
        stroke("M 240 296 Q 500 376 760 296", weave, 4, opacity=0.5),
        blob([Path("M 356 296 C 356 170 420 132 500 132 C 580 132 644 170 644 296 Q 500 332 356 296 Z")], straw),
        stroke("M 420 176 Q 500 150 580 176", weave, 4, opacity=0.6),
        stroke("M 388 220 Q 500 190 612 220", weave, 4, opacity=0.6),
        shape("M 356 296 Q 500 332 644 296 L 642 252 Q 500 288 358 252 Z", ribbon),
        stroke("M 358 252 Q 500 288 642 252", darker(ribbon, 0.1), 4),
    ]
    # Bow on the ribbon.
    bx, by = 606, 286
    parts += [
        blob([Path("M %s %s L %s %s L %s %s Z" % (bx, by, bx - 46, by - 34, bx - 50, by + 22)),
              Path("M %s %s L %s %s L %s %s Z" % (bx, by, bx + 44, by - 36, bx + 50, by + 18)),
              Path("M %s %s L %s %s L %s %s Z" % (bx, by, bx - 24, by + 54, bx + 2, by + 50)),
              Path("M %s %s L %s %s L %s %s Z" % (bx, by, bx + 30, by + 50, bx + 8, by + 52))], BERRY, width=5),
        ellipse(bx, by, 15, 15, darker(BERRY, 0.1)),
    ]
    return parts


wearable("sun-hat", "Sun Hat", "head", 120, sun_hat(), crop=[195, -56, 610, 610])


def sunglasses():
    frame, lens = TEAL, "#4A3D8C"
    rx_, ry_ = 68, 58
    parts = []
    for side in SIDES:
        x = mx(rig.EYE[0], side)
        parts += [
            stroke("M %s 452 L %s 432" % (n(x + side * (rx_ - 4)), n(mx(238, side))), frame, 12),
            ellipse(x, rig.EYE[1], rx_, ry_, lens, opacity=0.7),
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="none" stroke="%s" stroke-width="14"/>' % (
                n(x), rig.EYE[1], rx_, ry_, frame),
            stroke("M %s 438 L %s 420" % (n(x - 40), n(x - 16)), WHITE, 9, opacity=0.75),
            stroke("M %s 458 L %s 448" % (n(x - 44), n(x - 30)), WHITE, 7, opacity=0.75),
        ]
    parts.append(stroke("M 466 452 Q 500 432 534 452", frame, 13))
    return parts


wearable("sunglasses", "Sunglasses", "face", 120, sunglasses(), crop=[220, 185, 560, 560])


def flip_flops():
    sole, strap = TEAL, BUBBLEGUM
    soles, straps = [], []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        # The sole is a separate layer behind the body, so the foot stands on it and only its
        # rim peeks out; on the wardrobe tile the whole sole shows.
        soles += [blob([Ellipse(cx, cy + 8, rig.FOOT["rx"] + 18, rig.FOOT["ry"] + 14)], sole),
                  ellipse(cx, cy + 4, rig.FOOT["rx"] - 8, rig.FOOT["ry"] - 8, lighter(sole, 0.16))]
        # Strap from the toe post out to each side of the foot.
        v = "M %s %s Q %s %s %s %s Q %s %s %s %s" % (n(cx - 102), cy - 2, n(cx - 44), cy - 24, n(cx), cy + 34,
                                                      n(cx + 44), cy - 24, n(cx + 102), cy - 2)
        straps += [stroke(v, darker(strap), 28), stroke(v, strap, 16),
                   blob([Ellipse(cx, cy + 34, 15)], SUNSHINE, width=5)]
    return soles, straps


_soles, _straps = flip_flops()
wearable("flip-flops", "Flip-Flops", "feet", 120, crop=[250, 1115, 500, 500],
         layers=[("sole", _soles, "back"), ("strap", _straps, None)])


def ice_cream():
    px, py = mx(rig.PAW[0], RIGHT), rig.PAW[1]
    a, b, tip = (px - 56, py - 128), (px + 56, py - 128), (px, py + 52)
    line = darker(WAFFLE, 0.2)
    inner = [blob([Path("M %s %s L %s %s L %s %s Z" % (a[0], a[1], b[0], b[1], tip[0], tip[1]))], WAFFLE, line)]
    for f in (0.3, 0.6):
        for p, q in ((a, b), (b, a)):
            sx, sy = rig.lerp(p, q, f)
            ex, ey = rig.lerp(p, tip, f)
            inner.append(stroke("M %s %s L %s %s" % (n(sx), n(sy), n(ex), n(ey)), line, 5, opacity=0.8))
    strawberry, mint_scoop = PETAL_PALE, MINT
    inner += [
        blob([Ellipse(px, py - 246, 54, 50)], mint_scoop),
        ellipse(px - 20, py - 266, 12, 8, WHITE, opacity=0.7, rotate=-30),
        blob([Ellipse(px, py - 166, 68, 58), Ellipse(px - 48, py - 128, 17), Ellipse(px - 16, py - 120, 18),
              Ellipse(px + 18, py - 122, 17), Ellipse(px + 50, py - 130, 16)], strawberry, darker(BUBBLEGUM, 0.04)),
        ellipse(px - 28, py - 190, 14, 9, WHITE, opacity=0.7, rotate=-30),
        stroke("M %s %s Q %s %s %s %s" % (px, py - 306, px + 6, py - 332, px + 22, py - 340), "#8B5A3C", 5),
        blob([Ellipse(px, py - 306, 19)], "#F0577E"),
        ellipse(px - 6, py - 312, 6, 4, WHITE, opacity=0.7),
    ]
    # The whole cone leans a little away from the body.
    return ['<g transform="rotate(8 %s %s)">\n%s\n</g>' % (px, py + 30, "\n".join(inner))]


wearable("ice-cream", "Ice Cream", "heldRight", 120, ice_cream(), crop=[610, 655, 430, 430])

outfit("beach-day", "Beach Day", 120, ["swimsuit", "sun-hat", "sunglasses", "flip-flops", "ice-cream"])
