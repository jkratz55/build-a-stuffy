"""The rest of the bears (SPEC §3.1): Cocoa Bear, Snowy Bear, Panda, Cotton Candy Bear.

All four keep the Honey Bear's geometry exactly (content/bears.py): round ears of radius 92
on the sides of the head, the shared head and body, and a stubby tail. Only colour and
markings change.
"""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)

# The Honey Bear's ear and tail geometry, repeated here so every bear matches.
EAR_X, EAR_Y, EAR_R, INNER_EAR_R = 290, 292, 92, 54
TAIL = (708, 1126, 50)


# --- shared bear pieces ----------------------------------------------------------------

def bear_ears(fur, inner):
    parts = [blob([Ellipse(mx(EAR_X, side), EAR_Y, EAR_R) for side in SIDES], fur.base, fur.line)]
    parts += [ellipse(mx(EAR_X, side), EAR_Y + 6, INNER_EAR_R, INNER_EAR_R, inner) for side in SIDES]
    return parts


def head_ball(fur):
    """The shared head ellipse with its one flat shadow."""
    return [
        blob([rig.head()], fur.base, fur.line),
        lune(rig.HEAD["cx"], rig.HEAD["cy"], rig.HEAD["rx"], rig.HEAD["ry"], 20, 160, fur.shade, flatness=1.22),
    ]


def bear_face(fur, muzzle, muzzle_ring=None, under_eyes=()):
    """The standard bear face (same numbers as plush.standard_face) with a choice of muzzle
    colour. `muzzle_ring` draws a thin rim so a white muzzle shows on white fur;
    `under_eyes` are markings that go beneath the shared eyes (the panda's patches).
    """
    x, y = rig.MUZZLE[0], rig.MUZZLE[1] + 6
    parts = list(under_eyes)
    if muzzle_ring:
        parts.append(ellipse(x, y, 113, 89, muzzle_ring))
    parts.append(ellipse(x, y, 108, 84, muzzle))
    parts += eyes_and_cheeks()
    parts += [
        ellipse(rig.NOSE[0], rig.NOSE[1] - 2, 36, 26, fur.nose),
        ellipse(rig.NOSE[0] - 11, rig.NOSE[1] - 10, 11, 6, WHITE, opacity=0.55),
        smile(fur.nose),
    ]
    return parts


def bear_tail(fur):
    return [blob([Ellipse(*TAIL)], fur.base, fur.line)]


def heart(cx, cy, size, fill):
    """A plump heart about 2 x `size` wide, centred near (cx, cy)."""
    s = size
    return shape("M %s %s C %s %s %s %s %s %s C %s %s %s %s %s %s Z" % (
        n(cx), n(cy + s * 0.95),
        n(cx - s * 1.5), n(cy + s * 0.05), n(cx - s * 0.78), n(cy - s * 1.1), n(cx), n(cy - s * 0.38),
        n(cx + s * 0.78), n(cy - s * 1.1), n(cx + s * 1.5), n(cy + s * 0.05), n(cx), n(cy + s * 0.95)), fill)


def sparkle(cx, cy, r, fill):
    """A four-point twinkle."""
    return shape("M %s %s Q %s %s %s %s Q %s %s %s %s Q %s %s %s %s Q %s %s %s %s Z" % (
        n(cx), n(cy - r), n(cx), n(cy), n(cx + r), n(cy), n(cx), n(cy), n(cx), n(cy + r),
        n(cx), n(cy), n(cx - r), n(cy), n(cx), n(cy), n(cx), n(cy - r)), fill)


# --- Cocoa Bear: chocolate brown, tan muzzle, heart-shaped paw pads --------------------

def cocoa_bear():
    fur = Fur("#8B5A3C", "#6E4329", "#D9B08C", nose="#4A2C1D")
    # Limbs whose "light" is the fur itself, so the standard oval pads vanish and hearts
    # can take their place.
    plain = Fur(fur.base, fur.shade, fur.base, line=fur.line)
    body = standard_body(fur, arm_fur=plain, leg_fur=plain)
    for side in SIDES:
        body.append(heart(mx(rig.PAW[0], side), rig.PAW[1] + 12, 25, fur.light))
        body.append(heart(mx(rig.FOOT["cx"], side), rig.FOOT["cy"] + 4, 36, fur.light))
    head = bear_ears(fur, fur.light) + head_ball(fur) + bear_face(fur, fur.light)
    animal("bear-cocoa", "Cocoa Bear", 20, body=body, head=head, back=bear_tail(fur))


cocoa_bear()


# --- Snowy Bear: white polar bear, pale-blue shading, dark nose ------------------------

def snowy_bear():
    ice = "#D5E3F0"
    fur = Fur("#F7F9FC", ice, WHITE, line="#9FB8D4", nose="#3A3A44")
    fur.light_line = "#BCD0E6"
    pads = Fur(fur.base, fur.shade, "#C9DBEE", line=fur.line)
    body = standard_body(fur, arm_fur=pads, leg_fur=pads)
    head = bear_ears(fur, "#C9DBEE") + head_ball(fur) + bear_face(fur, WHITE, muzzle_ring=ice)
    animal("bear-snowy", "Snowy Bear", 30, body=body, head=head, back=bear_tail(fur))


snowy_bear()


# --- Panda: white with dark ears, eye patches, arms and legs ---------------------------

def panda():
    ink = "#3A3A44"
    fur = Fur("#FAFAFA", "#E3E6EA", WHITE, line="#AEB3BE", nose=ink)
    dark = Fur(ink, "#2F2F38", "#77778A", line="#2A2A33")
    body = standard_body(fur, tummy=False, arm_fur=dark, leg_fur=dark)
    # The dark band across the shoulders that joins the arms, exactly over the top of the torso.
    body.append(blob([rig.torso_cover(838, hem_drop=30, grow=0)], dark.base, dark.line))
    patches = []
    for side in SIDES:
        x = mx(rig.EYE[0] - 6, side)
        patches.append(ellipse(x, rig.EYE[1] + 6, 56, 68, ink, rotate=side * -22))
        # A soft rim so the shared dark eyes still read on the dark patch.
        patches.append(ellipse(mx(rig.EYE[0], side), rig.EYE[1], 32, 36, "#62626F"))
    head = bear_ears(dark, "#55555F") + head_ball(fur)
    head += bear_face(fur, WHITE, muzzle_ring=fur.shade, under_eyes=patches)
    animal("bear-panda", "Panda", 40, body=body, head=head, back=bear_tail(fur))


panda()


# --- Cotton Candy Bear: pastel pink, lilac tummy, tiny sparkles on the ears -------------

def cotton_candy_bear():
    lilac = "#E3D4FA"
    fur = Fur("#F9B7D0", "#E88DB3", lilac, nose="#9A4E78")
    head = bear_ears(fur, lilac)
    for side in SIDES:
        head += [
            sparkle(mx(256, side), 262, 24, WHITE),
            sparkle(mx(300, side), 228, 13, SUNSHINE),
            sparkle(mx(236, side), 312, 11, SUNSHINE),
        ]
    head += head_ball(fur) + bear_face(fur, lilac)
    animal("bear-cotton-candy", "Cotton Candy Bear", 50, body=standard_body(fur), head=head, back=bear_tail(fur))


cotton_candy_bear()
