"""The six wish charms (SPEC §3.6): chunky, sparkly little tokens on a 200 x 200 artboard."""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)

LINE = 6   # outline width: chunky at this small size


# --- helpers local to this module ------------------------------------------------------

def sparkle(cx, cy, r, fill=WHITE):
    """A four-pointed twinkle."""
    return shape("M %s %s Q %s %s %s %s Q %s %s %s %s Q %s %s %s %s Q %s %s %s %s Z" % (
        n(cx), n(cy - r), n(cx), n(cy), n(cx + r), n(cy), n(cx), n(cy), n(cx), n(cy + r),
        n(cx), n(cy), n(cx - r), n(cy), n(cx), n(cy), n(cx), n(cy - r)), fill)


def star_d(cx, cy, r, inner=0.5, rotate=-90):
    points = []
    for i in range(10):
        radius = r if i % 2 == 0 else r * inner
        a = math.radians(rotate + i * 36)
        points.append("%s %s" % (n(cx + radius * math.cos(a)), n(cy + radius * math.sin(a))))
    return "M " + " L ".join(points) + " Z"


def shine(cx, cy, rx, ry, rotate=-30, opacity=0.75):
    return ellipse(cx, cy, rx, ry, WHITE, opacity=opacity, rotate=rotate)


# --- star ------------------------------------------------------------------------------

def star_charm():
    return [
        # A fat outline rounds the points off so the star looks soft.
        blob([Path(star_d(100, 106, 76, inner=0.56))], SUNSHINE, darker(SUNSHINE, 0.2), width=10),
        shape(star_d(100, 108, 46, inner=0.58), "#FFE89A"),
        shine(76, 82, 13, 7),
        sparkle(164, 42, 19, "#FFE89A"), sparkle(32, 160, 14, "#FFE89A"), sparkle(172, 156, 11, "#FFE89A"),
    ]


charm("star", "Star", star_charm())


# --- moon ------------------------------------------------------------------------------

def moon_charm():
    color = "#FFE08A"
    # A crescent: the big circle with a smaller circle bitten out of its upper right.
    cx, cy, r = 92, 104, 78
    bx, by, br = 128, 82, 62
    d = math.hypot(bx - cx, by - cy)
    a = (r * r - br * br + d * d) / (2 * d)
    h = math.sqrt(r * r - a * a)
    ux, uy = (bx - cx) / d, (by - cy) / d
    p1 = (cx + a * ux + h * uy, cy + a * uy - h * ux)
    p2 = (cx + a * ux - h * uy, cy + a * uy + h * ux)
    top, bottom = (p1, p2) if p1[1] < p2[1] else (p2, p1)
    crescent = "M %s %s A %s %s 0 1 0 %s %s A %s %s 0 0 1 %s %s Z" % (
        n(top[0]), n(top[1]), r, r, n(bottom[0]), n(bottom[1]), br, br, n(top[0]), n(top[1]))
    return [
        blob([Path(crescent)], color, darker(color, 0.22), width=LINE),
        ellipse(52, 112, 13, 13, "#FFD05E"), ellipse(78, 150, 9, 9, "#FFD05E"), ellipse(60, 70, 7, 7, "#FFD05E"),
        shine(44, 84, 6, 12, rotate=20),
        blob([Path(star_d(140, 84, 27, inner=0.55))], WHITE, "#C9B6F2", width=5),
        sparkle(176, 158, 14, LAVENDER), sparkle(164, 30, 10, LAVENDER),
    ]


charm("moon", "Moon", moon_charm())


# --- rainbow ---------------------------------------------------------------------------

def rainbow_charm():
    cx, cy = 100, 138
    bands = ((77, BUBBLEGUM), (59, SUNSHINE), (41, MINT), (23, SKY))
    width = 19
    # Outline: a fatter stroke under the outermost band and one under the innermost.
    parts = [stroke("M %s %s A 77 77 0 0 1 %s %s" % (cx - 77, cy, cx + 77, cy), darker(BUBBLEGUM, 0.14), width + 2 * LINE, cap="butt"),
             stroke("M %s %s A 23 23 0 0 1 %s %s" % (cx - 23, cy, cx + 23, cy), darker(SKY, 0.16), width + 2 * LINE, cap="butt")]
    for radius, color in bands:
        parts.append(stroke("M %s %s A %s %s 0 0 1 %s %s" % (cx - radius, cy, radius, radius, cx + radius, cy),
                            color, width, cap="butt"))
    for side in SIDES:
        x = cx + side * 52
        parts.append(blob([Ellipse(x - 19, cy + 12, 19, 17), Ellipse(x + 19, cy + 12, 19, 17), Ellipse(x, cy - 3, 22, 21),
                           Rect(x - 24, cy + 10, 48, 19, 9)], WHITE, "#8CCBF0", width=5))
    parts += [sparkle(100, 30, 15, SUNSHINE), sparkle(28, 66, 11, SUNSHINE), sparkle(172, 66, 11, SUNSHINE)]
    return parts


charm("rainbow", "Rainbow", rainbow_charm())


# --- flower ----------------------------------------------------------------------------

def flower_charm():
    petals = []
    for i in range(6):
        a = math.radians(-90 + i * 60)
        petals.append(Ellipse(100 + 46 * math.cos(a), 100 + 46 * math.sin(a), 34))
    parts = [blob(petals, BUBBLEGUM, width=LINE)]
    for i in range(6):
        a = math.radians(-90 + i * 60)
        parts.append(ellipse(100 + 52 * math.cos(a), 100 + 52 * math.sin(a), 17, 17, "#FFB5CB"))
    parts += [blob([Ellipse(100, 100, 31)], SUNSHINE, width=LINE), ellipse(100, 102, 19, 19, "#FFE89A"),
              shine(88, 88, 8, 5), sparkle(172, 32, 13, SUNSHINE), sparkle(28, 172, 10, SUNSHINE)]
    return parts


charm("flower", "Flower", flower_charm())


# --- butterfly -------------------------------------------------------------------------

def butterfly_charm():
    body = "#9B82E3"
    lower = [Ellipse(100 + side * 40, 136, 34, 31, side * -24) for side in SIDES]
    upper = [Ellipse(100 + side * 46, 80, 42, 39, side * 22) for side in SIDES]
    parts = [blob(lower, BUBBLEGUM, width=LINE), blob(upper, LAVENDER, width=LINE)]
    for side in SIDES:
        parts += [ellipse(100 + side * 48, 80, 25, 22, "#E3D7FA", rotate=side * 22),
                  ellipse(100 + side * 58, 72, 9, 9, BUBBLEGUM),
                  ellipse(100 + side * 42, 138, 16, 14, "#FFC4D8", rotate=side * -24),
                  ellipse(100 + side * 50, 142, 6, 6, SUNSHINE),
                  stroke("M %s 62 Q %s 34 %s 26" % (100 + side * 5, 100 + side * 10, 100 + side * 26), body, 6),
                  ellipse(100 + side * 28, 25, 6.5, 6.5, body)]
    parts += [blob([Capsule(100, 66, 100, 150, 22)], body, width=5), shine(96, 80, 3, 8, rotate=0, opacity=0.5),
              sparkle(100, 184, 9, SUNSHINE)]
    return parts


charm("butterfly", "Butterfly", butterfly_charm())


# --- cloud -----------------------------------------------------------------------------

def cloud_charm():
    puffs = [Ellipse(58, 118, 40, 34), Ellipse(142, 120, 42, 32), Ellipse(84, 84, 38, 36), Ellipse(124, 92, 34, 32),
             Rect(40, 112, 122, 40, 20)]
    return [
        blob(puffs, "#F7FBFF", "#8CCBF0", width=LINE),
        shape("M 40 136 Q 100 160 162 136 L 160 140 Q 150 152 142 152 L 58 152 Q 46 152 40 136 Z", "#DCEFFB"),
        ellipse(64, 126, 12, 8, BUBBLEGUM, opacity=0.4), ellipse(136, 126, 12, 8, BUBBLEGUM, opacity=0.4),
        shine(74, 74, 12, 7),
        sparkle(164, 52, 17, SUNSHINE), sparkle(32, 58, 11, SUNSHINE), sparkle(150, 176, 10, SUNSHINE),
    ]


charm("cloud", "Cloud", cloud_charm())
