"""Project 6 - Storage tray split into compartments."""
import argparse
import _setup  # noqa: F401
from lab3d import difference, extrude, move, rounded_box, rounded_rect, save_stl


def build(length=120.0, width=80.0, height=25.0, cols=3, rows=2, wall=1.6, floor=1.2):
    cell_l = (length - wall * (cols + 1)) / cols
    cell_w = (width - wall * (rows + 1)) / rows
    if min(cell_l, cell_w) < 8:
        raise SystemExit("Compartments would be under 8 mm. Use fewer rows or columns.")
    pockets = []
    for c in range(cols):
        for r in range(rows):
            x = -length / 2 + wall + cell_l / 2 + c * (cell_l + wall)
            y = -width / 2 + wall + cell_w / 2 + r * (cell_w + wall)
            pockets.append(rounded_rect(cell_l, cell_w, 3, (x, y)))
    return difference(rounded_box(length, width, height, 4.5),
                      move(extrude(pockets, height), (0, 0, floor)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name, default in (("length", 120.0), ("width", 80.0), ("height", 25.0)):
        ap.add_argument(f"--{name}", type=float, default=default)
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--rows", type=int, default=2)
    a = ap.parse_args()
    save_stl(build(a.length, a.width, a.height, a.cols, a.rows), "p06_storage_tray")
