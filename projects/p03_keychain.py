"""Project 3 - Keychain tag."""
import argparse
import _setup  # noqa: F401
from lab3d import circle, extrude, move, rounded_rect, save_stl, text_polys, text_width, union


def build(text="K2 LAB", size=9.0, thickness=2.4, raised=0.8, ring=5.0):
    stroke, tab = 1.3, ring + 5
    length = text_width(text, size, stroke) + 10 + tab
    width = size + 8
    hole = circle(ring, (-length / 2 + ring / 2 + 3.5, 0))
    tag = extrude(rounded_rect(length, width, width / 3), thickness, holes=[hole])
    letters = extrude(text_polys(text, size, stroke, center=(tab / 2 - 1, 0)), raised + 0.4)
    return union(tag, move(letters, (0, 0, thickness - 0.4)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--text", default="K2 LAB")
    a = ap.parse_args()
    save_stl(build(a.text), "p03_keychain")
