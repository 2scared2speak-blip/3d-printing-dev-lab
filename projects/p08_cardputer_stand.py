"""Project 8 - Desk stand for the M5Stack Cardputer ADV (84.0 x 54.0 x 19.6 mm)."""
import argparse
import math
import _setup  # noqa: F401
from lab3d import box, difference, extrude, on_bed, save_stl, upright


def build(tilt=40.0, device=(84.0, 54.0, 19.6), support=42.0, lip=9.0, wall=4.0, opening=52.0):
    """tilt: angle of the screen above the desk. opening: gap in the front lip."""
    a = math.radians(tilt)
    along, normal = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    corner = (0.0, 6.0)                                  # the device's lower front edge
    rear = (corner[0] + support * along[0], corner[1] + support * along[1])
    lip_in = (corner[0] + lip * normal[0], corner[1] + lip * normal[1])
    lip_out = (lip_in[0] - wall * along[0], lip_in[1] - wall * along[1])
    side = [(lip_out[0], 0), (rear[0] + 6, 0), (rear[0] + 6, rear[1] - 4), rear,
            corner, lip_in, lip_out]
    width = device[0] + 6
    wedge = upright(extrude([side], width))
    gap = box(opening, 40, 60, (width / 2, corner[0] - 20.01), corner[1])
    return on_bed(difference(wedge, gap))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tilt", type=float, default=40)
    a = ap.parse_args()
    save_stl(build(a.tilt), "p08_cardputer_stand")
