"""Project 5 - Phone stand, printed on its side so it needs no supports."""
import argparse
import math
import _setup  # noqa: F401
from lab3d import box, difference, extrude, on_bed, save_stl, slot


def build(phone=12.0, width=70.0, rest=95.0, angle=68.0, t=5.0, cable=14.0):
    """phone: thickness including the case. angle: lean of the back rest in degrees."""
    a = math.radians(angle)
    foot = phone + t                                    # where the back rest meets the base
    top = (foot + rest * math.cos(a), rest * math.sin(a))
    mid = (foot + 0.6 * rest * math.cos(a), 0.6 * rest * math.sin(a))
    rear = (foot + rest * math.cos(a) + 25, 0)
    profile = [slot((0, 0), rear, t), slot((0, 0), (0, 15), t),
               slot((foot, 0), top, t), slot(mid, rear, t)]
    stand = extrude(profile, width)
    notch = box(phone + t, 30, cable, (phone / 2 - t / 2, 10 - t), (width - cable) / 2)
    return on_bed(difference(stand, notch))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--phone", type=float, default=12, help="phone thickness with case, mm")
    ap.add_argument("--angle", type=float, default=68)
    a = ap.parse_args()
    save_stl(build(a.phone, angle=a.angle), "p05_phone_stand")
