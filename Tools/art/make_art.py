#!/usr/bin/env python3
"""Generates the plush art and its catalog entries.

    python3 Tools/art/make_art.py                    # everything
    python3 Tools/art/make_art.py --only bears,hats  # just these content modules

Writes, for whatever the loaded content modules declare:
  * one vector image set per art layer into Build A Bear/Assets.xcassets
  * the matching catalog JSON into Build A Bear/Resources/Catalog

The generator is the source of truth for all of it: edit the modules in `content/` and
re-run; never hand-edit the generated SVG or JSON. Art rules are in docs/SPEC.md §4, the
shared silhouette is in rig.py, and preview.py makes contact sheets to look at.
"""

import importlib
import json
import os
import pkgutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import content
import plush
import rig
from rig import RIGHT, mx
from svgkit import Rect, blob, document, ellipse, n, stroke, write_imageset

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS = os.path.join(ROOT, "Build A Bear", "Assets.xcassets")
CATALOG = os.path.join(ROOT, "Build A Bear", "Resources", "Catalog")
DOCS_ART = os.path.join(ROOT, "docs", "art")


def load_content(only=None):
    """Imports content modules (all of them, or just the named ones), which registers what
    they declare. A module may import another (`from content.bears import bear`); whatever
    that pulls in is loaded, and written, too.
    """
    names = only or sorted(m.name for m in pkgutil.iter_modules(content.__path__))
    for name in names:
        importlib.import_module("content." + name)


# =======================================================================================
# Rig reference (documentation only — may use <text>)
# =======================================================================================

def rig_reference():
    grey, guide = "#D8D8DE", "#E0457B"
    parts = [Rect(0, 0, rig.WIDTH, rig.HEIGHT).fill("#FFFFFF")]
    parts.append(blob(rig.both(rig.arm) + rig.both(rig.leg) + [rig.torso()] + rig.both(rig.foot) + [rig.head()],
                      grey, "#A9A9B4"))

    def label(x, y, text, anchor="start"):
        return '<text x="%s" y="%s" font-family="Helvetica, Arial, sans-serif" font-size="22" fill="%s" text-anchor="%s">%s</text>' % (
            n(x), n(y), guide, anchor, text)

    def hline(y, text):
        return [stroke("M 20 %s L 980 %s" % (n(y), n(y)), guide, 2, dash="8 6", cap="butt"), label(24, y - 8, text)]

    parts += hline(rig.CROWN[1], "crown y=235") + hline(rig.EYE[1], "eye line y=465")
    parts += hline(rig.NECK_Y, "neck y=715") + hline(rig.WAIST_Y, "waist y=990")
    parts += hline(rig.HIP_Y, "hip y=1100") + hline(rig.GROUND, "ground y=1420")
    parts += hline(330, "headwear zone y=40-330") + hline(40, "")
    parts.append(stroke("M 500 0 L 500 1500", guide, 2, dash="8 6", cap="butt"))
    for x, y, text in ((rig.EYE[0], rig.EYE[1], "eye"), (mx(rig.EYE[0], RIGHT), rig.EYE[1], "eye"),
                       (rig.NOSE[0], rig.NOSE[1], "nose"), (rig.MUZZLE[0], rig.MUZZLE[1], "muzzle"),
                       (rig.SHOULDER[0], rig.SHOULDER[1], "shoulder"), (mx(rig.SHOULDER[0], RIGHT), rig.SHOULDER[1], "shoulder"),
                       (rig.PAW[0], rig.PAW[1], "paw (heldLeft)"), (mx(rig.PAW[0], RIGHT), rig.PAW[1], "paw (heldRight)"),
                       (rig.HIP[0], rig.HIP[1], "hip"), (rig.ANKLE[0], rig.ANKLE[1], "ankle"),
                       (rig.FOOT["cx"], rig.FOOT["cy"], "foot")):
        parts += [ellipse(x, y, 8, 8, guide), label(x + 12, y + 26, "%s (%d, %d)" % (text, x, y))]
    parts.append('<rect x="690" y="1040" width="150" height="170" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="8 6"/>' % guide)
    parts.append(label(846, 1130, "tail zone"))
    parts.append(label(980, 1480, "artboard 1000 x 1500 - head ellipse (500,480) 270x245 - torso ellipse (500,930) 215x245", "end"))
    return parts


# =======================================================================================
# Output
# =======================================================================================

def write_json(folder, filename, value):
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, filename), "w") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def check_outfits():
    """With everything loaded, every outfit must refer to real items that can be worn together."""
    problems = []
    for outfit in plush.OUTFITS.values():
        slots = []
        for item_id in outfit["items"]:
            item = plush.WEARABLES.get(item_id)
            if item is None:
                problems.append("outfit %s: unknown item %s" % (outfit["id"], item_id))
            else:
                slots.append(item["slot"])
        if len(set(slots)) != len(slots):
            problems.append("outfit %s: two items in one slot" % outfit["id"])
        if "fullBody" in slots and ("top" in slots or "bottom" in slots):
            problems.append("outfit %s: mixes fullBody with top/bottom" % outfit["id"])
    return problems


def main(argv):
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
    load_content(only)

    for name, entry in sorted(plush.ASSET_REGISTRY.items()):
        write_imageset(ASSETS, entry["group"], name, document(entry["parts"], entry["width"], entry["height"]))
    for table, folder, suffix in ((plush.ANIMALS, "animals", "animal"), (plush.WEARABLES, "items", "item"),
                                  (plush.OUTFITS, "outfits", "outfit"), (plush.PLACES, "places", "place")):
        for entry_id, entry in table.items():
            write_json(os.path.join(CATALOG, folder), "%s.%s.json" % (entry_id, suffix), entry)
    if plush.CHARMS:
        write_json(CATALOG, "charms.json", list(plush.CHARMS.values()))

    print("wrote %d images, %d animals, %d items, %d outfits, %d places, %d charms" % (
        len(plush.ASSET_REGISTRY), len(plush.ANIMALS), len(plush.WEARABLES), len(plush.OUTFITS),
        len(plush.PLACES), len(plush.CHARMS)))

    if only is None:
        os.makedirs(DOCS_ART, exist_ok=True)
        with open(os.path.join(DOCS_ART, "rig.svg"), "w") as handle:
            handle.write(document(rig_reference()))
        problems = check_outfits()
        for problem in problems:
            print("PROBLEM:", problem)
        if problems:
            sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
