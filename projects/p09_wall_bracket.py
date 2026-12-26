"""Project 9 - Adjustable wall bracket: two slotted angles joined by M5 bolts."""
import argparse
import _setup  # noqa: F401
from lab3d import circle, difference, extrude, on_bed, rotate, move, save_stl, slot


def angle(leg_a, leg_b, width, t, a_cut, b_cut):
    """An L-shaped part lying on its side. a_cut/b_cut are outlines (along, across)."""
    outline = [(0, 0), (leg_b, 0), (leg_b, t), (t + 8, t), (t, t + 8), (t, leg_a), (0, leg_a)]
    part = extrude([outline], width)
    # Cutters start flat, then turn to pass through leg A (faces X) and leg B (faces Y).
    through_a = move(rotate(extrude(a_cut, 60), -90, "y"), (30, 0, 0))
    through_b = rotate(extrude(b_cut, 60), 90, "x")
    through_b = move(through_b, (0, 30, 0))
    return on_bed(difference(part, through_a, through_b))


def build(width=30.0, t=6.0, leg=70.0, bolt=5.5):
    mid = width / 2
    # rotate(-90, y) sends outline x -> Z and keeps y -> Y; rotate(90, x) keeps x and sends y -> Z
    screws = [circle(bolt, (mid, y)) for y in (28, leg - 12)]
    adjust = [slot((24, mid), (leg - 10, mid), bolt)]
    wall_part = angle(leg, leg, width, t, screws, adjust)
    arm_holes = [circle(bolt, (x, mid)) for x in (28, leg - 12)]
    arm_slot = [slot((mid, 24), (mid, leg - 10), bolt)]
    arm_part = angle(leg, leg, width, t, arm_slot, arm_holes)
    return wall_part, arm_part


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--leg", type=float, default=70)
    ap.add_argument("--width", type=float, default=30)
    a = ap.parse_args()
    wall_part, arm_part = build(a.width, leg=a.leg)
    save_stl(wall_part, "p09_bracket_wall")
    save_stl(arm_part, "p09_bracket_arm")
