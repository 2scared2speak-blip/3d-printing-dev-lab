"""Build every model of this project into exports/."""
import argparse
from pathlib import Path

import numpy as np
import trimesh

EXPORTS = Path(__file__).resolve().parents[1] / "exports"


def tray(length=60, width=40, height=25, wall=1.6):
    """An open tray. Replace this function with your own part."""
    if min(length, width) <= 2 * wall or height <= wall or wall < 0.8:
        raise ValueError("sizes are too small for the wall thickness")
    outer = np.array([(0, 0), (length, 0), (length, width), (0, width)], float)
    inner = np.array([(wall, wall), (length - wall, wall), (length - wall, width - wall),
                      (wall, width - wall)], float)
    rings = [(outer, 0), (outer, height), (inner, height), (inner, wall)]    # from below to inside
    points = [(x, y, z) for ring, z in rings for x, y in ring]
    faces = [(0, 2, 1), (0, 3, 2), (12, 13, 14), (12, 14, 15)]               # underside, inner floor
    for r in range(3):                                                       # sides between the rings
        for i in range(4):
            a, b = 4 * r + i, 4 * r + (i + 1) % 4
            faces += [(a, b, b + 4), (a, b + 4, a + 4)]
    return trimesh.Trimesh(points, faces)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--length", type=float, default=60)
    ap.add_argument("--width", type=float, default=40)
    ap.add_argument("--height", type=float, default=25)
    a = ap.parse_args()
    EXPORTS.mkdir(exist_ok=True)
    mesh = tray(a.length, a.width, a.height)
    mesh.export(EXPORTS / "tray.stl")
    print("tray.stl", mesh.extents.round(2), "watertight:", mesh.is_watertight)
