"""Project 13 - Wall rack for tools, with one hole per tool."""
import argparse
import _setup  # noqa: F401
from lab3d import circle, difference, extrude, move, on_bed, rotate, save_stl, union, upright


def build(holes=(8, 8, 10, 12, 16), depth=36.0, back=45.0, t=5.0, space=8.0, gap=0.6):
    """holes: tool diameters in mm. gap: extra room so tools drop in freely."""
    length = sum(holes) + space * (len(holes) + 1)
    x, cuts = space, []
    for d in holes:
        cuts.append(circle(d + gap, (x + d / 2, t + (depth - t) / 2 + 1)))
        x += d + space
    outline = [(0, 0), (length, 0), (length, depth), (0, depth)]
    shelf = extrude([outline], t, holes=cuts)
    plate = extrude([[(0, 0), (length, 0), (length, back), (0, back)]], t)
    plate = move(rotate(plate, 90, "x"), (0, t, 0))
    rib = upright(extrude([[(t - .5, t - .5), (depth - 4, t - .5), (t - .5, back - 8)]], 3))
    ribs = [move(rib, (x0, 0, 0)) for x0 in (0, length - 3)]
    screws = rotate(extrude([circle(4.5, (sx, back - 9)) for sx in (12, length - 12)], 40),
                    90, "x")
    body = difference(union(shelf, plate, *ribs), move(screws, (0, 20, 0)))
    return on_bed(rotate(body, 90, "x"))              # print with the wall plate on the bed


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--holes", type=float, nargs="+", default=[8, 8, 10, 12, 16])
    a = ap.parse_args()
    save_stl(build(tuple(a.holes)), "p13_tool_holder")
