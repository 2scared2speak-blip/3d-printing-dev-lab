"""Project 4 - Desk cable organizer with snap-in channels."""
import argparse
import _setup  # noqa: F401
from lab3d import box, cylinder, difference, move, rotate, rounded_box, save_stl


def build(cables=5, cable_d=5.0, width=22.0, wall=3.5, floor=3.0):
    pitch = cable_d + wall
    length = cables * pitch + wall
    height = floor + cable_d * 0.92          # the channel stays open at the top
    body = rounded_box(length, width, height, 3)
    cutters = []
    for i in range(cables):
        x = -length / 2 + wall + cable_d / 2 + i * pitch
        channel = rotate(cylinder(cable_d, width + 2, z=-width / 2 - 1), 90, "x")
        cutters.append(move(channel, (x, 0, floor + cable_d / 2)))
        cutters.append(box(cable_d * 0.72, width + 2, cable_d, (x, 0), floor + cable_d / 2))
    return difference(body, *cutters)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cables", type=int, default=5)
    ap.add_argument("--diameter", type=float, default=5.0, help="cable diameter in mm")
    a = ap.parse_args()
    save_stl(build(a.cables, a.diameter), "p04_cable_organizer")
