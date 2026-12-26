"""Project 18 - Soft bumper case for the M5Stack Cardputer ADV."""
import argparse
import _setup  # noqa: F401
from lab3d import box, difference, rounded_box, save_stl


def build(device=(84.0, 54.0, 19.6), gap=0.3, wall=2.4, back=1.6, lip=0.8, corner=14.0):
    """Corners are protected; the middle of every side stays open for ports and keys."""
    dl, dw, dh = (d + 2 * gap for d in device)
    dh = device[2] + gap
    ol, ow, oh = dl + 2 * wall, dw + 2 * wall, back + dh + 1.2
    case = rounded_box(ol, ow, oh, 5)
    pocket = rounded_box(dl, dw, dh, 3, z=back)
    front = rounded_box(dl - 2 * lip, dw - 2 * lip, 5, 3, z=back + dh - 1)
    long_open = box(ol - 2 * corner, ow + 2, oh, z=back + 4)
    short_open = box(ol + 2, ow - 2 * corner, oh, z=back + 4)
    window = rounded_box(dl - 24, dw - 24, back + 2, 4, z=-1)      # saves material
    return difference(case, pocket, front, long_open, short_open, window)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--gap", type=float, default=0.3)
    a = ap.parse_args()
    save_stl(build(gap=a.gap), "p18_cardputer_case")
