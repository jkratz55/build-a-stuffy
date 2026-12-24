"""The first item for each slot, drawn in M0 to prove the rig (SPEC §9.2, WP-03)."""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)


# --- top: rainbow tee ------------------------------------------------------------------

def rainbow_tee():
    fabric = "#FFFBF4"
    # Sleeves first so the body of the shirt overlaps them and hides the inner cuff ends.
    parts = []
    for side in SIDES:
        parts += [blob(rig.sleeve(side, 0.46), fabric, "#DCC9B2"), cuff(side, 0.42, BUBBLEGUM, 20)]
    parts.append(blob([rig.torso_cover(1020)], fabric, "#DCC9B2"))
    # Rainbow across the chest, with a little cloud at each end.
    cx, cy = 500, 930
    for radius, color in ((92, BUBBLEGUM), (74, SUNSHINE), (56, MINT), (38, LAVENDER)):
        parts.append(stroke("M %s %s A %s %s 0 0 1 %s %s" % (n(cx - radius), cy, radius, radius, n(cx + radius), cy),
                            color, 17, cap="butt"))
    for side in SIDES:
        x = cx + side * 66
        parts += [ellipse(x - 20, cy + 6, 22, 20, SKY), ellipse(x + 18, cy + 6, 24, 22, SKY),
                  ellipse(x, cy - 8, 24, 22, SKY)]
    # Hem band.
    parts.append(stroke("M 300 1012 Q 500 1036 700 1012", BUBBLEGUM, 12, cap="butt"))
    return parts


wearable("rainbow-tee", "Rainbow Tee", "top", 500, rainbow_tee())


# --- bottom: leggings ------------------------------------------------------------------

def leggings():
    fabric = LAVENDER
    shapes = [rig.pelvis(985)]
    for side in SIDES:
        shapes += rig.trouser_leg(side, 0.84)
    parts = [blob(shapes, fabric)]
    parts.append(stroke("M 284 993 L 716 993", lighter(fabric, 0.08), 16, cap="butt"))
    parts += [cuff(side, 0.79, lighter(fabric, 0.08), 18, rig.leg_point, rig.LEG_WIDTH) for side in SIDES]
    for x, y, r in ((372, 1070, 15), (452, 1128, 11), (392, 1215, 13), (628, 1070, 15), (548, 1128, 11),
                    (608, 1215, 13), (500, 1048, 12), (330, 1140, 10), (670, 1140, 10)):
        parts.append(star(x, y, r, WHITE))
    return parts


wearable("leggings", "Star Leggings", "bottom", 500, leggings())


# --- fullBody: sundress ----------------------------------------------------------------

def sundress():
    fabric = SUNSHINE
    waist_y, hem_y, hem_half = 965, 1215, 272
    lx, ly = rig.torso_point(waist_y, LEFT)
    rx_, ry_ = rig.torso_point(waist_y, RIGHT)
    grown_rx, grown_ry = rig.TORSO["rx"] + FIT, rig.TORSO["ry"] + FIT
    d = "M %s %s L %s %s A %s %s 0 1 1 %s %s L %s %s Q 500 %s %s %s Z" % (
        n(500 - hem_half), hem_y, n(lx), n(ly), n(grown_rx), n(grown_ry), n(rx_), n(ry_),
        n(500 + hem_half), hem_y, hem_y + 52, n(500 - hem_half), hem_y)
    parts = [blob([Path(d)], fabric)]
    # Polka dots, kept well inside the silhouette.
    for x, y in ((420, 800), (580, 800), (500, 868), (350, 900), (650, 900), (430, 1060), (570, 1060),
                 (330, 1100), (670, 1100), (500, 1130), (390, 1170), (610, 1170), (290, 1180), (710, 1180)):
        parts.append(ellipse(x, y, 15, 15, WHITE))
    # Scalloped white trim along the hem.
    parts.append(stroke("M %s %s Q 500 %s %s %s" % (n(500 - hem_half + 14), hem_y - 20, hem_y + 30,
                                                     n(500 + hem_half - 14), hem_y - 20), WHITE, 11))
    # Ribbon belt with a bow.
    parts.append(stroke("M %s %s Q 500 %s %s %s" % (n(lx + 4), waist_y, waist_y + 34, n(rx_ - 4), waist_y),
                        BERRY, 20, cap="butt"))
    bow_y = waist_y + 18
    parts += [
        shape("M 500 %s L 446 %s L 446 %s Z" % (bow_y, bow_y - 30, bow_y + 30), BERRY),
        shape("M 500 %s L 554 %s L 554 %s Z" % (bow_y, bow_y - 30, bow_y + 30), BERRY),
        ellipse(500, bow_y, 15, 15, darker(BERRY, 0.08)),
    ]
    return parts


wearable("sundress", "Sundress", "fullBody", 500, sundress())


# --- feet: sneakers --------------------------------------------------------------------

def sneakers():
    fabric = BUBBLEGUM
    parts = []
    for side in SIDES:
        cx, cy = mx(rig.FOOT["cx"], side), rig.FOOT["cy"]
        rx_, ry_ = rig.FOOT["rx"] + FIT, rig.FOOT["ry"] + FIT
        parts += [
            blob([rig.foot_cover(side)], fabric),
            ellipse(cx, cy + 20, 84, 44, WHITE),                       # rubber toe cap
            lune(cx, cy, rx_, ry_, 12, 168, WHITE, flatness=1.45),     # sole
            stroke("M %s %s L %s %s" % (n(cx - 30), cy - 34, n(cx + 30), cy - 34), WHITE, 8),
            stroke("M %s %s L %s %s" % (n(cx - 24), cy - 52, n(cx + 24), cy - 52), WHITE, 8),
        ]
    return parts


wearable("sneakers", "Sneakers", "feet", 500, sneakers(), crop=[250, 1110, 500, 500])


# --- head: baseball cap ----------------------------------------------------------------

def baseball_cap():
    fabric, brim = SKY, "#5FA9D6"
    crown = Path("M 326 312 C 326 196 398 168 500 168 C 602 168 674 196 674 312 Q 500 276 326 312 Z")
    parts = [
        blob([crown], fabric),
        stroke("M 500 172 Q 452 226 436 296", lighter(fabric, 0.1), 5),
        stroke("M 500 172 Q 548 226 564 296", lighter(fabric, 0.1), 5),
        blob([Path("M 338 306 Q 500 262 662 306 Q 648 372 500 372 Q 352 372 338 306 Z")], brim),
        ellipse(500, 170, 18, 11, brim),
        star(500, 240, 30, WHITE),
    ]
    return parts


wearable("baseball-cap", "Baseball Cap", "head", 500, baseball_cap(), crop=[300, 70, 400, 400])


# --- face: round glasses ---------------------------------------------------------------

def round_glasses():
    frame = BERRY
    parts = []
    for side in SIDES:
        x = mx(rig.EYE[0], side)
        parts += [
            stroke("M %s 458 L %s 436" % (n(x - side * -56), n(mx(238, side))), frame, 10),
            ellipse(x, rig.EYE[1], 56, 56, WHITE, opacity=0.28),
            '<circle cx="%s" cy="%s" r="56" fill="none" stroke="%s" stroke-width="12"/>' % (n(x), rig.EYE[1], frame),
            stroke("M %s 430 Q %s 420 %s 428" % (n(x - 34), n(x - 22), n(x - 10)), WHITE, 6, opacity=0.8),
        ]
    parts.append(stroke("M 458 456 Q 500 432 542 456", frame, 10))
    return parts


wearable("round-glasses", "Round Glasses", "face", 500, round_glasses(), crop=[220, 190, 560, 560])


# --- neck: bandana ---------------------------------------------------------------------

def bandana():
    fabric = MINT
    parts = [
        blob([Path("M 366 694 Q 500 748 634 694 Q 596 806 500 886 Q 404 806 366 694 Z")], fabric),
        stroke("M 392 742 Q 500 790 608 742", lighter(fabric, 0.09), 9),
    ]
    for x, y in ((452, 792), (548, 792), (500, 838), (500, 776)):
        parts.append(ellipse(x, y, 9, 9, WHITE))
    return parts


wearable("bandana", "Bandana", "neck", 500, bandana(), crop=[330, 620, 340, 340])


# --- back: backpack (two layers: the pack behind, the straps in front) -------------------

def backpack_pack():
    fabric = LAVENDER
    return [
        blob([Rect(228, 640, 544, 460, 90)], fabric),
        blob([Rect(196, 880, 80, 170, 34), Rect(724, 880, 80, 170, 34)], darker(fabric, 0.06)),
    ]


def backpack_straps():
    strap = darker(LAVENDER, 0.1)
    parts = []
    for side in SIDES:
        parts += [
            blob([Capsule(mx(410, side), 706, mx(362, side), 936, 36)], strap),
            blob([Rect(mx(376, side) - 24, 846, 48, 30, 8)], SUNSHINE),
        ]
    return parts


wearable("backpack", "Backpack", "back", 500, crop=[170, 540, 660, 660],
         layers=[("pack", backpack_pack(), None), ("straps", backpack_straps(), "neck")])


# --- heldLeft: purse -------------------------------------------------------------------

def purse():
    fabric = BERRY
    px, py = rig.PAW
    return [
        stroke("M %s %s C %s %s %s %s %s %s" % (px - 42, py + 78, px - 56, py - 32, px + 56, py - 32, px + 42, py + 78),
               darker(fabric), 22),
        stroke("M %s %s C %s %s %s %s %s %s" % (px - 42, py + 78, px - 56, py - 32, px + 56, py - 32, px + 42, py + 78),
               SUNSHINE, 10),
        blob([Rect(px - 72, py + 62, 144, 112, 30)], fabric),
        shape("M %s %s Q %s %s %s %s L %s %s Q %s %s %s %s Z" % (
            px - 72, py + 86, px, py + 150, px + 72, py + 86, px + 72, py + 80, px, py + 52, px - 72, py + 80),
            lighter(fabric, 0.1)),
        ellipse(px, py + 122, 13, 13, SUNSHINE),
        ellipse(px, py + 122, 6, 6, darker(SUNSHINE, 0.2)),
    ]


wearable("purse", "Purse", "heldLeft", 500, purse(), crop=[85, 950, 260, 260])


# --- heldRight: lollipop ---------------------------------------------------------------

def lollipop():
    px, py = mx(rig.PAW[0], RIGHT), rig.PAW[1]
    cx, cy, r = px + 28, py - 168, 66
    # Archimedean spiral for the swirl.
    points = []
    for i in range(0, 61):
        t = i / 60
        angle = t * 2.4 * 2 * math.pi
        radius = 6 + t * (r - 16)
        points.append("%s %s" % (n(cx + radius * math.cos(angle)), n(cy + radius * math.sin(angle))))
    return [
        blob([Capsule(px + 6, py + 44, cx - 4, cy + 40, 14)], "#FFFDF8", "#D9CDBE"),
        blob([Ellipse(cx, cy, r)], BUBBLEGUM),
        stroke("M " + " L ".join(points), WHITE, 11),
        ellipse(cx - 26, cy - 30, 13, 8, WHITE, opacity=0.7, rotate=-35),
    ]


wearable("lollipop", "Lollipop", "heldRight", 500, lollipop(), crop=[650, 760, 320, 320])
