"""Project 25 - Two-colour QR-code plaque."""
import argparse
import qrcode
import _setup  # noqa: F401
from lab3d import extrude, move, rect, rounded_rect, save_3mf, save_stl


def build(data="https://github.com/", module=2.0, base=2.0, raised=0.8, quiet=4):
    """quiet: the empty border, in modules. The QR standard asks for four."""
    code = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    code.add_data(data)
    code.make(fit=True)
    grid = code.get_matrix()
    n = len(grid)
    size = (n + 2 * quiet) * module
    squares = []
    for r, line in enumerate(grid):
        for c, dark in enumerate(line):
            if dark:                                   # 0.05 overlap: corners join cleanly
                squares.append(rect(module + 0.05, module + 0.05,
                                    ((c - (n - 1) / 2) * module, ((n - 1) / 2 - r) * module)))
    plate = extrude(rounded_rect(size, size, 4), base)
    return [("plate", plate, "#FFFFFF"),
            ("code", move(extrude(squares, raised), (0, 0, base)), "#000000")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", default="https://github.com/")
    ap.add_argument("--module", type=float, default=2.0, help="size of one square in mm")
    a = ap.parse_args()
    parts = build(a.data, a.module)
    save_3mf(parts, "p25_qr_plaque")
    for name, mesh, _ in parts:
        save_stl(mesh, f"p25_qr_{name}", floating=True)
