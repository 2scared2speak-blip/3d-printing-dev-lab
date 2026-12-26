"""Project 10 - Three-colour sign for the CFS."""
import argparse
import _setup  # noqa: F401
from lab3d import extrude, move, rounded_rect, save_3mf, save_stl, text_polys, text_width


def build(text="WORKSHOP", size=16.0, base=2.4, raised=1.0):
    """Return [(name, mesh, colour)]. Every part keeps the same origin."""
    length = text_width(text, size, stroke=2.2) + 30
    width = size + 26
    plate = extrude(rounded_rect(length, width, 6), base)
    border = extrude(rounded_rect(length - 5, width - 5, 4), raised,
                     holes=[rounded_rect(length - 10, width - 10, 2)])
    letters = extrude(text_polys(text, size, stroke=2.2), raised)
    return [("base", plate, "#1E3A5F"), ("border", move(border, (0, 0, base)), "#F97316"),
            ("text", move(letters, (0, 0, base)), "#FFFFFF")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--text", default="WORKSHOP")
    a = ap.parse_args()
    parts = build(a.text)
    save_3mf(parts, "p10_multicolor_sign")
    for name, mesh, _ in parts:                        # the STL route needs one file per colour
        save_stl(mesh, f"p10_sign_{name}", floating=True)
