"""Project 23 - Replacement control knob for a D-shaped shaft, built from measurements."""
import argparse
import math
import numpy as np
import _setup  # noqa: F401
from lab3d import box, circle, difference, extrude, intersection, move, save_stl, slot


def build(shaft=6.0, flat=4.5, bore_depth=12.0, d=26.0, height=17.0, grips=18, gap=0.15):
    """shaft: diameter. flat: thickness across the flat. Measure both with calipers."""
    a = np.linspace(0, 2 * math.pi, 180, endpoint=False)
    r = d / 2 - 0.7 + 0.7 * np.cos(grips * a)
    body = extrude([np.c_[r * np.cos(a), r * np.sin(a)]], height)
    pointer = move(extrude([slot((d * 0.15, 0), (d / 2 - 3, 0), 1.6)], 2), (0, 0, height - 0.8))
    bore = extrude([circle(shaft + 2 * gap)], bore_depth + 1)
    keep = box(shaft + 2, shaft + 2, 99, (-(shaft + 2) / 2 + flat - shaft / 2 + gap, 0), -5)
    return difference(body, pointer, move(intersection(bore, keep), (0, 0, -1)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--shaft", type=float, default=6.0)
    ap.add_argument("--flat", type=float, default=4.5)
    ap.add_argument("--diameter", type=float, default=26.0)
    a = ap.parse_args()
    save_stl(build(a.shaft, a.flat, d=a.diameter), "p23_replacement_knob")
