#!/usr/bin/env python3
"""Generates the app icon from the Honey Bear's head.

    python3 Tools/art/make_icon.py

Writes Build A Bear/Assets.xcassets/AppIcon.appiconset/AppIcon.png (1024 x 1024, no alpha).
App icons must be bitmaps, so this rasterizes with Quick Look and `sips` (both ship with macOS).
"""

import importlib
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import plush
from plush import BUBBLEGUM, SUNSHINE, WHITE
from svgkit import ellipse, star

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ICON_SET = os.path.join(ROOT, "Build A Bear", "Assets.xcassets", "AppIcon.appiconset")
SIZE = 1024


def icon_svg():
    importlib.import_module("content.bears")
    head = plush.ASSET_REGISTRY["animal-bear-honey-head"]["parts"]
    # The head art spans roughly x 198-802, y 200-725 on the plush artboard; this window
    # centres it with room to breathe. The system rounds the icon's corners itself.
    x, y, side = 80, 42, 840
    parts = [
        '<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x, y, side, side, BUBBLEGUM),
        ellipse(500, 470, 400, 400, "#FFA6C1"),
        ellipse(500, 470, 318, 318, "#FFBDD2"),
        star(185, 150, 46, SUNSHINE), star(820, 170, 34, WHITE), star(838, 770, 46, SUNSHINE),
        star(170, 760, 30, WHITE), star(700, 96, 20, WHITE), star(300, 840, 20, SUNSHINE),
    ] + head
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%d %d %d %d" width="%d" height="%d">\n%s\n</svg>\n'
            % (x, y, side, side, SIZE, SIZE, "\n".join(parts)))


def main():
    with tempfile.TemporaryDirectory() as work:
        svg_path = os.path.join(work, "icon.svg")
        with open(svg_path, "w") as handle:
            handle.write(icon_svg())
        subprocess.run(["qlmanage", "-t", "-s", str(SIZE), "-o", work, svg_path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        rendered = svg_path + ".png"
        # Round-trip through JPEG to drop the alpha channel, which app icons may not have.
        flat = os.path.join(work, "flat.jpg")
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "100", rendered, "--out", flat],
                       stdout=subprocess.DEVNULL, check=True)
        os.makedirs(ICON_SET, exist_ok=True)
        target = os.path.join(ICON_SET, "AppIcon.png")
        subprocess.run(["sips", "-s", "format", "png", "-z", str(SIZE), str(SIZE), flat, "--out", target],
                       stdout=subprocess.DEVNULL, check=True)

    contents = {
        "images": [{"filename": "AppIcon.png", "idiom": "universal", "platform": "ios", "size": "1024x1024"}],
        "info": {"author": "xcode", "version": 1},
    }
    with open(os.path.join(ICON_SET, "Contents.json"), "w") as handle:
        json.dump(contents, handle, indent=2)
        handle.write("\n")
    print("wrote", target)


if __name__ == "__main__":
    main()
