"""The shared plush rig (docs/SPEC.md §4.3) as code.

Every animal body and every piece of clothing is built from these functions, which is what
guarantees that all animals have the identical silhouette and that clothes fit all of them.
Change a number here only with the same care as changing the rig itself: all art must be
regenerated and re-reviewed.
"""

import math

from svgkit import Capsule, Ellipse, Path, Stick, arc_path, n, on_ellipse

WIDTH, HEIGHT = 1000, 1500
CENTER_X = 500
GROUND = 1420

HEAD = dict(cx=500, cy=480, rx=270, ry=245)
CROWN = (500, 235)
EYE = (405, 465)          # screen-left eye; mirror for the other
NOSE = (500, 535)
MUZZLE = (500, 560)
NECK_Y = 715

TORSO = dict(cx=500, cy=930, rx=215, ry=245)
SHOULDER = (345, 800)     # screen-left; mirror for the other
PAW = (215, 1010)
ARM_WIDTH = 120
PAW_RADIUS = 62
WAIST_Y = 990
HIP_Y = 1100

HIP = (415, 1120)
ANKLE = (400, 1330)
LEG_WIDTH = 140
FOOT = dict(cx=395, cy=1355, rx=105, ry=62)

# Clothing must extend this far past the body's fill edge: the body's 6-unit outline plus
# the 8-unit overlap the spec requires, so no fur ever shows at an edge.
FIT = 14

LEFT, RIGHT = -1, 1       # screen left / screen right
SIDES = (LEFT, RIGHT)


def mx(x, side):
    """Mirror an x coordinate given for the screen-left side."""
    return x if side == LEFT else WIDTH - x


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# --- body silhouette -------------------------------------------------------------------

def head(grow=0):
    return Ellipse(HEAD["cx"], HEAD["cy"], HEAD["rx"] + grow, HEAD["ry"] + grow)


def torso(grow=0):
    return Ellipse(TORSO["cx"], TORSO["cy"], TORSO["rx"] + grow, TORSO["ry"] + grow)


def arm(side, grow=0):
    return Capsule(mx(SHOULDER[0], side), SHOULDER[1], mx(PAW[0], side), PAW[1], ARM_WIDTH + 2 * grow)


def leg(side, grow=0):
    return Capsule(mx(HIP[0], side), HIP[1], mx(ANKLE[0], side), ANKLE[1], LEG_WIDTH + 2 * grow)


def foot(side, grow=0):
    return Ellipse(mx(FOOT["cx"], side), FOOT["cy"], FOOT["rx"] + grow, FOOT["ry"] + grow)


def both(shape_fn, *args, **kwargs):
    return [shape_fn(LEFT, *args, **kwargs), shape_fn(RIGHT, *args, **kwargs)]


# --- clothing building blocks ----------------------------------------------------------

def torso_angle(y, grow=FIT):
    """Angle (degrees) of the point on the right side of the grown torso ellipse at height y."""
    ratio = max(-1.0, min(1.0, (y - TORSO["cy"]) / (TORSO["ry"] + grow)))
    return math.degrees(math.asin(ratio))


def torso_point(y, side, grow=FIT):
    angle = torso_angle(y, grow)
    angle = angle if side == RIGHT else 180 - angle
    return on_ellipse(TORSO["cx"], TORSO["cy"], TORSO["rx"] + grow, TORSO["ry"] + grow, angle)


def torso_cover(hem_y, hem_drop=22, grow=FIT):
    """The torso from the neck down to `hem_y`, with a hem that dips `hem_drop` in the middle."""
    angle = torso_angle(hem_y, grow)
    left_x, _ = torso_point(hem_y, LEFT, grow)
    hem = "Q %s %s %s %s" % (n(CENTER_X), n(hem_y + hem_drop), n(left_x), n(hem_y))
    return Path(arc_path(TORSO["cx"], TORSO["cy"], TORSO["rx"] + grow, TORSO["ry"] + grow,
                         180 - angle, 360 + angle, close_with=hem))


def pelvis(waist_y, grow=FIT):
    """The torso from `waist_y` down, closed with a straight waistline."""
    angle = torso_angle(waist_y, grow)
    return Path(arc_path(TORSO["cx"], TORSO["cy"], TORSO["rx"] + grow, TORSO["ry"] + grow,
                         angle, 180 - angle, close_with=""))


def sleeve(side, length, grow=FIT):
    """Shapes covering the arm from the shoulder to `length` (0–1) of the way to the paw.

    Use length 1.0 plus `paw_cover` for mittens; long sleeves normally stop near 0.8.
    """
    shoulder = (mx(SHOULDER[0], side), SHOULDER[1])
    paw = (mx(PAW[0], side), PAW[1])
    end = lerp(shoulder, paw, length)
    radius = ARM_WIDTH / 2 + grow
    return [Ellipse(shoulder[0], shoulder[1], radius),
            Stick(shoulder[0], shoulder[1], end[0], end[1], ARM_WIDTH + 2 * grow)]


def arm_point(side, t):
    """A point on the arm's centre line, t=0 at the shoulder and t=1 at the paw."""
    return lerp((mx(SHOULDER[0], side), SHOULDER[1]), (mx(PAW[0], side), PAW[1]), t)


def trouser_leg(side, length, grow=FIT):
    """Shapes covering the leg from the hip to `length` (0–1) of the way to the ankle."""
    hip = (mx(HIP[0], side), HIP[1])
    ankle = (mx(ANKLE[0], side), ANKLE[1])
    end = lerp(hip, ankle, length)
    radius = LEG_WIDTH / 2 + grow
    return [Ellipse(hip[0], hip[1], radius),
            Stick(hip[0], hip[1], end[0], end[1], LEG_WIDTH + 2 * grow)]


def leg_point(side, t):
    return lerp((mx(HIP[0], side), HIP[1]), (mx(ANKLE[0], side), ANKLE[1]), t)


def foot_cover(side, grow=FIT):
    return foot(side, grow)


def arm_band(side, t0, t1, grow=FIT):
    """A flat-ended band over part of the arm, from t0 to t1 (0 = shoulder, 1 = paw)."""
    a, b = arm_point(side, t0), arm_point(side, t1)
    return Stick(a[0], a[1], b[0], b[1], ARM_WIDTH + 2 * grow)


def leg_band(side, t0, t1, grow=FIT):
    """A flat-ended band over part of the leg, from t0 to t1 (0 = hip, 1 = ankle): socks, boot shafts."""
    a, b = leg_point(side, t0), leg_point(side, t1)
    return Stick(a[0], a[1], b[0], b[1], LEG_WIDTH + 2 * grow)


def paw_cover(side, grow=FIT):
    """A circle over the paw: mittens, gloves."""
    return Ellipse(mx(PAW[0], side), PAW[1], ARM_WIDTH / 2 + grow)


def dress(waist_y, hem_y, hem_half, hem_drop=52, grow=FIT):
    """A sleeveless dress: the torso from the neck to `waist_y`, then a skirt flaring out to
    `hem_half` either side of centre at `hem_y`. The hem dips `hem_drop` in the middle.
    """
    lx, ly = torso_point(waist_y, LEFT, grow)
    rx, ry = torso_point(waist_y, RIGHT, grow)
    return Path("M %s %s L %s %s A %s %s 0 1 1 %s %s L %s %s Q %s %s %s %s Z" % (
        n(CENTER_X - hem_half), n(hem_y), n(lx), n(ly), n(TORSO["rx"] + grow), n(TORSO["ry"] + grow),
        n(rx), n(ry), n(CENTER_X + hem_half), n(hem_y), n(CENTER_X), n(hem_y + hem_drop),
        n(CENTER_X - hem_half), n(hem_y)))


def skirt(waist_y, hem_y, hem_half, hem_drop=40, grow=FIT):
    """A skirt on its own, from the waistline flaring to the hem. Keep `hem_y` at 1200 or more
    and `hem_half` at 240 or more so it covers the bottom of the torso.
    """
    lx, ly = torso_point(waist_y, LEFT, grow)
    rx, ry = torso_point(waist_y, RIGHT, grow)
    return Path("M %s %s Q %s %s %s %s L %s %s Q %s %s %s %s Z" % (
        n(lx), n(ly), n(CENTER_X), n(waist_y - 18), n(rx), n(ry), n(CENTER_X + hem_half), n(hem_y),
        n(CENTER_X), n(hem_y + hem_drop), n(CENTER_X - hem_half), n(hem_y)))
