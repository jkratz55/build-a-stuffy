"""The friends who are not bears (SPEC §3.1): Bunny, Kitty, Puppy, Unicorn, Fox, Koala, Dino.

Every one of them is the shared body (plush.standard_body) and the shared head ellipse
(rig.head) with the shared eyes, cheeks and smile. What makes each animal itself is colour,
markings, ears, nose, tail and extras, so every hat, pair of glasses and outfit fits them all.

Layers: tails, the unicorn's mane and the dino's tail spikes go in `back`; ears at the sides
of the head go in `head`; only the bunny's upright ears and the unicorn's horn go in `front`,
where they show over hats.
"""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, shape, star, stitch, stroke)
from svgkit import OUTLINE, arc_path, on_ellipse
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)

HEAD, TORSO = rig.HEAD, rig.TORSO


# --- small helpers ---------------------------------------------------------------------

def pt(point):
    return "%s %s" % (n(point[0]), n(point[1]))


def mirrored(d):
    """Path data flipped left-to-right about the artboard's centre line. Understands the
    absolute commands M L C Q A Z with space-separated numbers, which is all this module writes.
    """
    out, command, index = [], None, 0
    for token in d.split():
        if token.isalpha():
            command, index = token, 0
            out.append(token)
            continue
        value = float(token)
        if command == "A":
            slot = index % 7
            if slot == 2:
                value = -value if value else 0
            elif slot == 4:
                value = 1 - value
            elif slot == 5:
                value = rig.WIDTH - value
        elif index % 2 == 0:
            value = rig.WIDTH - value
        out.append(n(value))
        index += 1
    return " ".join(out)


def on_side(d, side):
    """Path data written for the screen-left side, mirrored when `side` is RIGHT."""
    return d if side == LEFT else mirrored(d)


def turn(point, angle, about):
    """`point` rotated clockwise on screen by `angle` degrees about `about`."""
    a = math.radians(angle)
    dx, dy = point[0] - about[0], point[1] - about[1]
    return (about[0] + dx * math.cos(a) - dy * math.sin(a), about[1] + dx * math.sin(a) + dy * math.cos(a))


def head_point(angle, grow=0):
    return on_ellipse(HEAD["cx"], HEAD["cy"], HEAD["rx"] + grow, HEAD["ry"] + grow, angle)


def head_ball(fur):
    """The shared head ellipse with its one flat shadow."""
    return [
        blob([rig.head()], fur.base, fur.line),
        lune(HEAD["cx"], HEAD["cy"], HEAD["rx"], HEAD["ry"], 20, 160, fur.shade, flatness=1.22),
    ]


def muzzle(color, rx=104, ry=78, dy=6):
    return ellipse(rig.MUZZLE[0], rig.MUZZLE[1] + dy, rx, ry, color)


def button_nose(color, half=27, top=519, bottom=556):
    """A soft rounded-triangle nose centred on the rig's nose landmark."""
    x = rig.NOSE[0]
    return [
        shape("M %s %s Q %s %s %s %s Q %s %s %s %s Q %s %s %s %s Z" % (
            n(x - half), n(top + 4), n(x), n(top - 8), n(x + half), n(top + 4),
            n(x + half + 4), n(top + 22), n(x), n(bottom),
            n(x - half - 4), n(top + 22), n(x - half), n(top + 4)), color),
        ellipse(x - half * 0.36, top + 8, half * 0.3, half * 0.17, WHITE, opacity=0.55),
    ]


def pointed_ear(outer, inner, tip, soft=0.2):
    """Path data for a triangular ear behind the head: `outer` and `inner` are where its
    edges meet the head outline, `tip` is the point, rounded off by `soft`.
    """
    a, b = rig.lerp(tip, outer, soft), rig.lerp(tip, inner, soft)
    return "M %s L %s Q %s %s L %s L 440 420 Z" % (pt(outer), pt(a), pt(tip), pt(b), pt(inner))


def shrunk(points, scale, toward):
    return [rig.lerp(toward, p, scale) for p in points]


def ear_tip(outer, inner, tip, reach, soft=0.2):
    """The top of a pointed ear, `reach` units down each edge from the point, for a coloured tip."""
    a, b = rig.lerp(tip, outer, soft), rig.lerp(tip, inner, soft)
    po = rig.lerp(tip, outer, reach / math.hypot(outer[0] - tip[0], outer[1] - tip[1]))
    pi = rig.lerp(tip, inner, reach / math.hypot(inner[0] - tip[0], inner[1] - tip[1]))
    dip = rig.lerp(rig.lerp(po, pi, 0.5), rig.lerp(outer, inner, 0.5), 0.14)
    return "M %s L %s Q %s %s L %s Q %s %s Z" % (pt(po), pt(a), pt(tip), pt(b), pt(pi), pt(dip), pt(po))


def edge_wedge(ell, angle, half_span, depth, color):
    """A soft stripe growing inward from the edge of an ellipse (head or torso)."""
    p0 = on_ellipse(ell["cx"], ell["cy"], ell["rx"], ell["ry"], angle - half_span)
    p1 = on_ellipse(ell["cx"], ell["cy"], ell["rx"], ell["ry"], angle + half_span)
    apex = on_ellipse(ell["cx"], ell["cy"], ell["rx"] - depth, ell["ry"] - depth, angle)
    return shape("M %s A %s %s 0 0 1 %s Q %s %s Z" % (pt(p0), n(ell["rx"]), n(ell["ry"]), pt(p1), pt(apex), pt(p0)),
                 color)


def limb_wedge(point_fn, limb_width, side, t, span, depth, color):
    """A soft stripe growing inward from the outer edge of an arm or leg."""
    start, end = point_fn(side, 0), point_fn(side, 1)
    length = math.hypot(end[0] - start[0], end[1] - start[1])
    ux, uy = (end[0] - start[0]) / length, (end[1] - start[1]) / length
    nx, ny = uy, -ux
    if nx * side < 0:
        nx, ny = -nx, -ny
    half = limb_width / 2
    c, c0, c1 = point_fn(side, t), point_fn(side, t - span / 2), point_fn(side, t + span / 2)
    b0 = (c0[0] + nx * half, c0[1] + ny * half)
    b1 = (c1[0] + nx * half, c1[1] + ny * half)
    apex = (c[0] + nx * (half - depth), c[1] + ny * (half - depth))
    return shape("M %s L %s Q %s %s Z" % (pt(b0), pt(b1), pt(apex), pt(b0)), color)


def bezier(p0, p1, p2, p3, steps=20):
    points = []
    for i in range(steps + 1):
        t = i / steps
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        points.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
                       a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return points


def polyline(points):
    return "M " + " L ".join(pt(p) for p in points)


def tubes(strands):
    """Round-ended ropes of fur or hair with one shared outline. `strands` is a list of
    (points, width, fill, outline colour).
    """
    return ([stroke(polyline(p), line, width + 2 * OUTLINE) for p, width, _, line in strands] +
            [stroke(polyline(p), fill, width) for p, width, fill, _ in strands])


def tube_band(points, index, width, color, thickness=16):
    """A stripe across a tube at one of its points."""
    (x0, y0), (x1, y1) = points[index - 1], points[index + 1]
    length = math.hypot(x1 - x0, y1 - y0)
    nx, ny = (y1 - y0) / length, -(x1 - x0) / length
    x, y = points[index]
    half = width / 2
    return stroke("M %s L %s" % (pt((x - nx * half, y - ny * half)), pt((x + nx * half, y + ny * half))),
                  color, thickness, cap="butt")


def spike(cx, base_y, half, tall, lean=0):
    """A rounded triangular spike standing on a base centred at (cx, base_y), `tall` units
    high, tilted by `lean` degrees about the middle of its base.
    """
    about = (cx, base_y)
    left, right, tip = (turn(p, lean, about) for p in ((cx - half, base_y), (cx + half, base_y), (cx, base_y - tall)))
    a, b = rig.lerp(tip, left, 0.3), rig.lerp(tip, right, 0.3)
    return Path("M %s L %s Q %s %s L %s Z" % (pt(left), pt(a), pt(tip), pt(b), pt(right)))


# --- Bunny: soft grey and white, tall upright ears, cotton tail -------------------------

def bunny():
    fur = Fur("#D9D3CC", "#B9B0A6", WHITE, nose="#EE8FA6")
    pink, mouth = "#F7B6C2", "#8C7B70"

    # The ears stand on top of the head and show in front of hats. Each one is cut off
    # along the head's own outline, so on a bare head it joins the head with no seam.
    p0, p1 = head_point(226, OUTLINE), head_point(250, OUTLINE)
    ear = "M %s A %s %s 0 0 1 %s C 416 150 384 34 330 34 C 276 34 262 190 %s Z" % (
        pt(p0), n(HEAD["rx"] + OUTLINE), n(HEAD["ry"] + OUTLINE), pt(p1), pt(p0))
    ears = []
    for side in SIDES:
        ears += [
            blob([Path(on_side(ear, side))], fur.base, fur.line),
            ellipse(mx(337, side), 150, 30, 92, pink, rotate=5 * side),
        ]

    head = head_ball(fur) + [muzzle(WHITE, 98, 72)] + eyes_and_cheeks() + button_nose(fur.nose, 22, 521, 552)
    head.append(smile(mouth))

    puff = [Ellipse(726, 1128, 44)]
    for step in range(8):
        x, y = on_ellipse(726, 1128, 38, 38, step * 45 + 10)
        puff.append(Ellipse(x, y, 21))
    tail = blob(puff, WHITE, fur.line)
    animal("bunny-clover", "Bunny", 60, body=standard_body(fur), head=head, back=[tail], front=ears)


bunny()


# --- Kitty: orange tabby, pointed ears, whiskers, curled tail --------------------------

def kitty():
    fur = Fur("#F4A64A", "#D9812A", "#FFF1DC", nose="#F08C8C")
    stripe, mouth, pink = fur.shade, "#8F4E1C", "#FFC4B6"

    outer, inner, tip = head_point(203), head_point(245), (256, 176)
    core = rig.lerp(rig.lerp(outer, inner, 0.5), tip, 0.3)
    head = []
    for side in SIDES:
        head += [
            blob([Path(on_side(pointed_ear(outer, inner, tip), side))], fur.base, fur.line),
            shape(on_side(pointed_ear(*shrunk((outer, inner, tip), 0.6, core)), side), pink),
        ]
    head += head_ball(fur)
    # Tabby stripes: three on the forehead, two on each side of the face.
    head += [edge_wedge(HEAD, 270, 4.5, 150, stripe),
             edge_wedge(HEAD, 255, 4, 110, stripe), edge_wedge(HEAD, 285, 4, 110, stripe)]
    for angle in (171, 188):
        head += [edge_wedge(HEAD, angle, 4, 100, stripe), edge_wedge(HEAD, 540 - angle, 4, 100, stripe)]
    head.append(muzzle(fur.light, 94, 68))
    for side in SIDES:
        for x0, y0, x1, y1 in ((412, 556, 318, 540), (410, 574, 310, 580), (414, 592, 322, 618)):
            head.append(stroke("M %s %s L %s %s" % (n(mx(x0, side)), y0, n(mx(x1, side)), y1), "#FFF8EC", 5))
    head += eyes_and_cheeks() + button_nose(fur.nose, 21, 522, 552)
    head.append(smile(mouth))

    body = standard_body(fur)
    for side in SIDES:
        body += [limb_wedge(rig.arm_point, rig.ARM_WIDTH, side, t, 0.11, 104, stripe) for t in (0.62, 0.8)]
        body += [limb_wedge(rig.leg_point, rig.LEG_WIDTH, side, t, 0.13, 120, stripe) for t in (0.5, 0.74)]
    for angle in (163, 180):
        body += [edge_wedge(TORSO, angle, 3.6, 96, stripe), edge_wedge(TORSO, 540 - angle, 3.6, 96, stripe)]

    # A long tail that comes out behind the hip, rises beside the arm and curls over.
    width = 46
    path = (bezier((640, 1172), (770, 1246), (908, 1200), (914, 1060))
            + bezier((914, 1060), (918, 960), (916, 868), (872, 862), 14)[1:]
            + bezier((872, 862), (838, 858), (824, 896), (842, 922), 8)[1:])
    tail = tubes([(path, width, fur.base, fur.line)])
    tail += [tube_band(path, index, width, stripe) for index in (12, 16, 20, 25, 30)]
    animal("kitty-marble", "Kitty", 70, body=body, head=head, back=tail)


kitty()


# --- Puppy: cream with a brown eye patch and floppy brown ears -------------------------

def puppy():
    brown = "#A9714B"
    fur = Fur("#F2E2C4", "#D9C29A", "#FFF9EE", nose=COCOA)
    spot = Fur(brown, "#8C5A39", "#C99672")

    # Floppy ears that hang beside the face, over the edge of the head.
    flap = ("M 330 262 C 246 236 158 318 146 470 C 138 574 172 652 222 650 "
            "C 266 648 286 588 280 518 C 274 432 300 352 356 300 Z")
    fold = "M 168 500 C 166 580 190 630 222 630 C 250 628 266 584 262 530 C 236 566 196 560 168 500 Z"
    head = head_ball(fur)
    for side in SIDES:
        head += [blob([Path(on_side(flap, side))], spot.base, spot.line), shape(on_side(fold, side), spot.shade)]
    head.append(ellipse(602, 452, 76, 86, brown, rotate=-12))      # the patch over one eye
    head.append(muzzle(fur.light, 108, 84))
    head += eyes_and_cheeks() + button_nose(fur.nose, 31, 516, 560)
    head.append(smile(fur.nose))

    body = standard_body(fur)
    body.append(ellipse(392, 1046, 44, 52, brown, rotate=-18))     # one spot on the side

    # A short tail with a brown tip, curving up as if mid-wag.
    wag = bezier((664, 1158), (730, 1164), (792, 1150), (812, 1102), 16)
    tail = tubes([(wag, 46, fur.base, fur.line)]) + [stroke(polyline(wag[11:]), brown, 46)]
    animal("puppy-patch", "Puppy", 80, body=body, head=head, back=tail)


puppy()


# --- Unicorn: white, pastel rainbow mane and tail, golden horn -------------------------

MANE = ("#FF9EC4", "#FFD76A", "#9ED8F5", "#C9B6F2")


def unicorn():
    lilac = "#E6E0F5"
    fur = Fur(WHITE, lilac, "#F7F3FD", line="#B3A2DC", nose="#B79FDD")
    fur.light_line = "#CFC2EC"
    hooves = Fur(fur.base, fur.shade, "#FFCDE1", line=fur.line)
    mane_line = "#A78AD6"

    # The mane sweeps out from behind the top of the head and down one side.
    band = 32
    strands = []
    for i, color in enumerate(MANE):
        points = []
        for step in range(0, 61):
            angle = 276 + (414 - 9 * i - 276) * step / 60
            ramp = min(1.0, (angle - 276) / 58)
            ramp = ramp * ramp * (3 - 2 * ramp)
            points.append(head_point(angle, -46 + ramp * (64 + i * band)))
        strands.append((points, band + 4, color, mane_line))
    back = tubes(strands)
    # The tail: four locks fanning out behind the hip.
    locks = []
    for (ex, ey), (qx, qy), color in zip(((836, 1066), (856, 1116), (846, 1166), (812, 1206)),
                                         ((760, 1040), (780, 1096), (770, 1150), (740, 1190)), MANE):
        locks.append((bezier((650, 1126), (700, 1118), (qx, qy), (ex, ey), 12), 38, color, mane_line))
    back += tubes(locks)

    outer, inner, tip = head_point(222), head_point(245), (306, 148)
    core = rig.lerp(rig.lerp(outer, inner, 0.5), tip, 0.34)
    head = []
    for side in SIDES:
        head += [
            blob([Path(on_side(pointed_ear(outer, inner, tip, 0.16), side))], fur.base, fur.line),
            shape(on_side(pointed_ear(*shrunk((outer, inner, tip), 0.52, core), soft=0.16), side), "#FFCDE1"),
        ]
    head += head_ball(fur)
    # A forelock under the horn, swept to the same side as the mane: three parallel locks,
    # short enough to tuck under a hat.
    spine = bezier((500, 300), (548, 268), (600, 282), (610, 340), 16)
    locks = []
    for i, color in enumerate(MANE[:3]):
        offset = 30 - 30 * i
        points = []
        for index in range(1, len(spine) - 1 - 2 * i):
            (x0, y0), (x1, y1) = spine[index - 1], spine[index + 1]
            length = math.hypot(x1 - x0, y1 - y0)
            points.append((spine[index][0] + (y1 - y0) / length * offset, spine[index][1] - (x1 - x0) / length * offset))
        locks.append((points, 34, color, mane_line))
    head += tubes(locks)
    head.append(muzzle("#EFE8FA", 112, 80))
    head += eyes_and_cheeks()
    head += [ellipse(mx(470, side), 540, 7, 10, fur.nose) for side in SIDES]
    head.append(smile("#9A7FC0"))

    # The horn shows in front of hats.
    gold, groove = "#F5C84B", "#E2A92B"

    def half_width(y):
        return 7 + 37 * (y - 58) / (278 - 58)

    horn = [blob([Path("M 456 278 L 493 60 Q 500 46 507 60 L 544 278 Q 500 298 456 278 Z")], gold)]
    for y in (252, 206, 160, 114):
        horn.append(stroke("M %s %s L %s %s" % (n(500 - half_width(y) + 1), y, n(500 + half_width(y - 24) - 1), y - 24),
                           groove, 9, cap="butt"))
    horn.append(stroke("M 484 250 L 495 120", "#FFE9A6", 7, opacity=0.9))

    animal("unicorn-star", "Unicorn", 90,
           body=standard_body(fur, arm_fur=hooves, leg_fur=hooves), head=head, back=back, front=horn)


unicorn()


# --- Fox: orange, white cheeks and tail tip, dark-brown paws ---------------------------

def fox():
    fur = Fur("#EE7B30", "#C95E1C", WHITE, nose="#4A3228")
    dark = Fur("#4A3228", "#38241C", "#8A6452")

    outer, inner, tip = head_point(200), head_point(245), (232, 118)
    core = rig.lerp(rig.lerp(outer, inner, 0.5), tip, 0.26)
    head = []
    for side in SIDES:
        head += [
            blob([Path(on_side(pointed_ear(outer, inner, tip), side))], fur.base, fur.line),
            shape(on_side(pointed_ear(*shrunk((outer, inner, tip), 0.56, core)), side), "#FFF3E4"),
            shape(on_side(ear_tip(outer, inner, tip, 92), side), dark.base),
        ]
    head += head_ball(fur)
    # White cheeks: the whole lower face, rising to a tuft at each side, with the orange
    # snout coming down between them to the nose.
    head += [
        shape(arc_path(HEAD["cx"], HEAD["cy"], HEAD["rx"], HEAD["ry"], 2, 178,
                       close_with="Q 372 506 500 540 Q 628 506 %s" % pt(head_point(2))), WHITE),
        lune(HEAD["cx"], HEAD["cy"], HEAD["rx"], HEAD["ry"], 20, 160, "#EFE0D4", flatness=1.22),
    ]
    head += eyes_and_cheeks() + button_nose(fur.nose, 25, 519, 556)
    head.append(smile(fur.nose))

    body = standard_body(fur)
    # Dark socks, drawn exactly over the ends of the limbs.
    for side in SIDES:
        a, paw = rig.arm_point(side, 0.87), rig.arm_point(side, 1)
        body.append(blob([Stick(a[0], a[1], paw[0], paw[1], rig.ARM_WIDTH), Ellipse(paw[0], paw[1], rig.ARM_WIDTH / 2)],
                         dark.base, dark.line))
        body.append(ellipse(paw[0], paw[1] + 14, 30, 26, dark.light))
    socks = []
    for side in SIDES:
        a, ankle = rig.leg_point(side, 0.78), rig.leg_point(side, 1)
        socks += [Stick(a[0], a[1], ankle[0], ankle[1], rig.LEG_WIDTH), rig.foot(side)]
    body.append(blob(socks, dark.base, dark.line))
    body += [ellipse(mx(rig.FOOT["cx"], side), rig.FOOT["cy"] + 6, 66, 36, dark.light) for side in SIDES]

    # A bushy tail with a white tip.
    cx, cy, rx, ry, lean = 800, 1128, 122, 62, -25
    p0, mid, p1 = (turn(p, lean, (cx, cy)) for p in (on_ellipse(cx, cy, rx, ry, -66), (cx + 34, cy),
                                                     on_ellipse(cx, cy, rx, ry, 66)))
    c0, c1 = turn((cx + 30, cy - 40), lean, (cx, cy)), turn((cx + 30, cy + 40), lean, (cx, cy))
    tail = [
        blob([Ellipse(cx, cy, rx, ry, rotate=lean)], fur.base, fur.line),
        shape("M %s A %s %s %s 0 1 %s Q %s %s Q %s %s Z" % (
            pt(p0), n(rx), n(ry), n(lean), pt(p1), pt(c1), pt(mid), pt(c0), pt(p0)), WHITE),
    ]
    animal("fox-maple", "Fox", 100, body=body, head=head, back=tail)


fox()


# --- Koala: grey, big fluffy round ears, large oval nose -------------------------------

def koala():
    fur = Fur("#A9B0B8", "#868E97", "#EDEFF2", nose="#3D3D45")

    ex, ey, radius = 256, 326, 100
    head = []
    for side in SIDES:
        fluff = [Ellipse(mx(ex, side), ey, radius)]
        tufts = [ellipse(mx(ex - 2, side), ey + 6, 50, 50, fur.light)]
        for angle in (128, 164, 200, 236, 272, 304):
            x, y = on_ellipse(ex, ey, radius - 6, radius - 6, angle)
            fluff.append(Ellipse(mx(x, side), y, 34))
            x, y = on_ellipse(ex - 2, ey + 6, 44, 44, angle)
            tufts.append(ellipse(mx(x, side), y, 24, 24, fur.light))
        head += [blob(fluff, fur.base, fur.line)] + tufts

    head += head_ball(fur)
    head += eyes_and_cheeks()
    head += [
        smile(fur.nose),
        ellipse(rig.NOSE[0], rig.NOSE[1] - 8, 41, 52, fur.nose),
        ellipse(rig.NOSE[0] - 13, rig.NOSE[1] - 32, 11, 15, WHITE, opacity=0.5, rotate=20),
    ]
    animal("koala-gum", "Koala", 110, body=standard_body(fur), head=head)


koala()


# --- Dino: leaf green, cream belly, orange back spikes, chunky tail ---------------------

def dino():
    belly, orange = "#F7E7A6", "#FF9E57"
    fur = Fur("#7CCB7A", "#57A85A", belly, nose="#3F8B4A")
    plate = "#E6CF7A"

    body = standard_body(fur, tummy=False)
    body.append(ellipse(500, 965, 136, 158, belly))
    for y in (878, 942, 1006, 1068):
        half = 136 * math.sqrt(1 - ((y - 965) / 158.0) ** 2) - 16
        body.append(stroke("M %s %s Q 500 %s %s %s" % (n(500 - half), y, y + 22, n(500 + half), y), plate, 6))
    for x, y, r in ((246, 913, 14), (224, 958, 10)):
        body += [ellipse(mx(x, side), y, r, r, fur.shade) for side in SIDES]

    # A crest of three spikes over the top of the head, low enough to tuck under a hat.
    crest = blob([spike(412, 280, 44, 90, -6), spike(588, 280, 44, 90, 6), spike(500, 270, 48, 98)], orange)
    head = [crest] + head_ball(fur)
    for x, y, r in ((316, 392, 17), (288, 446, 11), (352, 352, 10)):
        head += [ellipse(mx(x, side), y, r, r, fur.shade) for side in SIDES]
    head.append(muzzle("#A9E2A4", 116, 80))
    # A pale patch under each cheek so the shared pink blush stays pink on green.
    head += [ellipse(mx(316, side), 552, 40, 31, "#FFE6D2") for side in SIDES]
    head += eyes_and_cheeks()
    head += [ellipse(mx(474, side), 538, 9, 12, fur.nose) for side in SIDES]
    head.append(smile("#2F7040"))

    # A chunky tail that droops toward the ground, with spikes along its top.
    tail_shape = Path("M 610 1056 C 740 1046 880 1130 934 1262 Q 944 1292 912 1288 "
                      "C 820 1276 700 1250 610 1226 Z")
    top = bezier((610, 1056), (740, 1046), (880, 1130), (934, 1262), 20)
    spikes = []
    for index, half, tall in ((6, 40, 80), (11, 34, 70), (15, 27, 58)):
        (x0, y0), (x1, y1), (x, y) = top[index - 1], top[index + 1], top[index]
        lean = math.degrees(math.atan2(y1 - y0, x1 - x0))
        base = turn((x, y + 14), lean, (x, y))
        spikes.append(spike(base[0], base[1], half, tall, lean))
    tail = [
        blob(spikes, orange),
        blob([tail_shape], fur.base, fur.line),
        shape("M 610 1226 C 700 1250 820 1276 912 1288 Q 930 1290 936 1276 C 820 1250 700 1214 610 1180 Z", fur.shade),
    ]
    animal("dino-sprout", "Dino", 120, body=body, head=head, back=tail)


dino()
