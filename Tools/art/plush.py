"""Shared building blocks for plush art: the palette, the asset registry, and the parts
every animal has in common (body, face). Content modules in `content/` build on these.
"""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, shape, star, stitch, stroke)

# UI palette (SPEC §4.6) — clothing draws from the same colours so everything matches.
CREAM, PEACH, BUBBLEGUM, BERRY = "#FFF6E9", "#FFD9C0", "#FF8FB1", "#D94F82"
SKY, MINT, LAVENDER, SUNSHINE = "#9ED8F5", "#A8E6CF", "#C9B6F2", "#FFD76A"
COCOA, WOOD_LIGHT, WOOD_DARK, WHITE = "#5B3A29", "#E8C39E", "#C99A6B", "#FFFFFF"
EYE_COLOR = "#3B2A20"

# Z-order bands, back to front (SPEC §4.4), and the band each slot draws in by default.
BANDS = ["back", "animalBack", "animalBody", "feet", "bottom", "top", "fullBody", "neck",
         "animalHead", "face", "head", "animalFront", "held"]
SLOT_BAND = {"head": "head", "face": "face", "neck": "neck", "top": "top", "bottom": "bottom",
             "fullBody": "fullBody", "feet": "feet", "heldLeft": "held", "heldRight": "held", "back": "back"}

# Everything the content modules declare. make_art.py turns these into asset-catalog images
# and catalog JSON, so the two can never disagree.
ASSET_REGISTRY = {}   # asset name -> dict(group, parts, width, height, band)
ANIMALS, WEARABLES, OUTFITS, PLACES, CHARMS = {}, {}, {}, {}, {}   # id -> catalog JSON dict


def asset(group, name, parts, width=rig.WIDTH, height=rig.HEIGHT, band=None):
    """Registers one image for the asset catalog. Names must be unique across all modules."""
    if name in ASSET_REGISTRY:
        raise ValueError("duplicate asset name: " + name)
    if band is not None and band not in BANDS:
        raise ValueError("unknown band %r for %s" % (band, name))
    ASSET_REGISTRY[name] = dict(group=group, parts=parts, width=width, height=height, band=band)


def _declare(table, kind, entry_id, entry):
    if entry_id in table:
        raise ValueError("duplicate %s id: %s" % (kind, entry_id))
    table[entry_id] = entry


def animal(animal_id, name, order, body, head, back=None, front=None):
    """Declares an animal (SPEC §3.1). `body` and `head` are lists of SVG fragments; `back`
    (tail, anything behind the body) and `front` (anything that must show over hats, such as
    a horn or upright ears) are optional.
    """
    names = {}
    for layer, parts, band in (("back", back, "animalBack"), ("body", body, "animalBody"),
                               ("head", head, "animalHead"), ("front", front, "animalFront")):
        if parts:
            names[layer] = "animal-%s-%s" % (animal_id, layer)
            asset("Animals", names[layer], parts, band=band)
        else:
            names[layer] = None
    _declare(ANIMALS, "animal", animal_id,
             {"id": animal_id, "name": name, "sortOrder": order, "layers": names})


def wearable(item_id, name, slot, order, parts=None, layers=None, crop=None, blocks=()):
    """Declares something a friend can wear or hold (SPEC §3.2).

    Single image: pass `parts`. Several images in different bands (a cape behind the body
    plus a clasp at the neck): pass `layers=[(suffix, parts, band), ...]`; band None means the
    slot's own band. `crop` is the square `[x, y, size, size]` region shown on the wardrobe
    tile; leave it None only if the slot default frames the item well.
    """
    if slot not in SLOT_BAND:
        raise ValueError("unknown slot %r for %s" % (slot, item_id))
    if (parts is None) == (layers is None):
        raise ValueError("%s: pass exactly one of parts= or layers=" % item_id)
    if crop is not None and (len(crop) != 4 or crop[2] <= 0 or crop[3] <= 0):
        raise ValueError("%s: crop must be [x, y, width, height]" % item_id)
    for blocked in blocks:
        if blocked not in SLOT_BAND or blocked == slot:
            raise ValueError("%s: bad blocks entry %r" % (item_id, blocked))
    json_layers = []
    if parts is not None:
        layers = [(None, parts, None)]
    for suffix, layer_parts, band in layers:
        asset_name = "item-%s" % item_id if suffix is None else "item-%s-%s" % (item_id, suffix)
        asset("Items", asset_name, layer_parts, band=band or SLOT_BAND[slot])
        entry = {"asset": asset_name}
        if band and band != SLOT_BAND[slot]:
            entry["band"] = band
        json_layers.append(entry)
    _declare(WEARABLES, "item", item_id,
             {"id": item_id, "name": name, "slot": slot, "sortOrder": order, "layers": json_layers,
              "blocks": list(blocks), "thumbnailCrop": list(crop) if crop else None})


def outfit(outfit_id, name, order, items):
    """Declares a one-tap outfit (SPEC §3.3) as a list of item ids."""
    _declare(OUTFITS, "outfit", outfit_id,
             {"id": outfit_id, "name": name, "sortOrder": order, "items": list(items)})


def place(place_id, name, order, parts):
    """Declares a background (SPEC §3.5), drawn on a 1600 x 1200 artboard."""
    asset("Places", "place-%s" % place_id, parts, 1600, 1200)
    _declare(PLACES, "place", place_id,
             {"id": place_id, "name": name, "sortOrder": order, "asset": "place-%s" % place_id})


def charm(charm_id, name, parts):
    """Declares a wish charm (SPEC §3.6), drawn on a 200 x 200 artboard."""
    asset("Charms", "charm-%s" % charm_id, parts, 200, 200)
    _declare(CHARMS, "charm", charm_id, {"id": charm_id, "name": name, "asset": "charm-%s" % charm_id})


# --- animals ---------------------------------------------------------------------------

class Fur:
    """An animal's colours: base fur, its shade, a light contrast colour, and the outline."""

    def __init__(self, base, shade, light, line=None, nose=COCOA):
        self.base, self.shade, self.light = base, shade, light
        self.line = line or darker(shade, 0.08)
        self.light_line = darker(light, 0.14)
        self.nose = nose


def standard_body(fur, tummy=True, arm_fur=None, leg_fur=None):
    """The shared body: arms, legs, torso, feet. Identical for every animal apart from colour.

    `arm_fur` / `leg_fur` (Fur objects) recolour the arms and the legs-plus-feet, e.g. a panda.
    Returns a list of SVG fragments; append markings to it rather than changing the shapes.
    """
    arm_fur, leg_fur = arm_fur or fur, leg_fur or fur
    parts = [
        blob(rig.both(rig.arm), arm_fur.base, arm_fur.line),
        blob(rig.both(rig.leg), leg_fur.base, leg_fur.line),
        blob([rig.torso()], fur.base, fur.line),
    ]
    if tummy:
        parts += [
            ellipse(500, 965, 136, 158, fur.light),
            stitch("M 500 822 L 500 1108", fur.light_line),
        ]
    parts.append(lune(rig.TORSO["cx"], rig.TORSO["cy"], rig.TORSO["rx"], rig.TORSO["ry"], 15, 150, fur.shade, flatness=1.16))
    # Soft shadow where the head rests on the body.
    parts.append(ellipse(500, 742, 120, 30, fur.shade))
    parts.append(blob(rig.both(rig.foot), leg_fur.base, leg_fur.line))
    for side in SIDES:
        # Paw and foot pads.
        parts.append(ellipse(mx(rig.PAW[0], side), rig.PAW[1] + 14, 30, 26, arm_fur.light))
        parts.append(ellipse(mx(rig.FOOT["cx"], side), rig.FOOT["cy"] + 6, 66, 36, leg_fur.light))
    return parts


def eyes_and_cheeks():
    """The eyes and rosy cheeks at the rig's landmarks. Every animal uses exactly these."""
    parts = []
    for side in SIDES:
        x = mx(rig.EYE[0], side)
        parts += [
            ellipse(mx(316, side), 552, 40, 31, BUBBLEGUM, opacity=0.4),
            ellipse(x, rig.EYE[1], 25, 29, EYE_COLOR),
            ellipse(x - 8, rig.EYE[1] - 10, 9, 9, WHITE),
            ellipse(x + 9, rig.EYE[1] + 11, 4.5, 4.5, WHITE),
        ]
    return parts


def smile(color, width=6):
    """The gentle closed-mouth smile every animal shares (SPEC §4.2)."""
    return stroke("M 500 560 L 500 582 M 468 584 Q 484 604 500 584 Q 516 604 532 584", color, width)


def standard_face(fur, muzzle=True):
    """A bear-style face: light muzzle, oval nose, smile, plus the shared eyes and cheeks.
    Animals with a different nose build their own from `eyes_and_cheeks` and `smile`.
    """
    parts = []
    if muzzle:
        parts.append(ellipse(rig.MUZZLE[0], rig.MUZZLE[1] + 6, 108, 84, fur.light))
    parts += eyes_and_cheeks()
    parts += [
        ellipse(rig.NOSE[0], rig.NOSE[1] - 2, 36, 26, fur.nose),
        ellipse(rig.NOSE[0] - 11, rig.NOSE[1] - 10, 11, 6, WHITE, opacity=0.55),
        smile(fur.nose),
    ]
    return parts


# --- clothing details ------------------------------------------------------------------

def cuff(side, t, color, width, point_fn=rig.arm_point, limb_width=rig.ARM_WIDTH):
    """A band across a sleeve or trouser leg, centred `t` of the way along the limb."""
    x0, y0 = point_fn(side, t - 0.001)
    x1, y1 = point_fn(side, t + 0.001)
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    cx, cy = point_fn(side, t)
    return Stick(cx - ux * width / 2, cy - uy * width / 2, cx + ux * width / 2, cy + uy * width / 2,
                 limb_width + 2 * FIT).fill(color)
