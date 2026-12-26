"""Project 2 - Personalised desk or door nameplate."""
import argparse
import _setup  # noqa: F401
from lab3d import (circle, extrude, move, rounded_rect, save_3mf, save_stl, text_polys,
                   text_width, union)


def build(text="MAKER", size=16.0, base=3.0, raised=1.2, margin=9.0, holes=True):
    """Return (plate, lettering) as two aligned solids."""
    length = text_width(text, size, stroke=2) + 2 * margin + (12 if holes else 0)
    width = size + 2 * margin
    cut = [circle(4, (s * (length / 2 - 6), 0)) for s in (-1, 1)] if holes else []
    plate = extrude(rounded_rect(length, width, 5), base, holes=cut)
    letters = move(extrude(text_polys(text, size, stroke=2), raised), (0, 0, base))
    return plate, letters


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--text", default="MAKER")
    ap.add_argument("--size", type=float, default=16, help="letter height in mm")
    ap.add_argument("--no-holes", action="store_true")
    a = ap.parse_args()
    plate, letters = build(a.text, a.size, holes=not a.no_holes)
    save_stl(union(plate, letters), "p02_nameplate")
    save_3mf([("plate", plate, "#1F2937"), ("letters", letters, "#F59E0B")], "p02_nameplate")
