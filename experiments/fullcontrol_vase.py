"""Experiment 6 - Design the path itself with FullControl: a rippled one-line vase.

    pip install fullcontrol         (Windows, Linux or a PRoot Linux on the phone)
    python experiments/fullcontrol_vase.py --plot

There is no solid model and no slicer here. The list of points IS the design. The script checks
the path and draws it. It does not write G-code for the K2 (see the chapter for the reasons).
"""
import argparse
import math


def path(radius=30, height=40, ripple=2.5, waves=9, layer=0.25, per_turn=240):
    """A spiral that rises continuously. Each turn shifts the ripple by half a wave."""
    turns = height / layer
    points = []
    for i in range(int(turns * per_turn) + 1):
        t = i / per_turn                                  # how many turns so far
        angle = 2 * math.pi * t
        phase = math.pi if int(t) % 2 else 0
        r = radius + ripple * math.sin(waves * angle + phase) * math.sin(math.pi * t / turns)
        points.append((r * math.cos(angle), r * math.sin(angle), layer * t))
    return points


def facts(points, width=0.6, layer=0.25):
    length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
    grams = length * width * layer / 1000 * 1.24
    size = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    rises = all(b[2] >= a[2] for a, b in zip(points, points[1:]))
    return {"points": len(points), "path_m": round(length / 1000, 2), "grams_pla": round(grams, 1),
            "size_mm": [round(s, 1) for s in size], "never_goes_down": rises}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plot", action="store_true", help="open FullControl's interactive 3D view")
    a = ap.parse_args()
    points = path()
    print(facts(points))
    if a.plot:
        import fullcontrol as fc
        steps = [fc.ExtrusionGeometry(area_model="rectangle", width=0.6, height=0.25)]
        steps += [fc.Point(x=x, y=y, z=z) for x, y, z in points]
        fc.transform(steps, "plot", fc.PlotControls(color_type="z_gradient", style="line"))
