"""Project 24 - Hand-cranked gear demonstrator: five parts that work together."""
import argparse
import _setup  # noqa: F401
from lab3d import circle, cylinder, extrude, gear_outline, move, rounded_box, save_stl, union


def build(module=2.5, big=24, small=12, post=8.0, gap=0.25, thickness=8.0):
    """Return {name: (mesh, position when assembled)}."""
    distance = module * (big + small) / 2 + 0.2          # a touch of extra room for print error
    base_t, r_big = 4.0, module * big / 2
    base = union(rounded_box(distance + 2 * r_big, 2 * r_big * 0.7, base_t, 8,
                             (distance / 2, 0)),
                 cylinder(post + 6, 1.5, z=base_t - 0.5), cylinder(post, thickness + 6, z=base_t - 0.5),
                 cylinder(post + 6, 1.5, (distance, 0), base_t - 0.5),
                 cylinder(post, thickness + 6, (distance, 0), base_t - 0.5))
    bore = circle(post + 2 * gap)
    crank_at = (r_big * 0.68, 0)
    big_gear = extrude([gear_outline(module, big)], thickness,
                       holes=[bore, circle(6 + 0.2, crank_at)])
    small_gear = extrude([gear_outline(module, small)], thickness, holes=[bore])
    handle = union(cylinder(12, 18), cylinder(6, 18 + thickness - 0.5))
    cap = extrude([circle(post + 6)], 4.0, holes=[circle(post + 0.1)])
    z = base_t + 1.0 + 0.3
    return {"base": (base, (0, 0, 0)), "gear_big": (big_gear, (0, 0, z)),
            "gear_small": (small_gear, (distance, 0, z)), "handle": (handle, None),
            "cap_print_two": (cap, (0, 0, z + thickness + 0.3))}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gap", type=float, default=0.25, help="bearing clearance in mm")
    a = ap.parse_args()
    for name, (mesh, _) in build(gap=a.gap).items():
        save_stl(move(mesh, (0, 0, 0)), f"p24_{name}")
