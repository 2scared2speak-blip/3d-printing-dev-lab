"""Project 19 - Hinged box that uses a piece of 1.75 mm filament as the hinge pin."""
import argparse
import _setup  # noqa: F401
from lab3d import circle, difference, extrude, move, on_bed, rounded_box, save_stl, union, upright


def half(length, width, height, first, wall=2.0, knuckle=7.0, pin=2.1, segments=5, gap=0.35):
    """One half, open side up. Knuckles first, first+2, ... belong to this half."""
    shell = difference(rounded_box(length, width, height, 3),
                       rounded_box(length - 2 * wall, width - 2 * wall, height, 2, z=wall))
    y, r = width / 2 + knuckle / 2 + gap, knuckle / 2       # hinge axis: y, z=height
    wall_y = width / 2 - 0.5
    web = [(wall_y, height - 10), (y + r * 0.7, height - r * 0.7), (y, height), (wall_y, height)]
    span = (length - 16) / segments
    parts = []
    for i in range(first, segments, 2):
        x0 = -length / 2 + 8 + i * span + gap / 2
        profile = extrude([circle(knuckle, (y, height)), web], span - gap)
        parts.append(move(upright(profile), (x0, 0, 0)))
    hole = move(upright(extrude([circle(pin, (y, height), 24)], length)), (-length / 2, 0, 0))
    return difference(union(shell, *parts), hole)


def build(length=80.0, width=50.0, base_h=22.0, lid_h=10.0):
    return half(length, width, base_h, 0), half(length, width, lid_h, 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--length", type=float, default=80)
    ap.add_argument("--width", type=float, default=50)
    a = ap.parse_args()
    base, lid = build(a.length, a.width)
    save_stl(on_bed(base), "p19_hinged_base")
    save_stl(on_bed(lid), "p19_hinged_lid")
