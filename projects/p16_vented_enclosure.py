"""Project 16 - Enclosure with a honeycomb of ventilation holes."""
import argparse
import math
import _setup  # noqa: F401
from lab3d import (difference, extrude, move, polygon_ngon, rotate, rounded_box, rounded_rect,
                   save_stl, union)


def honeycomb(length, width, cell=6.0, web=1.8):
    """Hexagon outlines that fill a length x width rectangle, centred on the origin."""
    step = cell * math.cos(math.radians(30)) + web
    row = step * math.sin(math.radians(60))
    ny, out = int((width - cell) / 2 / row), []
    for j in range(-ny, ny + 1):
        shift = step / 2 if j % 2 else 0
        nx = int(length / step) + 1
        for i in range(-nx, nx + 1):
            x = i * step + shift
            if abs(x) + cell / 2 <= length / 2:
                out.append(polygon_ngon(cell, 6, (x, j * row), angle=90))
    return out


def build(inner=(90, 65, 30), wall=2.4, floor=2.0, gap=0.25):
    il, iw, ih = inner
    ol, ow, oh = il + 2 * wall, iw + 2 * wall, ih + floor
    base = difference(rounded_box(ol, ow, oh, 4), rounded_box(il, iw, ih + 1, 2, z=floor))
    side = rotate(extrude(honeycomb(il - 12, ih - 10), ow + 10), 90, "x")
    base = difference(base, move(side, (0, ow / 2 + 5, floor + ih / 2)))
    rim = extrude(rounded_rect(il - 2 * gap, iw - 2 * gap, 2), 5.5,
                  holes=[rounded_rect(il - 2 * gap - 3.2, iw - 2 * gap - 3.2, 1)])
    lid = union(rounded_box(ol, ow, 2.0, 4), move(rim, (0, 0, 1.5)))
    vents = extrude(honeycomb(il - 18, iw - 18), 6)
    return base, difference(lid, move(vents, (0, 0, -1)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inner", type=float, nargs=3, default=(90, 65, 30), metavar=("L", "W", "H"))
    a = ap.parse_args()
    base, lid = build(tuple(a.inner))
    save_stl(base, "p16_vented_base")
    save_stl(lid, "p16_vented_lid")
