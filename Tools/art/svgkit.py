"""Tiny helpers for drawing Stuffie Studio art as SVG.

Everything here emits only the SVG subset allowed by docs/SPEC.md §4.5 (shapes, paths,
plain presentation attributes). The key idea is `blob`: several overlapping shapes drawn
with ONE shared outline, by painting every shape slightly enlarged in the outline colour
first and then every shape again in the fill colour.

Angles are in degrees, measured clockwise on screen from the +x axis (so 90 is straight down),
which matches SVG's y-down coordinates.
"""

import colorsys
import json
import math
import os

OUTLINE = 6  # outline thickness in artboard units (SPEC §4.2)


def n(value):
    """Format a number compactly."""
    return ("%.1f" % value).rstrip("0").rstrip(".")


def darker(hex_color, amount=0.16, saturate=0.08):
    """A darker, slightly richer shade of a colour — used for outlines and shadows."""
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    l = max(0.0, l - amount)
    s = min(1.0, s + saturate) if s > 0.02 else s
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


def lighter(hex_color, amount=0.1):
    return darker(hex_color, -amount, 0)


def on_ellipse(cx, cy, rx, ry, angle):
    a = math.radians(angle)
    return cx + rx * math.cos(a), cy + ry * math.sin(a)


# --- shapes that can share an outline -------------------------------------------------

class Ellipse:
    def __init__(self, cx, cy, rx, ry=None, rotate=0):
        self.cx, self.cy, self.rx, self.ry, self.rotate = cx, cy, rx, rx if ry is None else ry, rotate

    def _emit(self, grow, color):
        t = ' transform="rotate(%s %s %s)"' % (n(self.rotate), n(self.cx), n(self.cy)) if self.rotate else ""
        return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s"%s/>' % (
            n(self.cx), n(self.cy), n(self.rx + grow), n(self.ry + grow), color, t)

    def outline(self, color, width):
        return self._emit(width, color)

    def fill(self, color):
        return self._emit(0, color)


class Capsule:
    """A thick line with round ends: arms, legs, straps."""

    cap = "round"

    def __init__(self, x1, y1, x2, y2, width):
        self.x1, self.y1, self.x2, self.y2, self.width = x1, y1, x2, y2, width

    def _emit(self, grow, color, extend=0):
        x1, y1, x2, y2 = self.x1, self.y1, self.x2, self.y2
        if extend:
            length = math.hypot(x2 - x1, y2 - y1) or 1
            ux, uy = (x2 - x1) / length, (y2 - y1) / length
            x1, y1, x2, y2 = x1 - ux * extend, y1 - uy * extend, x2 + ux * extend, y2 + uy * extend
        return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" stroke-linecap="%s"/>' % (
            n(x1), n(y1), n(x2), n(y2), color, n(self.width + 2 * grow), self.cap)

    def outline(self, color, width):
        return self._emit(width, color)

    def fill(self, color):
        return self._emit(0, color)


class Stick(Capsule):
    """A thick line with flat ends: sleeves, trouser legs, cuffs."""

    cap = "butt"

    def outline(self, color, width):
        return self._emit(width, color, extend=width)


class Path:
    """A closed path given as SVG path data."""

    def __init__(self, d):
        self.d = d

    def outline(self, color, width):
        return '<path d="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (
            self.d, color, color, n(2 * width))

    def fill(self, color):
        return '<path d="%s" fill="%s"/>' % (self.d, color)


class Rect:
    def __init__(self, x, y, w, h, r=0):
        self.x, self.y, self.w, self.h, self.r = x, y, w, h, r

    def _emit(self, grow, color):
        return '<rect x="%s" y="%s" width="%s" height="%s" rx="%s" ry="%s" fill="%s"/>' % (
            n(self.x - grow), n(self.y - grow), n(self.w + 2 * grow), n(self.h + 2 * grow),
            n(self.r + grow), n(self.r + grow), color)

    def outline(self, color, width):
        return self._emit(width, color)

    def fill(self, color):
        return self._emit(0, color)


def blob(shapes, fill, outline=None, width=OUTLINE):
    """Several shapes merged into one form with a single outline around the union."""
    outline = outline or darker(fill)
    return "\n".join([s.outline(outline, width) for s in shapes] + [s.fill(fill) for s in shapes])


# --- details that sit on top of a form ------------------------------------------------

def ellipse(cx, cy, rx, ry=None, fill="#000", opacity=None, rotate=0):
    extra = ' opacity="%s"' % n(opacity) if opacity is not None else ""
    return Ellipse(cx, cy, rx, ry, rotate).fill(fill)[:-2] + extra + "/>"


def stroke(d, color, width, dash=None, cap="round", opacity=None):
    """An open stroked path: mouths, laces, seams."""
    extra = ' stroke-dasharray="%s"' % dash if dash else ""
    extra += ' opacity="%s"' % n(opacity) if opacity is not None else ""
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="%s" stroke-linejoin="round"%s/>' % (
        d, color, n(width), cap, extra)


def stitch(d, color):
    """Plush stitching (SPEC §4.2): width 3, dash 10, gap 8."""
    return stroke(d, color, 3, dash="10 8")


def shape(d, fill, opacity=None):
    extra = ' opacity="%s"' % n(opacity) if opacity is not None else ""
    return '<path d="%s" fill="%s"%s/>' % (d, fill, extra)


def arc_path(cx, cy, rx, ry, start, end, close_with=None):
    """Path data that follows an ellipse clockwise from `start` to `end` degrees.

    `close_with` is extra path data appended before the closing Z (for example a hem line
    back to the start); pass "" to close with a straight chord, None to leave it open.
    """
    x0, y0 = on_ellipse(cx, cy, rx, ry, start)
    x1, y1 = on_ellipse(cx, cy, rx, ry, end)
    large = 1 if (end - start) % 360 > 180 else 0
    d = "M %s %s A %s %s 0 %d 1 %s %s" % (n(x0), n(y0), n(rx), n(ry), large, n(x1), n(y1))
    if close_with is not None:
        d += (" " + close_with if close_with else "") + " Z"
    return d


def lune(cx, cy, rx, ry, start, end, fill, flatness=1.7, opacity=None):
    """A crescent hugging the inside edge of an ellipse between two angles: flat shading."""
    x0, y0 = on_ellipse(cx, cy, rx, ry, start)
    x1, y1 = on_ellipse(cx, cy, rx, ry, end)
    large = 1 if (end - start) % 360 > 180 else 0
    d = "M %s %s A %s %s 0 %d 1 %s %s A %s %s 0 0 0 %s %s Z" % (
        n(x0), n(y0), n(rx), n(ry), large, n(x1), n(y1),
        n(rx * flatness), n(ry * flatness), n(x0), n(y0))
    return shape(d, fill, opacity)


def star(cx, cy, r, fill, inner=0.45, rotate=-90):
    pts = []
    for i in range(10):
        radius = r if i % 2 == 0 else r * inner
        a = math.radians(rotate + i * 36)
        pts.append("%s,%s" % (n(cx + radius * math.cos(a)), n(cy + radius * math.sin(a))))
    return '<polygon points="%s" fill="%s"/>' % (" ".join(pts), fill)


# --- documents and asset-catalog output ----------------------------------------------

def document(parts, width=1000, height=1500):
    body = "\n".join(p for p in parts if p)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">\n%s\n</svg>\n'
            % (width, height, width, height, body))


def write_imageset(assets_root, group, name, svg):
    """Writes `<group>/<name>.imageset` as a single-scale vector image."""
    folder = os.path.join(assets_root, group, name + ".imageset")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".svg"), "w") as handle:
        handle.write(svg)
    contents = {
        "images": [{"filename": name + ".svg", "idiom": "universal"}],
        "info": {"author": "xcode", "version": 1},
        "properties": {"preserves-vector-representation": True},
    }
    with open(os.path.join(folder, "Contents.json"), "w") as handle:
        json.dump(contents, handle, indent=2)
        handle.write("\n")
