"""Project 1 - Calibration cube with engraved axis letters."""
import argparse
import _setup  # noqa: F401
from lab3d import box, difference, extrude, move, rotate, save_stl, text_polys


def build(size=20.0, depth=0.6):
    cube = box(size, size, size)
    height = size * 0.5

    def letter(ch):
        return extrude(text_polys(ch, height, stroke=size * 0.08), depth + 1)
    top = move(letter("Z"), (0, 0, size - depth))
    front = rotate(letter("Y"), 90, "x")                       # stands up, faces -Y
    front = move(front, (0, -size / 2 + depth, size / 2))
    side = rotate(move(rotate(letter("X"), 90, "x"), (0, -size / 2 + depth, size / 2)), 90, "z")
    return difference(cube, top, front, side)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--size", type=float, default=20.0, help="edge length in mm")
    args = ap.parse_args()
    save_stl(build(args.size), "p01_calibration_cube")
