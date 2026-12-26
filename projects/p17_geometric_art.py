"""Project 17 - Four-colour hexagon wall art."""
import argparse
import math
import _setup  # noqa: F401
from lab3d import circle, extrude, move, polygon_ngon, rounded_rect, save_3mf, save_stl

COLOURS = [("deep", "#0F766E"), ("bright", "#F59E0B"), ("light", "#F8FAFC")]


def build(size=120.0, cell=12.0, gap=0.8, base=1.6, raised=0.8, waves=2.2):
    """A cosine of the distance from the centre picks each tile's colour."""
    step = cell * math.cos(math.radians(30)) + gap
    row = step * math.sin(math.radians(60))
    n = int(size / row / 2) + 1
    groups = [[], [], []]
    for j in range(-n, n + 1):
        for i in range(-n, n + 1):
            x, y = i * step + (step / 2 if j % 2 else 0), j * row
            if max(abs(x), abs(y)) + cell / 2 > size / 2 - 2:
                continue
            wave = math.cos(math.hypot(x, y) / (size / 2) * math.pi * waves
                            + 3 * math.atan2(y, x))
            groups[min(2, int((wave + 1) * 1.5))].append(polygon_ngon(cell, 6, (x, y), 90))
    plate = extrude(rounded_rect(size, size, 6), base, holes=[circle(3.5, (0, size / 2 - 4))])
    return [("base", plate, "#111827")] + [
        (name, move(extrude(g, raised), (0, 0, base)), colour)
        for (name, colour), g in zip(COLOURS, groups) if g]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--size", type=float, default=120)
    ap.add_argument("--waves", type=float, default=2.2, help="try 1.0 to 5.0")
    a = ap.parse_args()
    parts = build(a.size, waves=a.waves)
    save_3mf(parts, "p17_geometric_art")
    for name, mesh, _ in parts:
        save_stl(mesh, f"p17_art_{name}", floating=True)
