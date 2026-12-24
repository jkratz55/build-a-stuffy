"""The mix-and-match extras (SPEC §3.4) that are not in starter_items.py."""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, on_ellipse, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)

TORSO_RX, TORSO_RY = rig.TORSO["rx"] + FIT, rig.TORSO["ry"] + FIT   # the torso as clothes cover it
DENIM = "#86B2E6"
GOLD = "#FFCF52"


# --- helpers local to this module ------------------------------------------------------

def torso_band(y0, y1, dip0=22, dip1=22):
    """Path data for the slice of the clothed torso between heights y0 and y1. Both edges dip
    in the middle like `rig.torso_cover`'s hem, and the sides follow the torso exactly, so a
    stripe or hem band drawn with this never pokes outside a shirt.
    """
    l0, r0 = rig.torso_point(y0, LEFT)[0], rig.torso_point(y0, RIGHT)[0]
    l1, r1 = rig.torso_point(y1, LEFT)[0], rig.torso_point(y1, RIGHT)[0]
    return "M %s %s Q 500 %s %s %s A %s %s 0 0 1 %s %s Q 500 %s %s %s A %s %s 0 0 1 %s %s Z" % (
        n(l0), n(y0), n(y0 + dip0), n(r0), n(y0), n(TORSO_RX), n(TORSO_RY), n(r1), n(y1),
        n(y1 + dip1), n(l1), n(y1), n(TORSO_RX), n(TORSO_RY), n(l0), n(y0))


def heart_d(cx, cy, w, h):
    """Path data for a plump heart centred on (cx, cy)."""
    def p(u, v):
        return "%s %s" % (n(cx + u * w), n(cy + v * h))
    return ("M %s C %s %s %s C %s %s %s C %s %s %s C %s %s %s Z" % (
        p(0, -0.26),
        p(-0.10, -0.56), p(-0.50, -0.56), p(-0.50, -0.16),
        p(-0.50, 0.14), p(-0.20, 0.34), p(0, 0.50),
        p(0.20, 0.34), p(0.50, 0.14), p(0.50, -0.16),
        p(0.50, -0.56), p(0.10, -0.56), p(0, -0.26)))


def bow(cx, cy, w, h, fabric, knot=None, dots=()):
    """A plump ribbon bow centred on (cx, cy), `w` wide and `h` tall. `dots` are (u, v) spots
    on the screen-left wing in units of w and h; they are mirrored onto the other wing.
    """
    knot = knot or darker(fabric, 0.07)
    wings = []
    for side in SIDES:
        def p(u, v):
            return "%s %s" % (n(cx + side * u * w), n(cy + v * h))
        wings.append(Path("M %s C %s %s %s C %s %s %s C %s %s %s Z" % (
            p(0.04, -0.14),
            p(0.22, -0.50), p(0.42, -0.58), p(0.48, -0.42),
            p(0.52, -0.20), p(0.52, 0.20), p(0.48, 0.42),
            p(0.42, 0.58), p(0.22, 0.50), p(0.04, 0.14))))
    parts = [blob(wings, fabric)]
    for side in SIDES:
        parts.append(stroke("M %s %s Q %s %s %s %s" % (
            n(cx + side * 0.10 * w), n(cy - 0.04 * h), n(cx + side * 0.22 * w), n(cy - 0.10 * h),
            n(cx + side * 0.30 * w), n(cy - 0.24 * h)), darker(fabric, 0.1), 5))
        parts.append(stroke("M %s %s Q %s %s %s %s" % (
            n(cx + side * 0.10 * w), n(cy + 0.06 * h), n(cx + side * 0.20 * w), n(cy + 0.12 * h),
            n(cx + side * 0.27 * w), n(cy + 0.26 * h)), darker(fabric, 0.1), 5))
        for u, v, r in dots:
            parts.append(ellipse(cx + side * u * w, cy + v * h, r, r, WHITE))
    parts.append(blob([Ellipse(cx, cy, 0.085 * w, 0.24 * h)], knot))
    parts.append(ellipse(cx - 0.025 * w, cy - 0.09 * h, 0.03 * w, 0.06 * h, WHITE, opacity=0.45))
    return parts


# --- top: striped tee ------------------------------------------------------------------

def striped_tee():
    fabric, band, line = "#FFFBF4", "#6DB7E8", "#C9BBA8"
    parts = []
    for side in SIDES:
        parts.append(blob(rig.sleeve(side, 0.46), fabric, line))
        parts += [cuff(side, 0.11, band, 40), cuff(side, 0.38, band, 40)]
    parts.append(blob([rig.torso_cover(1024)], fabric, line))
    for y in (706, 786, 866, 946):
        parts.append(shape(torso_band(y, y + 40), band))
    return parts


wearable("striped-tee", "Stripy Tee", "top", 510, striped_tee())


# --- top: hoodie -----------------------------------------------------------------------

def hoodie_hood():
    fabric = MINT
    return [
        blob([Ellipse(500, 704, 212, 84)], fabric),
        ellipse(500, 716, 170, 60, darker(fabric, 0.1)),
    ]


def hoodie():
    fabric = MINT
    rib, line = darker(fabric, 0.09), darker(fabric, 0.2)
    parts = []
    for side in SIDES:
        parts += [blob(rig.sleeve(side, 0.84), fabric), cuff(side, 0.795, rib, 22)]
    parts.append(blob([rig.torso_cover(1046)], fabric))
    parts.append(shape(torso_band(1012, 1046), rib))
    # Neckline of the hood opening, tucked under the chin.
    parts.append(stroke("M 392 716 Q 500 800 608 716", rib, 12))
    # Kangaroo pocket.
    pocket = Path("M 418 900 L 582 900 Q 600 900 606 916 L 628 972 Q 634 996 610 996 L 390 996 "
                  "Q 366 996 372 972 L 394 916 Q 400 900 418 900 Z")
    parts.append(blob([pocket], lighter(fabric, 0.05), line, width=4))
    parts.append(stitch("M 404 916 L 384 978", line))
    parts.append(stitch("M 596 916 L 616 978", line))
    # Drawstrings.
    for side in SIDES:
        x0, x1 = mx(468, side), mx(458, side)
        parts.append(blob([Capsule(x0, 742, x1, 846, 11)], WHITE, line, width=4))
        parts.append(blob([Capsule(x1, 846, x1 - (x0 - x1) * 0.12, 866, 15)], BUBBLEGUM, width=4))
    return parts


wearable("hoodie", "Cozy Hoodie", "top", 520, crop=[150, 580, 700, 700],
         layers=[("hood", hoodie_hood(), "back"), ("body", hoodie(), None)])


# --- bottom: polka skirt ---------------------------------------------------------------

def polka_skirt():
    fabric = BUBBLEGUM
    waist_y, hem_y, hem_half = 985, 1218, 276
    parts = [blob([rig.skirt(waist_y, hem_y, hem_half)], fabric)]
    for x, y in ((330, 1060), (430, 1040), (570, 1040), (670, 1060), (380, 1118), (500, 1096), (620, 1118),
                 (290, 1150), (440, 1176), (560, 1176), (710, 1150), (340, 1204), (500, 1210), (660, 1204)):
        parts.append(ellipse(x, y, 16, 16, WHITE))
    # Waistband, drawn as a slice of the torso so it meets the skirt's sides exactly.
    parts.append(blob([Path(torso_band(waist_y - 8, waist_y + 22, -18, -18))], BERRY))
    return parts


wearable("polka-skirt", "Polka Dot Skirt", "bottom", 510, polka_skirt(), crop=[195, 805, 610, 610])


# --- bottom: shorts --------------------------------------------------------------------

def shorts():
    fabric = SUNSHINE
    trim, line = "#FFFBF4", darker(fabric, 0.2)
    shapes = [rig.pelvis(985)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, 0.47)
    parts = [blob(shapes, fabric)]
    parts.append(stroke("M 284 995 L 716 995", trim, 20, cap="butt"))
    parts += [cuff(side, 0.425, trim, 22, rig.leg_point, rig.LEG_WIDTH) for side in SIDES]
    # Pocket seams and a fly seam.
    for side in SIDES:
        parts.append(stitch("M %s 1010 Q %s 1060 %s 1072" % (n(mx(372, side)), n(mx(366, side)), n(mx(302, side))), line))
    parts.append(stitch("M 500 1010 L 500 1150", line))
    parts.append(star(600, 1150, 22, WHITE))
    return parts


wearable("shorts", "Sunny Shorts", "bottom", 520, shorts(), crop=[230, 835, 540, 540])


# --- fullBody: overalls ----------------------------------------------------------------

def overalls():
    tee, denim = "#FFA9C4", DENIM
    seam, light = darker(denim, 0.14), lighter(denim, 0.1)
    parts = []
    # The tee underneath.
    for side in SIDES:
        parts += [blob(rig.sleeve(side, 0.46), tee), cuff(side, 0.42, WHITE, 20)]
    parts.append(blob([rig.torso_cover(1000)], tee))
    # Dungarees: trousers, bib and straps in one outline.
    shapes = [rig.pelvis(956)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, 0.86)
        shapes.append(Capsule(mx(424, side), 842, mx(398, side), 724, 40))
    shapes.append(Rect(398, 806, 204, 170, 26))
    parts.append(blob(shapes, denim))
    parts += [cuff(side, 0.80, light, 26, rig.leg_point, rig.LEG_WIDTH) for side in SIDES]
    # Bib pocket with a little heart, buttons, and seams.
    parts.append(blob([Rect(444, 852, 112, 84, 18)], light, seam, width=4))
    parts.append(stitch("M 452 872 L 548 872", seam))
    parts.append(shape(heart_d(500, 906, 40, 36), BUBBLEGUM))
    for side in SIDES:
        parts.append(blob([Ellipse(mx(424, side), 836, 15)], SUNSHINE, width=4))
        parts.append(stitch("M %s 1004 Q %s 1056 %s 1070" % (n(mx(368, side)), n(mx(362, side)), n(mx(300, side))), seam))
    parts.append(stitch("M 286 972 L 714 972", seam))
    parts.append(stitch("M 500 990 L 500 1160", seam))
    return parts


wearable("overalls", "Overalls", "fullBody", 510, overalls(), crop=[150, 650, 700, 700])


# --- feet: mary janes ------------------------------------------------------------------

def mary_janes():
    fabric = BERRY
    parts = []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        rx_, ry_ = rig.FOOT["rx"] + FIT, rig.FOOT["ry"] + FIT
        ax, ay = rig.leg_point(side, 0.80)
        parts += [
            # Short white sock with a folded top.
            blob([rig.leg_band(side, 0.56, 1.0)], WHITE, "#D9CDBE"),
            cuff(side, 0.62, "#FFD3E0", 26, rig.leg_point, rig.LEG_WIDTH),
            blob([rig.foot_cover(side)], fabric),
            lune(cx, cy, rx_, ry_, 18, 162, darker(fabric, 0.1), flatness=1.3),
            # The opening of the shoe, showing the sock, with the strap across it.
            ellipse(ax, cy - 36, 70, 40, WHITE),
            stroke("M %s %s Q %s %s %s %s" % (n(cx - 78), cy - 36, n(cx), cy - 18, n(cx + 78), cy - 36), darker(fabric, 0.16), 26),
            stroke("M %s %s Q %s %s %s %s" % (n(cx - 78), cy - 36, n(cx), cy - 18, n(cx + 78), cy - 36), fabric, 16),
            ellipse(cx + side * 64, cy - 31, 12, 12, SUNSHINE),
            ellipse(cx + side * 64, cy - 31, 5, 5, darker(SUNSHINE, 0.2)),
            ellipse(cx - 30, cy + 34, 30, 10, WHITE, opacity=0.5, rotate=8),
        ]
    return parts


wearable("mary-janes", "Strap Shoes", "feet", 510, mary_janes(), crop=[240, 1090, 520, 520])


# --- head: bow headband ----------------------------------------------------------------

def bow_headband():
    band_color = BERRY
    hx, hy = rig.HEAD["cx"], rig.HEAD["cy"]
    outer_rx, outer_ry = rig.HEAD["rx"] + FIT, rig.HEAD["ry"] + FIT
    inner_rx, inner_ry = rig.HEAD["rx"] - 28, rig.HEAD["ry"] - 28
    a0, a1 = 203, 337
    ox0, oy0 = on_ellipse(hx, hy, outer_rx, outer_ry, a0)
    ox1, oy1 = on_ellipse(hx, hy, outer_rx, outer_ry, a1)
    ix0, iy0 = on_ellipse(hx, hy, inner_rx, inner_ry, a0)
    ix1, iy1 = on_ellipse(hx, hy, inner_rx, inner_ry, a1)
    band = Path("M %s %s A %s %s 0 0 1 %s %s L %s %s A %s %s 0 0 0 %s %s Z" % (
        n(ox0), n(oy0), n(outer_rx), n(outer_ry), n(ox1), n(oy1), n(ix1), n(iy1),
        n(inner_rx), n(inner_ry), n(ix0), n(iy0)))
    parts = [blob([band], band_color)]
    for angle in (211, 221, 231, 309, 319, 329):
        x, y = on_ellipse(hx, hy, rig.HEAD["rx"] - 7, rig.HEAD["ry"] - 7, angle)
        parts.append(ellipse(x, y, 8, 8, WHITE))
    parts += bow(500, 196, 316, 176, BUBBLEGUM, knot=BERRY,
                 dots=((0.20, -0.26, 11), (0.36, -0.06, 12), (0.24, 0.24, 11), (0.40, 0.28, 8), (0.38, -0.36, 8)))
    return parts


wearable("bow-headband", "Bow Headband", "head", 510, bow_headband(), crop=[215, 0, 570, 570])


# --- head: crown -----------------------------------------------------------------------

def crown():
    gold, deep = GOLD, darker(GOLD, 0.1)
    tips = ((336, 150), (418, 116), (500, 86), (582, 116), (664, 150))
    valleys = ((380, 214), (459, 200), (541, 200), (620, 214))
    d = "M 348 300 L %s %s" % tips[0]
    for valley, tip in zip(valleys, tips[1:]):
        d += " L %s %s L %s %s" % (valley[0], valley[1], tip[0], tip[1])
    d += " L 652 300 Q 500 330 348 300 Z"
    shapes = [Path(d)] + [Ellipse(x, y, 17) for x, y in tips]
    parts = [blob(shapes, gold)]
    # The band around the bottom, and its jewels.
    parts.append(shape("M 348 300 Q 500 330 652 300 L 655 262 Q 500 292 345 262 Z", deep))
    parts.append(stroke("M 347 262 Q 500 292 653 262", lighter(gold, 0.14), 5))
    for x, y, r, color in ((500, 296, 19, BERRY), (432, 290, 13, SKY), (568, 290, 13, MINT),
                           (376, 280, 10, LAVENDER), (624, 280, 10, LAVENDER)):
        parts.append(blob([Ellipse(x, y, r)], color, width=4))
        parts.append(ellipse(x - r * 0.3, y - r * 0.35, r * 0.3, r * 0.22, WHITE, opacity=0.8))
    # A heart on the tall middle point and a shine down the left side.
    parts.append(shape(heart_d(500, 196, 50, 46), BUBBLEGUM))
    parts.append(stroke("M 362 246 L 352 190", WHITE, 8, opacity=0.6))
    for x, y in tips:
        parts.append(ellipse(x - 5, y - 6, 5, 4, WHITE, opacity=0.8))
    return parts


wearable("crown", "Royal Crown", "head", 520, crown(), crop=[285, 0, 430, 430])


# --- face: heart glasses ---------------------------------------------------------------

def heart_glasses():
    frame = "#FF5C8A"
    parts = [stroke("M 470 452 Q 500 436 530 452", frame, 11)]
    for side in SIDES:
        x = mx(rig.EYE[0], side)
        d = heart_d(x, rig.EYE[1] + 4, 150, 138)
        parts += [
            stroke("M %s 440 L %s 428" % (n(x - 66 if side == LEFT else x + 66), n(mx(236, side))), frame, 11),
            shape(d, BUBBLEGUM, opacity=0.3),
            '<path d="%s" fill="none" stroke="%s" stroke-width="13" stroke-linejoin="round"/>' % (d, frame),
            stroke("M %s 424 Q %s 412 %s 420" % (n(x - 46), n(x - 36), n(x - 24)), WHITE, 6, opacity=0.85),
        ]
    return parts


wearable("heart-glasses", "Heart Glasses", "face", 510, heart_glasses(), crop=[220, 190, 560, 560])


# --- neck: pearl necklace --------------------------------------------------------------

def pearl_necklace():
    pearl, line = "#FFFAF2", "#D8BFA6"
    parts = []
    pearls = []
    for k in range(-5, 6):
        angle = 90 + k * 16.6
        x, y = on_ellipse(500, 692, 124, 104, angle)
        pearls.append((abs(k), x, y))
    # Outer pearls first so the big middle pearl sits on top.
    for distance, x, y in sorted(pearls, reverse=True):
        r = 21 if distance == 0 else 16.5
        parts.append(blob([Ellipse(x, y, r)], pearl, line, width=4))
        parts.append(ellipse(x - r * 0.3, y - r * 0.32, r * 0.3, r * 0.24, WHITE))
        parts.append(lune(x, y, r, r, 20, 130, "#F3DCCB", flatness=1.5))
    parts.append(blob([Path(heart_d(500, 842, 46, 42))], BUBBLEGUM, width=4))
    parts.append(ellipse(490, 832, 6, 4, WHITE, opacity=0.8, rotate=-30))
    return parts


wearable("pearl-necklace", "Pearl Necklace", "neck", 510, pearl_necklace(), crop=[335, 600, 330, 330])


# --- neck: bow tie ---------------------------------------------------------------------

def bow_tie():
    return bow(500, 764, 216, 106, "#F2557C", dots=((0.22, -0.2, 8), (0.36, 0.06, 8), (0.22, 0.26, 7)))


wearable("bow-tie", "Bow Tie", "neck", 520, bow_tie(), crop=[355, 619, 290, 290])


# --- back: butterfly wings -------------------------------------------------------------

def butterfly_wings():
    upper, lower = LAVENDER, "#FF9EC0"
    body = "#9B82E3"

    def local(center, rotate, u, v):
        a = math.radians(rotate)
        return center[0] + u * math.cos(a) - v * math.sin(a), center[1] + u * math.sin(a) + v * math.cos(a)

    parts = []
    lower_shapes, upper_shapes, details = [], [], []
    for side in SIDES:
        # Lower wing: long axis runs from the body down and outward.
        lc, lrot = (mx(292, side), 1076), -32 * (1 if side == LEFT else -1)
        lower_shapes.append(Ellipse(lc[0], lc[1], 188, 138, lrot))
        ix, iy = local(lc, lrot, -24 if side == LEFT else 24, 6)
        details.append(ellipse(ix, iy, 128, 88, "#FFC4D8", rotate=lrot))
        for u, v, r, color in ((-120, 22, 20, SUNSHINE), (-78, 76, 14, WHITE), (-140, -34, 12, WHITE)):
            x, y = local(lc, lrot, u if side == LEFT else -u, v)
            details.append(ellipse(x, y, r, r, color))
        # Upper wing: long axis runs from the body up and outward.
        uc, urot = (mx(272, side), 696), 28 * (1 if side == LEFT else -1)
        upper_shapes.append(Ellipse(uc[0], uc[1], 222, 168, urot))
        ix, iy = local(uc, urot, -22 if side == LEFT else 22, 0)
        details.append(ellipse(ix, iy, 158, 112, "#E3D7FA", rotate=urot))
        for u, v, r, color in ((-128, -8, 30, BUBBLEGUM), (-150, 74, 15, WHITE), (-62, -92, 17, SUNSHINE),
                               (-176, -62, 12, WHITE), (-72, 96, 14, SUNSHINE)):
            x, y = local(uc, urot, u if side == LEFT else -u, v)
            details.append(ellipse(x, y, r, r, color))
    parts.append(blob(lower_shapes, lower))
    parts.append(blob(upper_shapes, upper))
    parts += details
    # The butterfly's own body and feelers: hidden behind the friend, but they make the
    # wardrobe tile read as a butterfly.
    for side in SIDES:
        parts.append(stroke("M %s 700 Q %s 620 %s 596" % (n(mx(488, side)), n(mx(486, side)), n(mx(440, side))), body, 9))
        parts.append(ellipse(mx(438, side), 594, 12, 12, body))
    parts.append(blob([Capsule(500, 700, 500, 1060, 50)], body))
    return parts


wearable("butterfly-wings", "Butterfly Wings", "back", 510, butterfly_wings(), crop=[30, 400, 940, 940])
