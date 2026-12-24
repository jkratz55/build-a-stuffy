"""Places (SPEC §3.5): 1600 x 1200, important content inside the central 1000 x 1000."""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)


def workshop():
    wall, stripe, floor = "#FFF1DC", "#FFE8CB", WOOD_LIGHT
    parts = [Rect(0, 0, 1600, 1200).fill(wall)]
    parts += [Rect(x, 0, 50, 880).fill(stripe) for x in range(25, 1600, 100)]
    # Floor, skirting board and floorboards.
    parts += [Rect(0, 868, 1600, 332).fill(floor), Rect(0, 846, 1600, 30).fill(WOOD_DARK)]
    for y in (950, 1040, 1130):
        parts.append(stroke("M 0 %d L 1600 %d" % (y, y), darker(floor, 0.06), 4, cap="butt"))
    for x, y in ((180, 876), (520, 950), (980, 876), (1330, 950), (300, 1040), (760, 1040), (1180, 1040),
                 (120, 1130), (620, 1130), (1420, 1130)):
        parts.append(stroke("M %d %d L %d %d" % (x, y, x, min(1200, y + (74 if y == 876 else 90))), darker(floor, 0.06), 4, cap="butt"))
    # Round rug where the friend stands.
    parts += [ellipse(800, 1020, 430, 104, darker(BUBBLEGUM, 0.04)), ellipse(800, 1020, 396, 88, "#FFB5CB"),
              ellipse(800, 1020, 300, 60, "#FFC9D9")]

    def shelf(x, y, width):
        out = [Rect(x, y, width, 26, 8).fill(WOOD_DARK), Rect(x, y, width, 12, 6).fill(WOOD_LIGHT)]
        out += [shape("M %d %d L %d %d L %d %d Z" % (bx, y + 26, bx + 34, y + 26, bx, y + 70), WOOD_DARK)
                for bx in (x + 30, x + width - 64)]
        return out

    def yarn(cx, base_y, r, color):
        line = darker(color, 0.12)
        return [ellipse(cx, base_y - r, r, r, color),
                stroke("M %d %d Q %d %d %d %d" % (cx - r + 8, base_y - r - 8, cx, base_y - 2 * r + 6, cx + r - 8, base_y - r - 8), line, 5),
                stroke("M %d %d Q %d %d %d %d" % (cx - r + 6, base_y - r + 12, cx, base_y - r - 14, cx + r - 6, base_y - r + 12), line, 5),
                stroke("M %d %d Q %d %d %d %d" % (cx - r + 16, base_y - r + 30, cx, base_y - r + 6, cx + r - 16, base_y - r + 30), line, 5)]

    def gift(x, base_y, w, h, color, ribbon):
        return [Rect(x, base_y - h, w, h, 10).fill(color), Rect(x + w / 2 - 9, base_y - h, 18, h).fill(ribbon),
                Rect(x, base_y - h / 2 - 8, w, 16).fill(ribbon),
                ellipse(x + w / 2 - 16, base_y - h - 8, 18, 12, ribbon, rotate=-25),
                ellipse(x + w / 2 + 16, base_y - h - 8, 18, 12, ribbon, rotate=25)]

    def spool(cx, base_y, color):
        return [Rect(cx - 30, base_y - 86, 60, 86, 6).fill(color), Rect(cx - 40, base_y - 14, 80, 14, 5).fill(WOOD_DARK),
                Rect(cx - 40, base_y - 96, 80, 14, 5).fill(WOOD_DARK)]

    def jar(cx, base_y, color):
        return [Rect(cx - 44, base_y - 110, 88, 110, 22).fill("#EAF6FB"), Rect(cx - 34, base_y - 126, 68, 22, 8).fill(color),
                star(cx - 12, base_y - 40, 18, SUNSHINE), star(cx + 14, base_y - 70, 14, BUBBLEGUM),
                star(cx + 12, base_y - 26, 12, LAVENDER)]

    for x in (150, 1070):
        parts += shelf(x, 330, 380) + shelf(x, 600, 380)
    parts += yarn(230, 330, 46, BUBBLEGUM) + yarn(322, 330, 34, MINT) + gift(390, 330, 110, 90, LAVENDER, SUNSHINE)
    parts += spool(210, 600, SKY) + spool(300, 600, BUBBLEGUM) + jar(430, 600, BERRY)
    parts += gift(1110, 330, 120, 100, MINT, BUBBLEGUM) + jar(1310, 330, LAVENDER) + yarn(1400, 330, 40, SUNSHINE)
    parts += yarn(1150, 600, 44, LAVENDER) + spool(1260, 600, MINT) + gift(1330, 600, 100, 80, SUNSHINE, BERRY)

    # Bunting across the top.
    def sag(t):
        return 40 + 110 * 4 * t * (1 - t)

    parts.append(stroke("M 0 40 Q 800 260 1600 40", WOOD_DARK, 6, cap="butt"))
    colors = (BUBBLEGUM, SUNSHINE, MINT, SKY, LAVENDER)
    for i in range(15):
        t0, t1 = (i + 0.12) / 15, (i + 0.88) / 15
        x0, x1 = 1600 * t0, 1600 * t1
        y0, y1 = sag(t0), sag(t1)
        parts.append(shape("M %s %s L %s %s L %s %s Z" % (n(x0), n(y0), n(x1), n(y1), n((x0 + x1) / 2), n((y0 + y1) / 2 + 92)),
                           colors[i % len(colors)]))
    return parts


place("workshop", "Workshop", 10, workshop())
