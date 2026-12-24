"""The five places after the Workshop (SPEC §3.5): 1600 x 1200 each.

Every scene follows the same plan as `places.workshop`: a clear ground band from about
y 850 down, a rug (or blanket, towel, landing spot) under the friend at (800, 1020), a calm
middle behind where the friend stands (x 550-1050), and the charming detail to the left
and right of that and along the top, so the scene still reads when only its central
900 px of width is on screen.
"""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)

W, H = 1600, 1200
SKY_PALE = "#CFEFFF"
LEAF, LEAF_DARK, LEAF_LIGHT = "#8AD6A4", "#6CC48A", "#A6E3BA"
ROSE = "#FF7F9C"


# --- helpers local to this module ------------------------------------------------------

def poly(points, fill, opacity=None):
    return shape("M " + " L ".join("%s %s" % (n(x), n(y)) for x, y in points) + " Z", fill, opacity)


def mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def clip_x(points, lo=0, hi=W):
    """Clips a convex polygon to lo <= x <= hi, so floor tiles never leave the artboard."""
    for limit, keep in ((lo, lambda x: x >= lo), (hi, lambda x: x <= hi)):
        out = []
        for i, current in enumerate(points):
            previous = points[i - 1]
            if keep(current[0]) != keep(previous[0]):
                t = (limit - previous[0]) / (current[0] - previous[0])
                out.append((limit, previous[1] + (current[1] - previous[1]) * t))
            if keep(current[0]):
                out.append(current)
        points = out
    return points


def cloud(cx, cy, s=1.0, color=WHITE):
    return [ellipse(cx - 62 * s, cy + 12 * s, 54 * s, 38 * s, color), ellipse(cx + 60 * s, cy + 14 * s, 58 * s, 36 * s, color),
            ellipse(cx + 4 * s, cy - 14 * s, 66 * s, 52 * s, color),
            Rect(cx - 84 * s, cy + 14 * s, 172 * s, 36 * s, 18 * s).fill(color)]


def heart_d(cx, cy, w, h):
    def p(u, v):
        return "%s %s" % (n(cx + u * w), n(cy + v * h))
    return ("M %s C %s %s %s C %s %s %s C %s %s %s C %s %s %s Z" % (
        p(0, -0.26), p(-0.10, -0.56), p(-0.50, -0.56), p(-0.50, -0.16),
        p(-0.50, 0.14), p(-0.20, 0.34), p(0, 0.50), p(0.20, 0.34), p(0.50, 0.14), p(0.50, -0.16),
        p(0.50, -0.56), p(0.10, -0.56), p(0, -0.26)))


def circle_band(cx, cy, r, y0, y1):
    """Path data for the slice of a circle between heights y0 and y1 (a planet's stripe)."""
    h0 = math.sqrt(max(0.0, r * r - (y0 - cy) ** 2))
    h1 = math.sqrt(max(0.0, r * r - (y1 - cy) ** 2))
    return "M %s %s L %s %s A %s %s 0 0 1 %s %s L %s %s A %s %s 0 0 1 %s %s Z" % (
        n(cx - h0), n(y0), n(cx + h0), n(y0), n(r), n(r), n(cx + h1), n(y1), n(cx - h1), n(y1),
        n(r), n(r), n(cx - h0), n(y0))


def hill(cx, cy, rx, ry, fill):
    """The top half of an ellipse, cut off at the artboard's left and right edges."""
    x0, x1 = max(0, cx - rx), min(W, cx + rx)
    y0 = cy - ry * math.sqrt(max(0.0, 1 - ((x0 - cx) / rx) ** 2))
    y1 = cy - ry * math.sqrt(max(0.0, 1 - ((x1 - cx) / rx) ** 2))
    return shape("M %s %s A %s %s 0 0 1 %s %s L %s %s L %s %s Z" % (
        n(x0), n(y0), n(rx), n(ry), n(x1), n(y1), n(x1), n(cy), n(x0), n(cy)), fill)


def wood_floor(floor=WOOD_LIGHT, board=WOOD_DARK):
    """The Workshop's floorboards, so indoor places share a floor."""
    parts = [Rect(0, 868, W, 332).fill(floor), Rect(0, 846, W, 30).fill(board)]
    line = darker(floor, 0.06)
    for y in (950, 1040, 1130):
        parts.append(stroke("M 0 %d L 1600 %d" % (y, y), line, 4, cap="butt"))
    for x, y in ((180, 876), (520, 950), (980, 876), (1330, 950), (300, 1040), (760, 1040), (1180, 1040),
                 (120, 1130), (620, 1130), (1420, 1130)):
        parts.append(stroke("M %d %d L %d %d" % (x, y, x, min(H, y + (74 if y == 876 else 90))), line, 4, cap="butt"))
    return parts


def round_rug(rim, body, middle):
    return [ellipse(800, 1020, 430, 104, rim), ellipse(800, 1020, 396, 88, body), ellipse(800, 1020, 300, 60, middle)]


def flower(cx, base_y, height, r, color, center=SUNSHINE):
    """A flower on a stem growing up from (cx, base_y)."""
    top = base_y - height
    parts = [stroke("M %s %s Q %s %s %s %s" % (n(cx), n(base_y), n(cx + r * 0.4), n(base_y - height / 2), n(cx), n(top)), LEAF_DARK, max(6, r * 0.3)),
             ellipse(cx + r * 0.75, base_y - height * 0.36, r * 0.7, r * 0.3, LEAF_DARK, rotate=-28)]
    for i in range(5):
        a = math.radians(-90 + i * 72)
        parts.append(ellipse(cx + r * 0.95 * math.cos(a), top + r * 0.95 * math.sin(a), r * 0.72, r * 0.72, color))
    parts.append(ellipse(cx, top, r * 0.56, r * 0.56, center))
    return parts


# =======================================================================================
# Bedroom
# =======================================================================================

def bedroom():
    wall, wall_star = "#E6DDF8", "#EFE8FC"
    night = "#6F7CCB"
    parts = [Rect(0, 0, W, H).fill(wall)]
    # Tone-on-tone star wallpaper.
    for row, y in enumerate(range(230, 840, 150)):
        for x in range(90 + (row % 2) * 100, W - 20, 200):
            parts.append(star(x, y, 20, wall_star))
    parts += wood_floor()
    parts += round_rug("#7FCFB4", "#BDEEDD", "#D6F6EA")

    # Window with the moon (right).
    parts += [Rect(1090, 180, 300, 392, 22).fill(WHITE), Rect(1108, 198, 264, 356, 10).fill(night)]
    parts += [ellipse(1172, 290, 50, 50, SUNSHINE), ellipse(1196, 276, 44, 44, night)]
    for x, y, r, color in ((1304, 262, 17, WHITE), (1322, 452, 13, WHITE), (1166, 470, 14, SUNSHINE),
                           (1286, 330, 8, SUNSHINE), (1146, 412, 8, WHITE)):
        parts.append(star(x, y, r, color))
    parts += [Rect(1233, 198, 14, 356).fill(WHITE), Rect(1108, 370, 264, 14).fill(WHITE),
              Rect(1072, 562, 336, 26, 11).fill(WHITE), Rect(1072, 578, 336, 10, 5).fill("#D9CCF1")]
    curtain, fold = "#FFB5CB", "#FF9DB8"
    parts += [shape("M 1052 170 L 1144 170 Q 1150 330 1096 432 Q 1078 506 1086 604 L 1052 604 Z", curtain),
              shape("M 1428 170 L 1336 170 Q 1330 330 1384 432 Q 1402 506 1394 604 L 1428 604 Z", curtain),
              stroke("M 1100 176 Q 1104 320 1070 430", fold, 7), stroke("M 1380 176 Q 1376 320 1410 430", fold, 7),
              ellipse(1092, 436, 22, 13, SUNSHINE), ellipse(1388, 436, 22, 13, SUNSHINE),
              Rect(1030, 150, 420, 18, 9).fill(WOOD_DARK), ellipse(1030, 159, 17, 17, WOOD_DARK), ellipse(1450, 159, 17, 17, WOOD_DARK)]

    # Night stand and lamp under the window.
    parts += [ellipse(1222, 672, 124, 96, "#FFF3C4", opacity=0.6),
              Rect(1130, 742, 184, 150, 14).fill(WOOD_LIGHT), Rect(1118, 730, 208, 26, 11).fill(WOOD_DARK),
              Rect(1150, 776, 144, 46, 10).fill(lighter(WOOD_LIGHT, 0.07)), Rect(1150, 834, 144, 46, 10).fill(lighter(WOOD_LIGHT, 0.07)),
              ellipse(1222, 799, 10, 10, WOOD_DARK), ellipse(1222, 857, 10, 10, WOOD_DARK),
              Rect(1210, 688, 24, 44, 6).fill(WHITE), ellipse(1222, 730, 40, 10, WHITE),
              poly([(1184, 614), (1260, 614), (1286, 694), (1158, 694)], SUNSHINE),
              Rect(1158, 682, 128, 12, 6).fill(darker(SUNSHINE, 0.08))]

    # Pictures on the wall above the bed.
    parts += [Rect(136, 342, 208, 208, 18).fill(WHITE), Rect(154, 360, 172, 172, 10).fill("#CDEBFA"), star(240, 448, 58, SUNSHINE),
              Rect(388, 286, 140, 140, 16).fill(WHITE), Rect(402, 300, 112, 112, 8).fill("#FFE3EC"),
              shape(heart_d(458, 360, 70, 64), BUBBLEGUM)]

    # The bed (left), with its headboard toward the middle so it reads when cropped.
    blanket, blanket_light = "#FF9DB8", "#FFC4D5"
    parts += [Rect(26, 868, 34, 62, 8).fill(WOOD_DARK), Rect(462, 868, 34, 62, 8).fill(WOOD_DARK),
              Rect(488, 548, 56, 372, 28).fill(WOOD_DARK), ellipse(516, 548, 40, 40, WOOD_DARK),
              ellipse(516, 544, 22, 22, WOOD_LIGHT),
              Rect(0, 806, 506, 76, 16).fill(WOOD_LIGHT),
              Rect(0, 726, 500, 96, 26).fill("#FFFDF8"),
              ellipse(404, 716, 86, 44, WHITE), ellipse(404, 726, 70, 26, "#EDE8F8"), ellipse(404, 714, 78, 34, WHITE),
              shape("M 0 716 Q 170 690 318 716 L 318 838 Q 286 874 254 838 Q 222 874 190 838 Q 158 874 126 838 "
                    "Q 94 874 62 838 Q 30 874 0 842 Z", blanket),
              shape("M 286 708 Q 318 700 344 716 L 344 760 Q 318 770 286 760 Z", blanket_light)]
    for x, y, r in ((70, 760, 20), (170, 790, 16), (250, 750, 20), (120, 822, 12), (216, 826, 12), (30, 808, 12)):
        parts.append(star(x, y, r, WHITE))

    # Fairy lights along the top.
    colors = (SUNSHINE, BUBBLEGUM, SUNSHINE, MINT, SUNSHINE, SKY)
    wire, index = "#B7A6E2", 0
    for x0 in (0, 400, 800, 1200):
        parts.append(stroke("M %d 44 Q %d 152 %d 44" % (x0, x0 + 200, x0 + 400), wire, 5, cap="butt"))
    for x0 in (0, 400, 800, 1200):
        for i in range(6):
            t = (i + 0.5) / 6
            x, y = x0 + 400 * t, 44 + 108 * 2 * t * (1 - t) + 16
            color = colors[index % len(colors)]
            index += 1
            parts += [ellipse(x, y, 30, 30, color, opacity=0.3), ellipse(x, y, 14, 17, color),
                      ellipse(x - 4, y - 6, 4, 5, WHITE, opacity=0.8)]
    return parts


place("bedroom", "Bedroom", 20, bedroom())


# =======================================================================================
# Garden Picnic
# =======================================================================================

def garden():
    grass, tuft = "#A2E0B0", "#84CF98"
    parts = [Rect(0, 0, W, H).fill(SKY_PALE)]
    parts += [ellipse(1200, 150, 112, 112, "#FFF4C6"), ellipse(1200, 150, 74, 74, SUNSHINE)]
    parts += cloud(330, 170, 1.0) + cloud(770, 84, 0.6) + cloud(1460, 330, 0.85)
    # Far hills, then the lawn.
    parts += [hill(330, 930, 660, 270, "#C9EFD9"), hill(1300, 950, 700, 270, "#B9E9CD")]
    parts.append(shape("M 0 850 Q 800 800 1600 850 L 1600 1200 L 0 1200 Z", grass))

    # Apple tree (left).
    parts.append(poly([(142, 870), (160, 470), (230, 470), (248, 870)], WOOD_DARK))
    parts.append(poly([(142, 870), (160, 470), (188, 470), (180, 870)], darker(WOOD_DARK, 0.06)))
    parts += [ellipse(132, 424, 126, 112, LEAF), ellipse(306, 424, 136, 116, LEAF), ellipse(194, 308, 186, 174, LEAF),
              ellipse(146, 252, 96, 70, LEAF_LIGHT), ellipse(318, 392, 60, 40, LEAF_LIGHT)]
    for x, y in ((92, 412), (262, 300), (352, 456), (200, 430), (58, 300)):
        parts += [ellipse(x, y, 20, 20, ROSE), ellipse(x - 6, y - 7, 6, 5, WHITE, opacity=0.7)]

    # Flowering bush (right).
    parts += [ellipse(1468, 832, 126, 96, LEAF), ellipse(1376, 854, 96, 64, LEAF), ellipse(1452, 792, 72, 46, LEAF_LIGHT)]
    for x, y, color in ((1410, 806, BUBBLEGUM), (1492, 770, WHITE), (1546, 832, BUBBLEGUM), (1352, 852, WHITE), (1464, 866, LAVENDER)):
        parts += [ellipse(x, y, 17, 17, color), ellipse(x, y, 7, 7, SUNSHINE)]

    # Grass tufts.
    for x, y in ((120, 930), (620, 900), (980, 902), (1310, 1160), (700, 1160), (1010, 1150), (240, 1150), (1540, 990)):
        parts.append(stroke("M %d %d l 10 -26 l 8 26 l 12 -22 l 6 22" % (x, y), tuft, 6))

    # Gingham picnic blanket where the friend stands.
    tl, tr, br, bl = (478, 950), (1122, 950), (1214, 1112), (386, 1112)
    parts.append(poly([(tl[0] - 8, tl[1] - 6), (tr[0] + 8, tr[1] - 6), (br[0] + 10, br[1] + 8), (bl[0] - 10, bl[1] + 8)], "#FF9DB8"))
    parts.append(poly([tl, tr, br, bl], "#FFF6F2"))
    columns, rows = 9, 5
    for i in range(0, columns, 2):
        a, b = i / columns, (i + 1) / columns
        parts.append(poly([mix(tl, tr, a), mix(tl, tr, b), mix(bl, br, b), mix(bl, br, a)], BUBBLEGUM, opacity=0.5))
    for j in range(0, rows, 2):
        a, b = j / rows, (j + 1) / rows
        parts.append(poly([mix(tl, bl, a), mix(tr, br, a), mix(tr, br, b), mix(tl, bl, b)], BUBBLEGUM, opacity=0.5))

    # Picnic basket on the corner of the blanket.
    bx = 1190
    parts += [stroke("M %d 900 Q %d 790 %d 900" % (bx - 54, bx, bx + 54), WOOD_DARK, 15),
              ellipse(bx - 24, 880, 25, 24, ROSE), ellipse(bx - 31, 872, 7, 6, WHITE, opacity=0.7),
              ellipse(bx + 26, 878, 30, 22, SUNSHINE),
              poly([(bx - 66, 892), (bx + 66, 892), (bx + 40, 936), (bx - 10, 912), (bx - 44, 940)], WHITE),
              Rect(bx - 66, 900, 132, 100, 20).fill(WOOD_LIGHT), Rect(bx - 74, 890, 148, 28, 13).fill(WOOD_DARK)]
    for y in (940, 968):
        parts.append(stroke("M %d %d L %d %d" % (bx - 60, y, bx + 60, y), darker(WOOD_LIGHT, 0.1), 5, cap="butt"))
    for x in (bx - 34, bx, bx + 34):
        parts.append(stroke("M %d 924 L %d 992" % (x, x), darker(WOOD_LIGHT, 0.1), 5, cap="butt"))

    # Flowers, left and right of the blanket.
    for cx, base_y, height, r, color, center in (
            (60, 960, 84, 22, WHITE, SUNSHINE), (398, 912, 86, 22, BUBBLEGUM, SUNSHINE), (468, 928, 60, 17, LAVENDER, SUNSHINE),
            (322, 950, 74, 20, SUNSHINE, WHITE), (236, 1010, 100, 26, BUBBLEGUM, SUNSHINE), (120, 1090, 112, 30, LAVENDER, SUNSHINE),
            (318, 1170, 110, 28, WHITE, SUNSHINE), (1300, 930, 70, 19, LAVENDER, SUNSHINE), (1400, 1010, 100, 26, BUBBLEGUM, SUNSHINE),
            (1500, 1100, 112, 30, SUNSHINE, WHITE), (1290, 1150, 104, 27, WHITE, SUNSHINE), (1560, 960, 70, 19, LAVENDER, SUNSHINE)):
        parts += flower(cx, base_y, height, r, color, center)

    # Butterflies in the sky.
    for x, y, color, tilt in ((452, 560, BUBBLEGUM, -18), (1130, 470, LAVENDER, 16)):
        parts += [ellipse(x - 17, y - 8, 20, 15, color, rotate=tilt + 30), ellipse(x + 17, y - 8, 20, 15, color, rotate=tilt - 30),
                  ellipse(x - 12, y + 12, 13, 10, lighter(color, 0.06), rotate=tilt - 20),
                  ellipse(x + 12, y + 12, 13, 10, lighter(color, 0.06), rotate=tilt + 20),
                  ellipse(x, y, 5, 17, darker(color, 0.25))]
    return parts


place("garden", "Garden Picnic", 30, garden())


# =======================================================================================
# Castle
# =======================================================================================

def castle():
    wall, joint, trim = "#EBE1F8", "#DFD3F2", "#CBB8EA"
    gold = "#F7C64A"
    parts = [Rect(0, 0, W, H).fill(wall)]
    # Stone blocks, tone on tone.
    for row, y in enumerate(range(150, 860, 116)):
        parts.append(stroke("M 0 %d L 1600 %d" % (y, y), joint, 6, cap="butt"))
        for x in range(100 + (row % 2) * 110, W, 220):
            parts.append(stroke("M %d %d L %d %d" % (x, y, x, min(y + 116, 850)), joint, 6, cap="butt"))

    # Checkered floor in perspective.
    tile_a, tile_b = "#F8EDF6", "#E9D8F0"
    parts.append(Rect(0, 868, W, 332).fill(tile_a))
    vx, vy = 800, 380
    rows = (868, 916, 978, 1062, 1200)
    for r in range(len(rows) - 1):
        y0, y1 = rows[r], rows[r + 1]
        for c, xb in enumerate(range(-1600, 3200, 240)):
            if (r + c) % 2:
                continue

            def at(x_bottom, y):
                return (vx + (x_bottom - vx) * (y - vy) / (H - vy), y)
            cell = clip_x([at(xb, y0), at(xb + 240, y0), at(xb + 240, y1), at(xb, y1)])
            if len(cell) >= 3:
                parts.append(poly(cell, tile_b))
    parts.append(Rect(0, 846, W, 28).fill(trim))

    # Royal carpet running up to the friend.
    parts += [poly([(606, 874), (994, 874), (1270, 1200), (330, 1200)], gold),
              poly([(626, 874), (974, 874), (1236, 1200), (364, 1200)], "#FF9DB8"),
              ellipse(800, 1026, 236, 62, "#FFBBD0")]

    # Arched windows (far left and right).
    for x in (110, 1310):
        cx = x + 90
        parts += [shape("M %d 650 L %d 340 A 90 90 0 0 1 %d 340 L %d 650 Z" % (x, x, x + 180, x + 180), trim),
                  shape("M %d 634 L %d 340 A 74 74 0 0 1 %d 340 L %d 634 Z" % (x + 16, x + 16, x + 164, x + 164), "#C8ECFB")]
        parts += cloud(cx + 8, 400, 0.36)
        parts += [Rect(cx - 6, 268, 12, 366).fill(trim), Rect(x + 16, 452, 148, 12).fill(trim),
                  Rect(x - 16, 640, 212, 24, 10).fill(trim)]

    # Tall banners either side of the friend.
    for x, color, emblem in ((462, "#7CC4EC", "star"), (1138, BUBBLEGUM, "heart")):
        parts += [Rect(x - 92, 176, 184, 16, 8).fill(gold), ellipse(x - 92, 184, 15, 15, gold), ellipse(x + 92, 184, 15, 15, gold),
                  poly([(x - 72, 190), (x + 72, 190), (x + 72, 606), (x, 548), (x - 72, 606)], color),
                  poly([(x - 72, 190), (x + 72, 190), (x + 72, 232), (x - 72, 232)], lighter(color, 0.1)),
                  stroke("M %d 244 L %d 244" % (x - 72, x + 72), gold, 8, cap="butt"),
                  ellipse(x, 372, 56, 56, lighter(color, 0.12))]
        parts.append(star(x, 372, 42, SUNSHINE) if emblem == "star" else shape(heart_d(x, 374, 70, 64), WHITE))
        parts += [star(x, 478, 15, WHITE), star(x - 34, 296, 10, WHITE), star(x + 34, 296, 10, WHITE)]

    # Scalloped valance with gold trim along the top.
    drape = "#FF9DB8"
    parts.append(Rect(0, 0, W, 62).fill(drape))
    for x in range(80, W, 160):
        parts += [shape("M %d 60 A 80 62 0 0 0 %d 60 Z" % (x - 80, x + 80), drape),
                  stroke("M %d 60 A 80 62 0 0 0 %d 60" % (x - 76, x + 76), gold, 10, cap="butt")]
    for x in range(160, W, 160):
        parts += [Rect(x - 5, 56, 10, 34, 5).fill(gold), ellipse(x, 96, 13, 16, gold)]
    parts.append(Rect(0, 0, W, 22).fill(darker(drape, 0.06)))
    return parts


place("castle", "Castle", 40, castle())


# =======================================================================================
# Beach
# =======================================================================================

def beach():
    sea, sea_far = "#8FD5F2", "#7AC8EC"
    sand, wet = "#FBE6BC", "#F1D6A2"
    parts = [Rect(0, 0, W, 500).fill(SKY_PALE)]
    parts += [ellipse(1210, 150, 110, 110, "#FFF4C6"), ellipse(1210, 150, 72, 72, SUNSHINE)]
    parts += cloud(720, 96, 0.6) + cloud(1460, 290, 0.8)
    parts += [Rect(0, 470, W, 420).fill(sea), Rect(0, 470, W, 54).fill(sea_far)]
    for x, y in ((90, 590), (520, 560), (900, 600), (1380, 640), (300, 700), (1130, 720), (700, 760), (1480, 770), (120, 790)):
        parts.append(stroke("M %d %d q 28 -16 56 0 q 28 16 56 0" % (x, y), WHITE, 7, opacity=0.75))

    # Sailboat on the horizon (right).
    parts += [poly([(1176, 430), (1176, 546), (1112, 546)], WHITE), poly([(1188, 456), (1188, 546), (1240, 546)], SUNSHINE),
              stroke("M 1182 424 L 1182 556", WOOD_DARK, 6, cap="butt"),
              poly([(1108, 556), (1252, 556), (1228, 590), (1132, 590)], BUBBLEGUM)]

    # Shoreline: foam, wet sand, dry sand.
    def shore(offset):
        return "M 0 %d Q 200 %d 400 %d T 800 %d T 1200 %d T 1600 %d L 1600 1200 L 0 1200 Z" % (
            858 + offset, 832 + offset, 854 + offset, 848 + offset, 856 + offset, 846 + offset)
    parts += [shape(shore(-18), WHITE), shape(shore(0), wet), shape(shore(26), sand)]

    # Striped beach towel where the friend stands.
    tl, tr, br, bl = (536, 956), (1064, 956), (1146, 1104), (454, 1104)
    parts.append(poly([tl, tr, br, bl], "#FFFBF4"))
    rows = 7
    for j in range(0, rows, 2):
        a, b = j / rows, (j + 1) / rows
        parts.append(poly([mix(tl, bl, a), mix(tr, br, a), mix(tr, br, b), mix(tl, bl, b)], "#BBA6EE" if j in (0, 6) else LAVENDER))

    # Striped umbrella (left), leaning in a little.
    panels = ["<g transform=\"rotate(5 350 950)\">", Rect(342, 260, 16, 696, 8).fill(WOOD_LIGHT)]
    top, base_y, radius, count = (350, 214), 404, 166, 6
    xs = [350 - radius + i * 2 * radius / count for i in range(count + 1)]
    for i in range(count):
        x0, x1 = xs[i], xs[i + 1]
        d = "M %s %s Q %s %s %s %s Q %s %s %s %s Q %s %s %s %s Z" % (
            n(top[0]), n(top[1]), n(x0), n(top[1] + 12), n(x0), n(base_y),
            n((x0 + x1) / 2), n(base_y - 26), n(x1), n(base_y),
            n(x1), n(top[1] + 12), n(top[0]), n(top[1]))
        panels.append(shape(d, BUBBLEGUM if i % 2 == 0 else "#FFFBF4"))
    panels += [ellipse(350, 212, 14, 14, SUNSHINE), "</g>"]
    parts.append("\n".join(panels))

    # Bucket and spade under the umbrella.
    parts += [stroke("M 398 972 Q 440 900 482 972", BERRY, 8),
              poly([(390, 968), (490, 968), (476, 1056), (404, 1056)], SUNSHINE),
              Rect(382, 958, 116, 22, 11).fill(darker(SUNSHINE, 0.1)), star(440, 1018, 22, WHITE),
              stroke("M 250 1080 L 322 1046", MINT, 14), ellipse(232, 1090, 34, 22, darker(MINT, 0.12), rotate=-25),
              ellipse(330, 1042, 13, 13, darker(MINT, 0.12))]

    # Starfish and shells.
    parts += [star(170, 980, 46, "#FFA9C4", inner=0.5, rotate=-70), ellipse(170, 980, 9, 9, "#FFC9DA"),
              star(1404, 1130, 36, SUNSHINE, inner=0.5, rotate=-100), ellipse(1404, 1130, 7, 7, "#FFF0B8")]
    for x, y in ((560, 1150), (1010, 1160)):
        parts += [shape("M %d %d A 30 30 0 0 1 %d %d L %d %d Z" % (x - 30, y, x + 30, y, x, y + 16), "#FFD9C0"),
                  stroke("M %d %d L %d %d M %d %d L %d %d M %d %d L %d %d" % (
                      x, y + 12, x, y - 24, x, y + 12, x - 17, y - 16, x, y + 12, x + 17, y - 16), "#F3B998", 4)]

    # Beach ball (right).
    bx, by, br_ = 1150, 1000, 60
    parts += [ellipse(bx, by, br_, br_, WHITE),
              shape("M %d %d A %d %d 0 0 0 %d %d A 38 %d 0 0 1 %d %d Z" % (bx, by - br_, br_, br_, bx, by + br_, br_, bx, by - br_), BUBBLEGUM),
              shape("M %d %d A %d %d 0 0 1 %d %d A 38 %d 0 0 0 %d %d Z" % (bx, by - br_, br_, br_, bx, by + br_, br_, bx, by - br_), SKY),
              shape("M %d %d A 15 %d 0 0 1 %d %d A 15 %d 0 0 1 %d %d Z" % (bx, by - br_, br_, bx, by + br_, br_, bx, by - br_), SUNSHINE),
              ellipse(bx, by - br_ + 8, 9, 6, WHITE), ellipse(bx - 30, by - 26, 12, 8, WHITE, opacity=0.6, rotate=-35)]

    # Sandcastle (far right).
    castle_sand, castle_dark = "#EDC98A", "#D7AC68"
    parts += [stroke("M 1380 792 L 1380 716", WOOD_DARK, 6, cap="butt"), poly([(1383, 718), (1440, 736), (1383, 756)], BUBBLEGUM),
              Rect(1348, 790, 64, 130, 6).fill(castle_sand), Rect(1290, 880, 180, 110, 8).fill(castle_sand),
              Rect(1268, 836, 62, 154, 6).fill(castle_sand), Rect(1430, 836, 62, 154, 6).fill(castle_sand)]
    for x0, y0 in ((1268, 822), (1430, 822), (1348, 776)):
        parts += [Rect(x0 + dx, y0, 16, 22, 4).fill(castle_sand) for dx in (0, 23, 46)]
    parts += [shape("M 1356 990 L 1356 944 A 24 24 0 0 1 1404 944 L 1404 990 Z", castle_dark),
              Rect(1290, 868, 180, 10, 4).fill(castle_dark), ellipse(1299, 884, 10, 12, castle_dark), ellipse(1461, 884, 10, 12, castle_dark),
              Rect(1368, 826, 24, 30, 10).fill(castle_dark)]
    return parts


place("beach", "Beach", 50, beach())


# =======================================================================================
# Space
# =======================================================================================

def space():
    sky, glow = "#37316F", "#463E8A"
    ground, crater, crater_in = "#D6D0EB", "#C1B8DF", "#B3A9D6"
    parts = [Rect(0, 0, W, H).fill(sky)]
    # A soft band of starlight across the sky.
    parts.append(shape("M 0 520 C 520 470 1120 240 1600 60 L 1600 320 C 1180 500 620 700 0 760 Z", glow, opacity=0.55))

    # Stars: a fixed scatter of dots, plus a few bigger twinkles kept away from the middle.
    seed = 12345
    for _ in range(90):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = 20 + seed % 1560
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = 20 + seed % 800
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        r = 2.5 + (seed % 30) / 10.0
        parts.append(ellipse(x, y, r, r, WHITE, opacity=0.55 + (seed % 4) * 0.1))
    for x, y, r, color in ((150, 130, 18, SUNSHINE), (640, 90, 14, WHITE), (1040, 190, 12, SUNSHINE), (1500, 420, 18, SUNSHINE),
                           (90, 720, 14, WHITE), (560, 520, 11, SUNSHINE), (1340, 110, 13, WHITE), (250, 500, 12, WHITE),
                           (1440, 700, 12, WHITE), (870, 60, 10, SUNSHINE)):
        parts.append(star(x, y, r, color))

    # Shooting star along the top.
    parts += [poly([(820, 196), (1010, 104), (1002, 92)], WHITE, opacity=0.45), star(1010, 96, 24, SUNSHINE)]

    # Ringed planet (left).
    px, py, pr, tilt = 404, 290, 94, -16
    ring = '<ellipse cx="%d" cy="%d" rx="166" ry="44" fill="none" stroke="%s" stroke-width="16" transform="rotate(%d %d %d)"/>'
    a = math.radians(tilt)
    lx, ly = px - 166 * math.cos(a), py - 166 * math.sin(a)
    rx_, ry_ = px + 166 * math.cos(a), py + 166 * math.sin(a)
    parts += [ring % (px, py, "#E9B6F0", tilt, px, py),
              ellipse(px, py, pr, pr, "#FFC4A8"),
              shape(circle_band(px, py, pr, py - 52, py - 26), "#FFAFA0"),
              shape(circle_band(px, py, pr, py + 6, py + 40), "#FFAFA0"),
              shape(circle_band(px, py, pr, py + 62, py + 78), "#FFD9C4"),
              ellipse(px - 34, py - 44, 22, 13, WHITE, opacity=0.5, rotate=-30),
              '<path d="M %s %s A 166 44 %d 0 0 %s %s" fill="none" stroke="#F5CBF8" stroke-width="16" stroke-linecap="round"/>' % (
                  n(lx), n(ly), tilt, n(rx_), n(ry_))]

    # Mint planet (right), a little moon and a tiny far planet.
    parts += [ellipse(1186, 330, 68, 68, MINT), shape(circle_band(1186, 330, 68, 344, 372), "#8AD9BC"),
              ellipse(1160, 300, 16, 12, "#8AD9BC"), ellipse(1214, 316, 10, 8, "#8AD9BC"),
              ellipse(1164, 296, 12, 7, WHITE, opacity=0.5, rotate=-30),
              ellipse(1450, 190, 42, 42, LAVENDER), ellipse(1438, 178, 10, 8, darker(LAVENDER, 0.08)),
              ellipse(1464, 204, 7, 6, darker(LAVENDER, 0.08)),
              ellipse(140, 420, 30, 30, BUBBLEGUM), shape(circle_band(140, 420, 30, 424, 436), "#FFB5CB")]

    # Moon surface.
    parts.append(shape("M 0 884 Q 800 800 1600 884 L 1600 1200 L 0 1200 Z", ground))
    parts.append(stroke("M 0 884 Q 800 800 1600 884", "#ECE8F8", 12, cap="butt"))
    for x, y, w, h in ((230, 980, 96, 26), (1390, 970, 112, 30), (470, 1140, 76, 20), (1160, 1150, 88, 22),
                       (1530, 1120, 60, 16), (80, 1120, 70, 18), (330, 920, 44, 11), (1260, 910, 40, 10)):
        parts += [ellipse(x, y, w, h, crater), ellipse(x, y + h * 0.22, w * 0.8, h * 0.66, crater_in)]
    # Landing spot where the friend stands.
    parts += [ellipse(800, 1020, 430, 104, "#C9C0E6"), ellipse(800, 1020, 396, 88, "#E9E5F7"), ellipse(800, 1020, 300, 60, "#F5F2FC")]

    # Flag (left).
    parts += [stroke("M 470 930 L 470 742", WHITE, 9), poly([(475, 748), (562, 770), (475, 806)], BUBBLEGUM),
              star(505, 774, 13, WHITE), ellipse(470, 932, 26, 8, crater)]

    # Rocket standing on the surface (right).
    rx0 = 1164
    body = "M %d 596 C %d 660 %d 790 %d 874 L %d 874 C %d 790 %d 660 %d 596 Z" % (
        rx0, rx0 + 74, rx0 + 70, rx0 + 50, rx0 - 50, rx0 - 70, rx0 - 74, rx0)
    nose = "M %d 596 C %d 624 %d 656 %d 694 L %d 694 C %d 656 %d 624 %d 596 Z" % (
        rx0, rx0 + 30, rx0 + 50, rx0 + 59, rx0 - 59, rx0 - 50, rx0 - 30, rx0)
    parts += [ellipse(rx0, 926, 120, 20, crater),
              poly([(rx0 - 52, 800), (rx0 - 112, 926), (rx0 - 40, 880)], BUBBLEGUM),
              poly([(rx0 + 52, 800), (rx0 + 112, 926), (rx0 + 40, 880)], BUBBLEGUM),
              shape(body, "#F6F3FF"), shape(nose, BUBBLEGUM),
              Rect(rx0 - 53, 846, 106, 28, 8).fill(LAVENDER),
              ellipse(rx0, 762, 38, 38, "#9D8FDD"), ellipse(rx0, 762, 27, 27, SKY),
              ellipse(rx0 - 9, 753, 8, 6, WHITE, opacity=0.8, rotate=-30),
              poly([(rx0 - 14, 850), (rx0 + 14, 850), (rx0 + 20, 926), (rx0 - 20, 926)], BERRY)]
    return parts


place("space", "Space", 60, space())
