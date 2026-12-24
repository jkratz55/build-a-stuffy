"""Four outfits and their pieces (SPEC §3.3): Astronaut, Rainy Day, Baker, Animal Doctor."""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, arc_path, blob, darker, document, ellipse, lighter,
                    lune, n, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)

# Extra colours for this batch.
SPACE_WHITE, SPACE_LINE, SPACE_SHADE = "#F7F9FD", "#AEBBD0", "#DDE5F1"
SPACE_BLUE = "#7CC4EC"
RAIN_YELLOW, RAIN_YELLOW_DEEP = "#FFD24F", "#F2B632"
DENIM, DENIM_STITCH = "#7FAEE0", "#FFE6A6"
FROG_GREEN = "#84D9A4"
LINEN, LINEN_LINE, LINEN_SHADE = "#FFFEFB", "#CDBFAB", "#EFE6D8"
COAT_WHITE, COAT_LINE, COAT_SHADE = "#FFFFFF", "#B9C4D4", "#E6ECF4"
TEAL = "#7FD6C2"
TUBE = "#9A84E6"
METAL, METAL_LINE = "#D5DEEA", "#93A3BB"
CHERRY = "#EE5774"


# --- helpers local to this module ------------------------------------------------------

def group(parts, transform):
    """Wraps fragments in a transformed group (allowed by SPEC §4.5)."""
    return '<g transform="%s">\n%s\n</g>' % (transform, "\n".join(parts))


def heart(cx, cy, s, fill):
    """A small heart about 2.2*s wide and 1.9*s tall, centred near (cx, cy)."""
    return shape("M %s %s C %s %s %s %s %s %s C %s %s %s %s %s %s Z" % (
        n(cx), n(cy + 0.95 * s),
        n(cx - 1.55 * s), n(cy - 0.05 * s), n(cx - 0.75 * s), n(cy - 1.25 * s), n(cx), n(cy - 0.4 * s),
        n(cx + 0.75 * s), n(cy - 1.25 * s), n(cx + 1.55 * s), n(cy - 0.05 * s), n(cx), n(cy + 0.95 * s)), fill)


def tube(paths, color, width, line=None):
    """Open paths drawn as one outlined tube (outlines first so junctions merge)."""
    line = line or darker(color)
    return [stroke(d, line, width + 12) for d in paths] + [stroke(d, color, width) for d in paths]


def ring(cx, cy, rx, ry, color, width, fill="none", fill_opacity=None):
    extra = ' fill-opacity="%s"' % n(fill_opacity) if fill_opacity is not None else ""
    return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"%s stroke="%s" stroke-width="%s"/>' % (
        n(cx), n(cy), n(rx), n(ry), fill, extra, color, n(width))


def leg_cuff(side, t, color, width):
    return cuff(side, t, color, width, rig.leg_point, rig.LEG_WIDTH)


def torso_half(y, inset=0):
    """Half-width of the clothed torso at height y, less `inset`."""
    ratio = (y - rig.TORSO["cy"]) / (rig.TORSO["ry"] + FIT)
    return (rig.TORSO["rx"] + FIT) * math.sqrt(max(0.0, 1 - ratio * ratio)) - inset


# =======================================================================================
# Astronaut
# =======================================================================================

def space_suit():
    parts = []
    # Sleeves first so the body overlaps them and hides the inner ends of the cuffs.
    for side in SIDES:
        parts += [blob(rig.sleeve(side, 0.84), SPACE_WHITE, SPACE_LINE), cuff(side, 0.79, SPACE_BLUE, 24)]
    shapes = [rig.torso(FIT)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, 0.86)
    parts.append(blob(shapes, SPACE_WHITE, SPACE_LINE))
    parts += [leg_cuff(side, 0.8, SPACE_BLUE, 26) for side in SIDES]
    # Neck ring (tucks under the chin), belt, chest panel with three buttons.
    parts.append(blob([Ellipse(500, 730, 124, 30)], SPACE_BLUE))
    parts.append(stroke("M 290 1030 Q 500 1058 710 1030", SPACE_BLUE, 20, cap="butt"))
    parts.append(blob([Rect(500 - 17, 1026, 34, 34, 9)], SUNSHINE))
    parts.append(blob([Rect(428, 842, 144, 96, 22)], SPACE_SHADE, SPACE_LINE))
    for x, color in ((460, BUBBLEGUM), (500, SUNSHINE), (540, MINT)):
        parts.append(ellipse(x, 906, 13, 13, color))
    parts.append(stroke("M 452 868 L 548 868", SPACE_BLUE, 10))
    return parts


wearable("space-suit", "Space Suit", "fullBody", 50, space_suit(), crop=[130, 619, 740, 740])


def space_helmet():
    cx, cy, rx, ry = 500, 440, 366, 338
    parts = []
    # Ear-pieces and antenna sit behind the bubble's rim.
    for side in SIDES:
        parts.append(blob([Ellipse(mx(128, side), 452, 30, 46)], SPACE_BLUE))
    ax, ay = 716, 168
    parts += [
        blob([Capsule(ax, ay, ax + 34, ay - 84, 10)], SPACE_WHITE, SPACE_LINE),
        blob([Ellipse(ax + 36, ay - 90, 17)], BUBBLEGUM),
    ]
    # The bubble: lightly tinted glass so the face shows, with a chunky white rim.
    parts += [
        ring(cx, cy, rx, ry, SPACE_LINE, 30, fill=SKY, fill_opacity=0.13),
        ring(cx, cy, rx, ry, SPACE_WHITE, 18),
        lune(cx, cy, rx - 26, ry - 26, 186, 262, WHITE, flatness=1.3, opacity=0.5),
        stroke(arc_path(cx, cy, rx - 46, ry - 46, 200, 240), WHITE, 16, opacity=0.9),
    ]
    # Collar the bubble sits in.
    parts += [
        blob([Rect(366, 754, 268, 62, 30)], SPACE_WHITE, SPACE_LINE),
        stroke("M 396 785 L 604 785", SPACE_BLUE, 14),
    ]
    return parts


wearable("space-helmet", "Space Helmet", "head", 50, space_helmet(), crop=[60, -2, 880, 880], blocks=["face"])


def moon_boots():
    fabric = "#E6EBF5"
    parts = []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        grow = FIT + 8
        rx_, ry_ = rig.FOOT["rx"] + grow, rig.FOOT["ry"] + grow
        parts += [
            blob([rig.leg_band(side, 0.58, 1.0), rig.foot_cover(side, grow)], fabric, SPACE_LINE),
            leg_cuff(side, 0.635, SPACE_BLUE, 24),
            lune(cx, cy, rx_, ry_, 8, 172, SPACE_BLUE, flatness=1.4),
            stroke("M %s %s Q %s %s %s %s" % (n(cx - 84), cy - 34, n(cx), cy - 62, n(cx + 84), cy - 34), SPACE_LINE, 6),
            star(cx, cy - 2, 26, SUNSHINE),
        ]
    return parts


wearable("moon-boots", "Moon Boots", "feet", 50, moon_boots(), crop=[230, 1066, 540, 540])


def toy_rocket():
    px, py = mx(rig.PAW[0], RIGHT), rig.PAW[1]
    trim = "#FF7F9C"
    body = Path("M 0 -262 C 66 -198 70 -62 48 34 L -48 34 C -70 -62 -66 -198 0 -262 Z")
    fins = [Path("M %s -52 Q %s -8 %s 78 L %s 34 Z" % (n(s * 50), n(s * 118), n(s * 108), n(s * 40))) for s in SIDES]
    parts = [
        blob(fins, trim),
        blob([Rect(-32, 26, 64, 30, 10)], LAVENDER),
        blob([body], SPACE_WHITE, SPACE_LINE),
        # Nose cone: the top of the body shape again, in colour.
        shape("M 0 -262 C 19.8 -242.8 34 -217.2 43.6 -189 Q 0 -204 -43.6 -189 C -34 -217.2 -19.8 -242.8 0 -262 Z", trim),
        stroke("M -55 -36 Q 0 -22 55 -36", SPACE_BLUE, 16, cap="butt"),
        blob([Ellipse(0, -112, 32)], WHITE, SPACE_LINE),
        ellipse(0, -112, 22, 22, SKY),
        ellipse(-8, -120, 7, 5, WHITE, opacity=0.8, rotate=-30),
    ]
    return [group(parts, "translate(%s %s) rotate(12)" % (n(px + 4), n(py)))]


wearable("toy-rocket", "Toy Rocket", "heldRight", 50, toy_rocket(), crop=[567, 720, 420, 420])

outfit("astronaut", "Astronaut", 50, ["space-suit", "space-helmet", "moon-boots", "toy-rocket"])


# =======================================================================================
# Rainy Day
# =======================================================================================

def raincoat():
    fabric, line = RAIN_YELLOW, darker(RAIN_YELLOW)
    parts = []
    for side in SIDES:
        parts += [blob(rig.sleeve(side, 0.84), fabric), cuff(side, 0.79, RAIN_YELLOW_DEEP, 24)]
    parts.append(blob([rig.dress(950, 1128, 246, hem_drop=22)], fabric))
    # Front placket with three big buttons.
    parts.append(stroke("M 500 742 L 500 1136", lighter(fabric, 0.12), 46, cap="butt"))
    parts.append(stroke("M 476 742 L 476 1134", line, 4, cap="butt", opacity=0.6))
    for y in (826, 926, 1026):
        parts += [ellipse(500, y, 19, 19, "#4F9FD0"), ellipse(500, y, 14, 14, SPACE_BLUE),
                  ellipse(500 - 5, y - 5, 4, 4, WHITE, opacity=0.8)]
    # Collar flaps tucked under the chin.
    collar = [Path("M %s 700 L %s 716 Q %s 790 %s 800 Q %s 770 %s 700 Z" % (
        n(mx(404, s)), n(mx(492, s)), n(mx(478, s)), n(mx(410, s)), n(mx(372, s)), n(mx(404, s)))) for s in SIDES]
    parts.append(blob(collar, lighter(fabric, 0.1), line))
    # Pocket flaps.
    for side in SIDES:
        parts.append(blob([Rect(mx(330, side) - (0 if side == LEFT else 96), 1010, 96, 30, 14)], RAIN_YELLOW_DEEP))
    return parts


wearable("raincoat", "Raincoat", "top", 60, raincoat(), crop=[130, 534, 740, 740])


def jeans():
    fabric = DENIM
    shapes = [rig.pelvis(985)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, 0.82)
    parts = [blob(shapes, fabric)]
    # Rolled-up cuffs, waistband, golden stitching, one button.
    parts += [leg_cuff(side, 0.765, lighter(fabric, 0.13), 24) for side in SIDES]
    parts.append(stroke("M 284 995 L 716 995", darker(fabric, 0.06), 20, cap="butt"))
    parts += [
        stitch("M 500 1012 L 500 1066 Q 498 1092 474 1094", DENIM_STITCH),
        stitch("M 352 1010 Q 350 1064 308 1070", DENIM_STITCH),
        stitch("M 648 1010 Q 650 1064 692 1070", DENIM_STITCH),
        ellipse(500, 995, 11, 11, SUNSHINE),
        ellipse(500, 995, 5, 5, darker(SUNSHINE, 0.2)),
    ]
    for side in SIDES:
        x0, y0 = rig.leg_point(side, 0.16)
        x1, y1 = rig.leg_point(side, 0.66)
        off = side * 62
        parts.append(stitch("M %s %s L %s %s" % (n(x0 + off), n(y0), n(x1 + off), n(y1)), DENIM_STITCH))
    return parts


wearable("jeans", "Blue Jeans", "bottom", 60, jeans(), crop=[240, 881, 520, 520])


def rain_boots():
    fabric = FROG_GREEN
    deep = darker(fabric, 0.14)
    parts = []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        grow = FIT + 4
        rx_, ry_ = rig.FOOT["rx"] + grow, rig.FOOT["ry"] + grow
        parts += [
            blob([rig.leg_band(side, 0.46, 1.0), rig.foot_cover(side, grow)], fabric),
            leg_cuff(side, 0.51, lighter(fabric, 0.12), 22),
            lune(cx, cy, rx_, ry_, 10, 170, deep, flatness=1.5),
        ]
        # A little frog face on each toe.
        for eye in (-1, 1):
            ex = cx + eye * 36
            parts += [ellipse(ex, cy - 20, 21, 21, deep), ellipse(ex, cy - 20, 17, 17, WHITE),
                      ellipse(ex, cy - 18, 9, 10, EYE_COLOR), ellipse(ex - 3, cy - 22, 3, 3, WHITE)]
        parts.append(stroke("M %s %s Q %s %s %s %s" % (n(cx - 24), cy + 10, n(cx), cy + 28, n(cx + 24), cy + 10), deep, 6))
    return parts


wearable("rain-boots", "Froggy Rain Boots", "feet", 60, rain_boots(), crop=[235, 1057, 530, 530])


def rain_hat():
    fabric, line = RAIN_YELLOW, darker(RAIN_YELLOW)
    crown = Path("M 346 332 C 346 190 412 134 500 134 C 588 134 654 190 654 332 Z")
    brim = Path("M 232 382 Q 304 300 500 286 Q 696 300 768 382 Q 778 404 752 400 "
                "Q 640 346 500 342 Q 360 346 248 400 Q 222 404 232 382 Z")
    return [
        blob([crown], fabric),
        stroke("M 500 138 Q 446 204 432 282", RAIN_YELLOW_DEEP, 5),
        stroke("M 500 138 Q 554 204 568 282", RAIN_YELLOW_DEEP, 5),
        ellipse(410, 204, 26, 12, WHITE, opacity=0.55, rotate=-48),
        stroke("M 352 300 Q 500 262 648 300", RAIN_YELLOW_DEEP, 18, cap="butt"),
        ellipse(500, 136, 17, 10, RAIN_YELLOW_DEEP),
        blob([brim], lighter(fabric, 0.06), line),
        stroke("M 286 372 Q 396 318 500 314 Q 604 318 714 372", WHITE, 7, opacity=0.6),
    ]


wearable("rain-hat", "Rain Hat", "head", 60, rain_hat(), crop=[190, -44, 620, 620])


def umbrella():
    px, py = rig.PAW
    base, rx_, ry_, dip = -286, 150, 128, 28
    xs = [-150, -96, -34, 34, 96, 150]   # where the ribs meet the scalloped edge

    def panel(half, first, last):
        """Half-ellipse of half-width `half` with a scalloped lower edge between two ribs."""
        d = "M %s %s A %s %s 0 0 1 %s %s" % (n(-half), base, n(half), ry_, n(half), base)
        for i in range(last, first, -1):
            d += " Q %s %s %s %s" % (n((xs[i] + xs[i - 1]) / 2), base - dip, n(xs[i - 1]), base)
        return d + " Z"

    handle = "M 0 34 L 0 84 Q 0 116 -30 116 Q -58 116 -58 88"
    parts = [
        blob([Capsule(0, 40, 0, base - ry_ - 22, 12)], WOOD_LIGHT),
        stroke(handle, darker(BERRY), 30),
        stroke(handle, BERRY, 18),
        blob([Path(panel(150, 0, 5))], BUBBLEGUM),
        shape(panel(96, 1, 4), SUNSHINE),
        shape(panel(34, 2, 3), SKY),
        blob([Ellipse(0, base - ry_ - 20, 10)], BERRY),
    ]
    return [group(parts, "translate(%s %s) rotate(-10)" % (px, py))]


wearable("umbrella", "Rainbow Umbrella", "heldLeft", 60, umbrella(), crop=[-156, 535, 640, 640])

outfit("rainy-day", "Rainy Day", 60, ["raincoat", "jeans", "rain-boots", "rain-hat", "umbrella"])


# =======================================================================================
# Baker
# =======================================================================================

def baker_apron():
    shirt = SKY
    parts = []
    for side in SIDES:
        parts += [blob(rig.sleeve(side, 0.46), shirt), cuff(side, 0.42, WHITE, 20)]
    parts.append(blob([rig.torso_cover(1034)], shirt))
    # Neck straps, then the bib apron over the shirt.
    straps = [Capsule(mx(448, side), 812, mx(462, side), 700, 30) for side in SIDES]
    parts.append(blob(straps, LINEN, LINEN_LINE))
    apron = Path("M 436 798 Q 500 786 564 798 L 586 930 Q 650 944 702 966 L 690 1092 Q 688 1124 656 1126 "
                 "Q 500 1142 344 1126 Q 312 1124 310 1092 L 298 966 Q 350 944 414 930 Z")
    parts.append(blob([apron], LINEN, LINEN_LINE))
    parts += [
        stroke("M 318 986 Q 500 1010 682 986", BUBBLEGUM, 16, cap="butt"),
        heart(500, 872, 34, BUBBLEGUM),
        blob([Rect(436, 1026, 128, 72, 24)], LINEN, LINEN_LINE),
        stitch("M 450 1044 L 550 1044", LINEN_LINE),
    ]
    return parts


wearable("baker-apron", "Baker Apron", "top", 70, baker_apron(), crop=[180, 582, 640, 640])


def check_pants():
    fabric, check = "#D9F0FC", "#6DBBE8"
    shapes = [rig.pelvis(985)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, 0.86)
    parts = [blob(shapes, fabric, darker(SKY, 0.14))]
    # Gingham: see-through stripes both ways, so the crossings come out darker.
    for y in (1040, 1104):
        half = torso_half(y, 6)
        parts.append(stroke("M %s %s L %s %s" % (n(500 - half), y, n(500 + half), y), check, 26, cap="butt", opacity=0.45))
    for side in SIDES:
        for t in (0.23, 0.53):
            parts.append(leg_cuff(side, t, check, 26)[:-2] + ' opacity="0.45"/>')
        for off in (-44, 40):
            x0, y0 = rig.leg_point(side, -0.52)
            x1, y1 = rig.leg_point(side, 0.86)
            parts.append(stroke("M %s %s L %s %s" % (n(x0 + side * off), n(y0), n(x1 + side * off), n(y1)),
                                check, 26, cap="butt", opacity=0.45))
    parts.append(stroke("M 284 996 L 716 996", WHITE, 22, cap="butt"))
    parts += [leg_cuff(side, 0.81, WHITE, 22) for side in SIDES]
    return parts


wearable("check-pants", "Checkered Pants", "bottom", 70, check_pants(), crop=[240, 885, 520, 520])


def chef_hat():
    puff = [Ellipse(500, 142, 120, 84), Ellipse(388, 172, 90, 72), Ellipse(612, 172, 90, 72),
            Ellipse(500, 208, 150, 44)]
    band = Path("M 344 238 Q 500 222 656 238 L 662 322 Q 500 292 338 322 Z")
    return [
        blob(puff, LINEN, LINEN_LINE),
        stroke("M 432 232 Q 404 176 432 128", LINEN_SHADE, 9),
        stroke("M 568 232 Q 596 176 568 128", LINEN_SHADE, 9),
        ellipse(500, 228, 140, 20, LINEN_SHADE),
        blob([band], LINEN, LINEN_LINE),
        stroke("M 420 246 L 418 296", LINEN_SHADE, 8),
        stroke("M 500 242 L 500 290", LINEN_SHADE, 8),
        stroke("M 580 246 L 582 296", LINEN_SHADE, 8),
    ]


wearable("chef-hat", "Chef Hat", "head", 70, chef_hat(), crop=[265, -45, 470, 470])


def cupcake():
    px, py = mx(rig.PAW[0], RIGHT), rig.PAW[1]
    x = px + 4
    wrapper = Path("M %s %s L %s %s L %s %s Q %s %s %s %s L %s %s Q %s %s %s %s Z" % (
        x - 78, py - 62, x + 78, py - 62, x + 58, py + 34, x + 55, py + 50, x + 40, py + 50,
        x - 40, py + 50, x - 55, py + 50, x - 58, py + 34))
    parts = [blob([wrapper], LAVENDER)]
    for off in (-40, -14, 14, 40):
        parts.append(stroke("M %s %s L %s %s" % (n(x + off * 1.25), py - 52, n(x + off), py + 40),
                            lighter(LAVENDER, 0.09), 9, cap="butt"))
    frosting = [Ellipse(x, py - 70, 92, 38), Ellipse(x, py - 112, 68, 34), Ellipse(x, py - 148, 42, 28)]
    parts.append(blob(frosting, BUBBLEGUM))
    parts += [
        stroke("M %s %s Q %s %s %s %s" % (x - 62, py - 94, x, py - 74, x + 62, py - 94), darker(BUBBLEGUM, 0.08), 6),
        stroke("M %s %s Q %s %s %s %s" % (x - 40, py - 134, x, py - 118, x + 40, py - 134), darker(BUBBLEGUM, 0.08), 6),
    ]
    for dx, dy, color, angle in ((-52, -62, SUNSHINE, 30), (-6, -58, WHITE, -20), (44, -66, MINT, 50),
                                 (-30, -104, MINT, -40), (26, -100, SUNSHINE, 15), (2, -142, WHITE, 60)):
        parts.append(ellipse(x + dx, py + dy, 11, 5, color, rotate=angle))
    parts += [
        stroke("M %s %s Q %s %s %s %s" % (x, py - 186, x + 8, py - 214, x + 30, py - 222), "#7BBF6A", 6),
        blob([Ellipse(x, py - 184, 22)], CHERRY),
        ellipse(x - 7, py - 191, 6, 4, WHITE, opacity=0.75, rotate=-30),
    ]
    return parts


wearable("cupcake", "Cupcake", "heldRight", 70, cupcake(), crop=[628, 765, 320, 320])

outfit("baker", "Baker", 70, ["baker-apron", "check-pants", "chef-hat", "cupcake"])


# =======================================================================================
# Animal Doctor
# =======================================================================================

def doctor_coat():
    parts = []
    for side in SIDES:
        parts += [blob(rig.sleeve(side, 0.84), COAT_WHITE, COAT_LINE), cuff(side, 0.805, COAT_SHADE, 16)]
    parts.append(blob([rig.dress(955, 1146, 242, hem_drop=18)], COAT_WHITE, COAT_LINE))
    # The coloured top showing in the open neck, with collar flaps either side.
    parts.append(blob([Path("M 408 690 L 592 690 L 500 908 Z")], TEAL))
    collar = [Path("M %s 700 L %s 812 L %s 848 L %s 742 Z" % (
        n(mx(424, s)), n(mx(470, s)), n(mx(404, s)), n(mx(372, s)))) for s in SIDES]
    parts.append(blob(collar, COAT_WHITE, COAT_LINE))
    # Front opening, buttons, chest pocket with a heart.
    parts.append(stroke("M 500 912 L 500 1158", COAT_LINE, 6))
    for y in (966, 1050):
        parts += [ellipse(528, y, 14, 14, darker(TEAL)), ellipse(528, y, 10, 10, TEAL)]
    parts += [
        blob([Rect(586, 912, 92, 82, 18)], COAT_WHITE, COAT_LINE),
        stroke("M 590 934 L 674 934", COAT_LINE, 5),
        heart(632, 966, 17, BUBBLEGUM),
        stroke("M 302 1118 Q 500 1150 698 1118", COAT_SHADE, 12, cap="butt"),
    ]
    return parts


wearable("doctor-coat", "Doctor Coat", "top", 80, doctor_coat(), crop=[130, 542, 740, 740])


def scrub_pants():
    fabric = TEAL
    shapes = [rig.pelvis(985)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, 0.88)
    parts = [blob(shapes, fabric)]
    parts.append(stroke("M 284 995 L 716 995", lighter(fabric, 0.1), 20, cap="butt"))
    parts += [leg_cuff(side, 0.835, lighter(fabric, 0.1), 18) for side in SIDES]
    # Drawstring bow and one patch pocket.
    parts += [
        stroke("M 500 1008 Q 462 984 456 1010 Q 462 1034 500 1008 Q 538 984 544 1010 Q 538 1034 500 1008", WHITE, 7),
        stroke("M 498 1010 L 482 1056 M 502 1010 L 518 1056", WHITE, 7),
        blob([Rect(564, 1186, 84, 72, 16)], lighter(fabric, 0.07), darker(fabric)),
        stitch("M 576 1204 L 636 1204", darker(fabric)),
    ]
    return parts


wearable("scrub-pants", "Scrub Pants", "bottom", 80, scrub_pants(), crop=[240, 888, 520, 520])


def stethoscope():
    paths = ["M 420 674 C 416 760 462 800 500 818", "M 580 674 C 584 760 538 800 500 818", "M 500 818 L 500 880"]
    parts = tube(paths, TUBE, 16)
    for side in SIDES:
        parts.append(blob([Ellipse(mx(420, side), 672, 13)], darker(TUBE, 0.1)))
    parts += [
        blob([Ellipse(500, 908, 40)], METAL, METAL_LINE),
        ellipse(500, 908, 27, 27, WHITE),
        heart(500, 908, 14, BUBBLEGUM),
    ]
    return parts


wearable("stethoscope", "Stethoscope", "neck", 80, stethoscope(), crop=[330, 633, 340, 340])


def doctor_bag():
    px, py = rig.PAW
    fabric = SKY
    handle = "M %s %s C %s %s %s %s %s %s" % (px - 44, py + 76, px - 58, py - 34, px + 58, py - 34, px + 44, py + 76)
    body = Path("M %s %s Q %s %s %s %s L %s %s Q %s %s %s %s L %s %s Q %s %s %s %s L %s %s Q %s %s %s %s Z" % (
        px - 84, py + 76, px - 84, py + 58, px - 66, py + 58, px + 66, py + 58, px + 84, py + 58, px + 84, py + 76,
        px + 98, py + 164, px + 100, py + 186, px + 78, py + 186, px - 78, py + 186, px - 100, py + 186, px - 98, py + 164))
    return [
        stroke(handle, darker(fabric, 0.22), 24),
        stroke(handle, darker(fabric, 0.06), 12),
        blob([body], fabric),
        shape("M %s %s Q %s %s %s %s L %s %s Q %s %s %s %s L %s %s L %s %s Z" % (
            px - 84, py + 76, px - 84, py + 58, px - 66, py + 58, px + 66, py + 58,
            px + 84, py + 58, px + 84, py + 76, px + 87, py + 96, px - 87, py + 96), darker(fabric, 0.08)),
        blob([Rect(px - 17, py + 80, 34, 26, 8)], SUNSHINE),
        ellipse(px, py + 142, 33, 33, WHITE),
        heart(px, py + 143, 17, BUBBLEGUM),
    ]


wearable("doctor-bag", "Doctor Bag", "heldLeft", 80, doctor_bag(), crop=[85, 966, 260, 260])

outfit("animal-doctor", "Animal Doctor", 80, ["doctor-coat", "scrub-pants", "stethoscope", "doctor-bag"])
