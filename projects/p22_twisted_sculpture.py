"""Project 22 - Twisted star sculpture (or vase, with the slicer's spiral mode)."""
import argparse
import math
import numpy as np
import _setup  # noqa: F401
from lab3d import loft, save_stl


def build(height=110.0, radius=32.0, lobes=6, twist=120.0, points=180, layers=110):
    a = np.linspace(0, 2 * math.pi, points, endpoint=False)
    outlines, heights = [], np.linspace(0, height, layers)
    for z in heights:
        t = z / height
        swell = 0.75 + 0.35 * math.sin(math.pi * (0.15 + 0.8 * t))     # narrow, wide, narrow
        r = radius * swell * (1 + 0.13 * np.cos(lobes * a))
        turn = math.radians(twist) * t
        outlines.append(np.c_[r * np.cos(a + turn), r * np.sin(a + turn)])
    return loft(outlines, heights)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lobes", type=int, default=6)
    ap.add_argument("--twist", type=float, default=120)
    ap.add_argument("--height", type=float, default=110)
    a = ap.parse_args()
    save_stl(build(a.height, lobes=a.lobes, twist=a.twist), "p22_twisted_sculpture")
