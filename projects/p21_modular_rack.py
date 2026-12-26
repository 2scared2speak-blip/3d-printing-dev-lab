"""Project 21 - Stackable rack module for small boards and network gear."""
import argparse
import _setup  # noqa: F401
from lab3d import circle, difference, extrude, move, rounded_rect, save_stl, slot, union


def build(length=130.0, width=100.0, height=50.0, post=14.0, plate=3.0, peg=8.0, gap=0.25):
    corners = [(sx * (length - post) / 2, sy * (width - post) / 2)
               for sx in (-1, 1) for sy in (-1, 1)]
    vents = [slot((x, -width / 2 + 24), (x, width / 2 - 24), 5)
             for x in range(int(-length / 2 + 26), int(length / 2 - 25), 11)]
    floor = extrude(rounded_rect(length, width, 4), plate, holes=vents)
    posts = extrude([rounded_rect(post, post, 3, c) for c in corners], height)
    pegs = move(extrude([circle(peg, c) for c in corners], 5.5), (0, 0, height - 0.5))
    sockets = extrude([circle(peg + 2 * gap, c) for c in corners], 6.0)
    return difference(union(floor, posts, pegs), move(sockets, (0, 0, -0.5)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--length", type=float, default=130)
    ap.add_argument("--width", type=float, default=100)
    ap.add_argument("--height", type=float, default=50)
    a = ap.parse_args()
    save_stl(build(a.length, a.width, a.height), "p21_rack_module")
