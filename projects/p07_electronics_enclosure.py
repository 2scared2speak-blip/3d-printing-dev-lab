"""Project 7 - Parametric electronics enclosure: a box with standoffs and a press-fit lid."""
import argparse
import _setup  # noqa: F401
from lab3d import (box, circle, difference, extrude, move, rounded_box, rounded_rect, save_stl,
                   union)


def build(inner=(70, 50, 28), holes=(58, 38), wall=2.4, floor=2.0, standoff=5.0,
          screw=2.6, port=(12, 7), gap=0.25):
    """inner: space inside. holes: spacing of the board's mounting holes. gap: lid clearance."""
    il, iw, ih = inner
    ol, ow = il + 2 * wall, iw + 2 * wall
    shell = difference(rounded_box(ol, ow, ih + floor, 4),
                       rounded_box(il, iw, ih + 1, 2, z=floor))
    centers = [(sx * holes[0] / 2, sy * holes[1] / 2) for sx in (-1, 1) for sy in (-1, 1)]
    posts = extrude([circle(6.5, c) for c in centers], standoff + 0.5,
                    holes=[circle(screw, c) for c in centers])
    base = union(shell, move(posts, (0, 0, floor - 0.5)))
    base = difference(base, box(wall * 4, port[0], port[1], (ol / 2, 0), floor + standoff))
    rim = extrude(rounded_rect(il - 2 * gap, iw - 2 * gap, 2), 5.5,
                  holes=[rounded_rect(il - 2 * gap - 3.2, iw - 2 * gap - 3.2, 1)])
    lid = union(rounded_box(ol, ow, 2.0, 4), move(rim, (0, 0, 1.5)))
    return base, lid


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inner", type=float, nargs=3, default=(70, 50, 28), metavar=("L", "W", "H"))
    ap.add_argument("--holes", type=float, nargs=2, default=(58, 38), metavar=("X", "Y"))
    a = ap.parse_args()
    base, lid = build(tuple(a.inner), tuple(a.holes))
    save_stl(base, "p07_enclosure_base")
    save_stl(lid, "p07_enclosure_lid")
