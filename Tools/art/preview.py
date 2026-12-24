#!/usr/bin/env python3
"""Makes contact sheets of plush art to look at while drawing.

    python3 Tools/art/preview.py OUT_DIR [--modules a,b] [--look SPEC]... [--tiles] [--animals] [--places]

  --modules a,b   content modules to load (default: all). `bears` is always loaded.
  --look SPEC     one friend to draw, as "animal-id: item-id item-id ...". Repeatable.
                  Example: --look "bear-honey: princess-gown tiara star-wand"
  --tiles         every loaded item as it will appear on its wardrobe tile (its crop).
  --animals       every loaded animal, bare.
  --places        every loaded place.

Writes OUT_DIR/looks.svg, tiles.svg, animals.svg, places.svg as requested, then rasterizes
them to PNG next to the SVGs with Quick Look. Layers are stacked in the app's band order
(docs/SPEC.md §4.4). This is for fast iteration; the app's contact sheet is the final check.
"""

import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import make_art
import plush
from svgkit import n

CELL_W, CELL_H = 1000, 1500


def inner(parts):
    return "\n".join(p for p in parts if p)


def friend_layers(animal_id, item_ids):
    """Asset names for a friend, back to front."""
    names = [name for name in plush.ANIMALS[animal_id]["layers"].values() if name]
    for item_id in item_ids:
        names += [layer["asset"] for layer in plush.WEARABLES[item_id]["layers"]]
    order = {band: index for index, band in enumerate(plush.BANDS)}
    return sorted(names, key=lambda name: order[plush.ASSET_REGISTRY[name]["band"]])


def sheet(cells, cell_w, cell_h, background="#FFF6E9"):
    """Lays (label, svg_fragment, view_box) cells out in a roughly square grid on a square canvas."""
    count = max(1, len(cells))
    cols = max(1, math.ceil(math.sqrt(count * cell_h / cell_w)))
    rows = math.ceil(count / cols)
    pad, label_h = 30, 70
    width = cols * (cell_w + pad) + pad
    height = rows * (cell_h + label_h + pad) + pad
    side = max(width, height)
    out = ['<rect x="0" y="0" width="%d" height="%d" fill="%s"/>' % (side, side, background)]
    for index, (label, fragment, box) in enumerate(cells):
        x = pad + (index % cols) * (cell_w + pad)
        y = pad + (index // cols) * (cell_h + label_h + pad)
        bx, by, bw, bh = box
        scale = min(cell_w / bw, cell_h / bh)
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="24" fill="#FFFFFF"/>' % (x, y, cell_w, cell_h))
        out.append('<svg x="%d" y="%d" width="%d" height="%d" viewBox="%s %s %s %s">%s</svg>' % (
            x, y, cell_w, cell_h, n(bx), n(by), n(bw), n(bh), fragment))
        out.append('<text x="%d" y="%d" font-family="Helvetica, Arial, sans-serif" font-size="%d" fill="#5B3A29" '
                   'text-anchor="middle">%s</text>' % (x + cell_w / 2, y + cell_h + label_h * 0.75,
                                                       int(label_h * 0.6), label))
        del scale
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">\n%s\n</svg>\n'
            % (side, side, side, side, "\n".join(out)))


def main(argv):
    if not argv or argv[0].startswith("--"):
        print(__doc__)
        sys.exit(2)
    out_dir = argv[0]
    modules = argv[argv.index("--modules") + 1].split(",") if "--modules" in argv else None
    make_art.load_content((["bears"] + [m for m in modules if m != "bears"]) if modules else None)
    os.makedirs(out_dir, exist_ok=True)
    written = []

    def save(name, svg):
        path = os.path.join(out_dir, name + ".svg")
        with open(path, "w") as handle:
            handle.write(svg)
        written.append(path)

    looks = [argv[i + 1] for i, arg in enumerate(argv) if arg == "--look"]
    if looks:
        cells = []
        for spec in looks:
            animal_id, _, rest = spec.partition(":")
            animal_id, item_ids = animal_id.strip(), rest.split()
            layers = friend_layers(animal_id, item_ids)
            fragment = inner(sum((plush.ASSET_REGISTRY[name]["parts"] for name in layers), []))
            cells.append((animal_id + (": " + " ".join(item_ids) if item_ids else ""), fragment, (0, 0, CELL_W, CELL_H)))
        save("looks", sheet(cells, CELL_W, CELL_H))

    if "--animals" in argv:
        cells = [(animal_id, inner(sum((plush.ASSET_REGISTRY[name]["parts"] for name in friend_layers(animal_id, [])), [])),
                  (0, 0, CELL_W, CELL_H)) for animal_id in plush.ANIMALS]
        save("animals", sheet(cells, CELL_W, CELL_H))

    if "--tiles" in argv:
        default_crop = {"head": (250, 60, 500, 500), "face": (250, 215, 500, 500), "neck": (280, 580, 440, 440),
                        "top": (180, 590, 640, 640), "bottom": (220, 930, 560, 560), "fullBody": (150, 620, 700, 700),
                        "feet": (240, 1160, 520, 520), "heldLeft": (40, 900, 350, 350),
                        "heldRight": (610, 900, 350, 350), "back": (150, 580, 700, 700)}
        order = {band: index for index, band in enumerate(plush.BANDS)}
        cells = []
        for item_id, item in plush.WEARABLES.items():
            names = sorted((layer["asset"] for layer in item["layers"]),
                           key=lambda name: order[plush.ASSET_REGISTRY[name]["band"]])
            fragment = '<rect x="-2000" y="-2000" width="6000" height="6000" fill="#FFD9C0"/>' + inner(
                sum((plush.ASSET_REGISTRY[name]["parts"] for name in names), []))
            cells.append((item_id, fragment, tuple(item["thumbnailCrop"] or default_crop[item["slot"]])))
        save("tiles", sheet(cells, 600, 600))

    if "--places" in argv:
        cells = [(place_id, inner(plush.ASSET_REGISTRY[place["asset"]]["parts"]), (0, 0, 1600, 1200))
                 for place_id, place in plush.PLACES.items()]
        save("places", sheet(cells, 1600, 1200))

    if written:
        subprocess.run(["qlmanage", "-t", "-s", "1600", "-o", out_dir] + written,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        for path in written:
            print(path + ".png")


if __name__ == "__main__":
    main(sys.argv[1:])
