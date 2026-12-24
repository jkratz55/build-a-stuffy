"""The bears (SPEC §3.1): round ears on the sides of the head and a stubby tail."""

import math

import rig
from rig import LEFT, RIGHT, SIDES, FIT, mx
from svgkit import (Capsule, Ellipse, Path, Rect, Stick, blob, darker, document, ellipse, lighter,
                    lune, n, shape, star, stitch, stroke)
from plush import (BERRY, BUBBLEGUM, COCOA, CREAM, EYE_COLOR, LAVENDER, MINT, PEACH, SKY, SUNSHINE, WHITE,
                   WOOD_DARK, WOOD_LIGHT, Fur, animal, asset, charm, cuff, eyes_and_cheeks, outfit, place, smile,
                   standard_body, standard_face, wearable)


def bear(animal_id, name, order, fur):
    """A bear: round ears on the sides of the head and a stubby tail."""
    ears = [Ellipse(mx(290, side), 292, 92) for side in SIDES]
    head = [blob(ears, fur.base, fur.line)]
    head += [ellipse(mx(290, side), 298, 54, 54, fur.light) for side in SIDES]
    head += [
        blob([rig.head()], fur.base, fur.line),
        lune(rig.HEAD["cx"], rig.HEAD["cy"], rig.HEAD["rx"], rig.HEAD["ry"], 20, 160, fur.shade, flatness=1.22),
    ]
    head += standard_face(fur)
    animal(animal_id, name, order,
           body=standard_body(fur),
           head=head,
           back=[blob([Ellipse(708, 1126, 50)], fur.base, fur.line)])


bear("bear-honey", "Honey Bear", 10, Fur("#E2A85C", "#C4873D", "#F6DDB0"))
