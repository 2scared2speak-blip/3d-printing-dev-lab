"""Project 12 - Gridfinity-compatible bin (42 mm grid, 7 mm height units)."""
import argparse
import _setup  # noqa: F401
from lab3d import difference, extrude, loft, move, on_bed, rounded_rect, save_stl, union

GRID, BIN, UNIT = 42.0, 41.5, 7.0
# Foot profile from the bottom up: (height, side, corner radius). The full profile ends at
# 4.75 mm and 41.5 mm. Stopping 0.02 mm lower keeps its rim inside the body, so the
# boolean engines never have to decide between two surfaces in exactly the same place.
FOOT = [(0.0, 35.6, 0.8), (0.8, 37.2, 1.6), (2.6, 37.2, 1.6), (4.73, 41.46, 3.73)]


def build(nx=2, ny=1, nz=4, cols=2, wall=1.2):
    length, width = nx * GRID - 0.5, ny * GRID - 0.5
    foot = loft([rounded_rect(s, s, r) for _, s, r in FOOT], [h for h, _, _ in FOOT])
    feet = [move(foot, ((i - (nx - 1) / 2) * GRID, (j - (ny - 1) / 2) * GRID, 0))
            for i in range(nx) for j in range(ny)]
    top = nz * UNIT
    body = move(extrude(rounded_rect(length, width, 3.75), top - 4.7), (0, 0, 4.7))
    cell = (length - wall * (cols + 1)) / cols
    pockets = [rounded_rect(cell, width - 2 * wall, 2.55,
                            (-length / 2 + wall + cell / 2 + c * (cell + wall), 0))
               for c in range(cols)]
    return on_bed(difference(union(body, *feet), move(extrude(pockets, top), (0, 0, UNIT))))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--nx", type=int, default=2)
    ap.add_argument("--ny", type=int, default=1)
    ap.add_argument("--nz", type=int, default=4, help="height in 7 mm units")
    ap.add_argument("--cols", type=int, default=2)
    a = ap.parse_args()
    save_stl(build(a.nx, a.ny, a.nz, a.cols), "p12_gridfinity_bin")
