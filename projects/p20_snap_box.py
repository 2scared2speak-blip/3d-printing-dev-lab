"""Project 20 - Snap-fit box: flexible hooks on the lid click into windows in the base."""
import argparse
import _setup  # noqa: F401
from lab3d import box, difference, extrude, move, rounded_box, save_stl, union, upright


def strain_percent(thickness, deflection, length):
    """Peak bending strain of a cantilever hook: 1.5 * t * y / L^2, as a percentage."""
    return 150 * thickness * deflection / length ** 2


def build(inner=(60, 40, 25), wall=2.4, arm_t=1.6, arm_l=14.0, hook=1.0, arm_w=10.0, gap=0.3):
    il, iw, ih = inner
    ol, ow = il + 2 * wall, iw + 2 * wall
    base = difference(rounded_box(ol, ow, ih + 2, 3), rounded_box(il, iw, ih + 1, 1.5, z=2))
    # Hook profile (distance from inner wall, height above the lid plate), printed arm-up.
    top = arm_l
    side = [(0, -0.5), (arm_t, -0.5), (arm_t, top - 4), (arm_t + hook, top - 3),
            (arm_t + hook, top - 2.2), (arm_t, top), (0, top)]
    arm = move(upright(extrude([side], arm_w)), (-arm_w / 2, iw / 2 - gap - arm_t, 2))
    other = arm.copy()
    other.apply_transform([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    lid = union(rounded_box(ol, ow, 2, 3), arm, other)
    # When closed, a point h above the lid plate sits h below the rim of the base.
    window = box(arm_w + 1.0, ow + 2, 3.8, z=(ih + 2) - top + 0.4)
    keep = box(il + 10, iw - 0.5, 99, z=-1)                # cut only the walls, not the middle
    return difference(base, difference(window, keep)), lid


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inner", type=float, nargs=3, default=(60, 40, 25), metavar=("L", "W", "H"))
    a = ap.parse_args()
    base, lid = build(tuple(a.inner))
    save_stl(base, "p20_snap_base")
    save_stl(lid, "p20_snap_lid")
    print(f"Hook strain while closing: {strain_percent(1.6, 1.0, 14.0):.1f} %")
