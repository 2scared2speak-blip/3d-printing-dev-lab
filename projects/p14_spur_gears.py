"""Project 14 - A matched pair of involute spur gears."""
import argparse
import _setup  # noqa: F401
from lab3d import circle, extrude, gear_outline, save_stl


def build(module=2.0, teeth=24, bore=5.3, thickness=8.0):
    lighten = []
    root = module * teeth / 2 - 1.25 * module
    if root > 16:                                     # weight-saving holes on bigger gears
        ring, size = (root + bore) / 2 + 0.5, root * 0.42
        lighten = [circle(size, (ring * x, ring * y)) for x, y in
                   ((1, 0), (0.5, 0.866), (-0.5, 0.866), (-1, 0), (-0.5, -0.866), (0.5, -0.866))]
    return extrude([gear_outline(module, teeth)], thickness, holes=[circle(bore)] + lighten)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--module", type=float, default=2.0)
    ap.add_argument("--teeth", type=int, nargs=2, default=(24, 12))
    ap.add_argument("--bore", type=float, default=5.3)
    a = ap.parse_args()
    for z in a.teeth:
        save_stl(build(a.module, z, a.bore), f"p14_gear_{z}t")
    print(f"Centre distance: {a.module * sum(a.teeth) / 2:.2f} mm, "
          f"ratio {a.teeth[0] / a.teeth[1]:.2f}:1")
