"""Capstone: a three-colour workshop sign."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lab3d import extrude, move, rounded_rect, save_3mf, save_stl, text_polys, text_width  # noqa: E402


def build(text="GARAGE", size=25.0, base=2.4, raised=0.8):
    """Return (name, mesh, colour) for each part. All parts share one origin."""
    length, width = text_width(text, size, stroke=3) + 34, size + 30
    if length > 250:
        raise ValueError(f"{length:.0f} mm is too long for the K2. Use smaller letters.")
    plate = extrude(rounded_rect(length, width, 7), base)
    border = extrude(rounded_rect(length - 6, width - 6, 5), raised,
                     holes=[rounded_rect(length - 11, width - 11, 3)])
    letters = extrude(text_polys(text, size, stroke=3), raised)
    return [("base", plate, "#1F2937"), ("border", move(border, (0, 0, base)), "#F97316"),
            ("text", move(letters, (0, 0, base)), "#FFFFFF")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--text", default="GARAGE")
    ap.add_argument("--size", type=float, default=25, help="letter height in mm")
    a = ap.parse_args()
    parts = build(a.text, a.size)
    save_3mf(parts, "garage_sign", ROOT / "exports")
    for name, mesh, _ in parts:
        save_stl(mesh, f"garage_sign_{name}", ROOT / "exports", floating=True)
