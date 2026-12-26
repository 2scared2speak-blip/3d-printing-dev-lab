"""Project 11 - Drawer bins that lock together with dovetails."""
import argparse
import _setup  # noqa: F401
from lab3d import box, difference, extrude, on_bed, rect, save_stl


def dovetail(x, y, depth, small, large):
    return [(x, y - small / 2), (x + depth, y - large / 2), (x + depth, y + large / 2),
            (x, y + small / 2)]


def build(nx=1, ny=1, unit=50.0, height=40.0, wall=1.6, floor=1.2, gap=0.25):
    length, width = nx * unit, ny * unit
    rows = [-width / 2 + unit * (i + 0.5) for i in range(ny)]
    tabs = [dovetail(length / 2 - gap, y, 3 + gap / 2, 8, 12) for y in rows]
    sockets = [dovetail(-length / 2 - 0.01, y, 3 + gap, 8 + 2 * gap, 12 + 2 * gap) for y in rows]
    body = extrude([rect(length - gap, width - gap)] + tabs, height, holes=sockets)
    pocket = box(length - gap - 2 * wall, width - gap - 2 * wall, height, z=floor)
    around = [box(10, 13 + 2 * wall, height * 2, (-length / 2 + 5 - 10 + 3 + gap + wall, y), -1)
              for y in rows]                       # keeps a full wall behind each socket
    return on_bed(difference(body, difference(pocket, *around)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--nx", type=int, default=2, help="length in 50 mm units")
    ap.add_argument("--ny", type=int, default=1, help="width in 50 mm units")
    ap.add_argument("--height", type=float, default=40)
    a = ap.parse_args()
    save_stl(build(a.nx, a.ny, height=a.height), f"p11_bin_{a.nx}x{a.ny}")
