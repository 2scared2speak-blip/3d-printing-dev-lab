"""Project 15 - Screw-top container with a mathematically generated thread."""
import argparse
import _setup  # noqa: F401
from lab3d import cylinder, difference, move, on_bed, save_stl, thread, union


def build(inner_d=40.0, height=45.0, wall=2.4, pitch=4.0, depth=1.6, gap=0.35, neck=12.0):
    """gap: radial clearance between the two threads. Raise it if the lid is tight."""
    thread_d = inner_d + 2 * wall + 2 * depth
    outer = thread_d + 2 * wall + 2 * gap
    jar = union(cylinder(outer, height), thread(thread_d, neck + 1, pitch, depth)
                .apply_translation((0, 0, height - 1)))
    jar = difference(jar, cylinder(inner_d, height + neck, z=2.0))
    lid = cylinder(outer, neck + 3.0, sections=10)        # ten flats make it easy to grip
    cutter = move(thread(thread_d + 2 * gap, neck + 4, pitch, depth), (0, 0, 2.4))
    entry = cylinder(thread_d + 2 * gap, 3, z=neck + 1.5)
    return on_bed(jar), on_bed(difference(lid, cutter, entry))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inner", type=float, default=40, help="inside diameter in mm")
    ap.add_argument("--height", type=float, default=45)
    ap.add_argument("--gap", type=float, default=0.35)
    a = ap.parse_args()
    jar, lid = build(a.inner, a.height, gap=a.gap)
    save_stl(jar, "p15_jar")
    save_stl(lid, "p15_lid")
