"""Experiment 3 - Curved (non-planar) top layers, as a picture and a collision check.

    python experiments/nonplanar_view.py --amplitude 1.5 --wavelength 40

Shows how a wavy surface looks with flat layers and with curved layers, and calculates whether
a nozzle of a given shape could follow the curve. SIMULATION ONLY: no G-code is produced.
"""
import argparse
import math
from pathlib import Path

import numpy as np


def surface(x, amplitude, wavelength, base=6.0):
    return base + amplitude * np.sin(2 * math.pi * x / wavelength)


def max_slope(amplitude, wavelength):
    """Steepest angle of the sine wave in degrees."""
    return math.degrees(math.atan(2 * math.pi * amplitude / wavelength))


def clearance(x, z, cone_degrees, flat_radius=0.5):
    """Return (tip, cone): how deep the flat nozzle tip digs into the slope, and the smallest
    gap between the nozzle's cone and the surface once the nozzle is lifted by that amount.

    cone_degrees is measured from the bed up to the side of the nozzle.
    """
    distance = np.abs(x[:, None] - x[None, :])
    rise = z[None, :] - z[:, None]
    under_tip = distance <= flat_radius + abs(x[1] - x[0])      # include the next sample
    tip = float(np.where(under_tip, rise, 0).max())
    side = tip + np.maximum(0, distance - flat_radius) * math.tan(math.radians(cone_degrees))
    return tip, float(np.where(under_tip, np.inf, side - rise).min())


def stair_error(amplitude, wavelength, layer=0.2):
    """Largest gap between the real surface and flat layers (flat) or curved ones (0 in theory)."""
    x = np.linspace(0, wavelength, 4000)
    z = surface(x, amplitude, wavelength)
    return float(np.abs(z - np.floor(z / layer) * layer).max())


def drawing(amplitude, wavelength, layer=0.4, width=100):
    x = np.linspace(0, width, 400)
    top = surface(x, amplitude, wavelength)
    parts = []

    def row(offset, title, lines):
        parts.append(f'<text x="20" y="{offset - 118}" font-size="15" fill="#1e293b" '
                     f'font-family="sans-serif">{title}</text>')
        for px, pz, color in lines:
            points = " ".join(f"{20 + a * 7:.1f},{offset - b * 12:.1f}" for a, b in zip(px, pz))
            parts.append(f'<polyline points="{points}" stroke="{color}" stroke-width="2.4"/>')
    flat = []
    for z in np.arange(layer, top.max(), layer):
        inside = top >= z
        edges = np.flatnonzero(np.diff(np.r_[0, inside, 0]))
        flat += [(x[a:b], np.full(b - a, z), "#1e3a5f") for a, b in zip(edges[::2], edges[1::2])]
    row(130, "Flat layers: steps on every slope", flat)
    core = np.arange(layer, max(top.min() - 3 * layer, 1.5 * layer), layer)
    curved = [(x, np.full_like(x, z), "#1e3a5f") for z in core]
    curved += [(x, core[-1] + (top - core[-1]) * k / 5, "#f59e0b") for k in range(1, 6)]
    row(290, "Flat core, curved top layers: smooth surface, varying thickness", curved)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 740 310" fill="none">{"".join(parts)}</svg>'


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--amplitude", type=float, default=1.5)
    ap.add_argument("--wavelength", type=float, default=40)
    ap.add_argument("--cone", type=float, default=30,
                    help="free angle around YOUR nozzle, measured with a protractor")
    ap.add_argument("-o", "--output", type=Path, default=Path("nonplanar.svg"))
    a = ap.parse_args()
    x = np.linspace(0, 2 * a.wavelength, 800)
    tip, gap = clearance(x, surface(x, a.amplitude, a.wavelength), a.cone)
    print(f"Steepest slope: {max_slope(a.amplitude, a.wavelength):.1f} degrees")
    print(f"Step error with flat 0.2 mm layers: up to {stair_error(a.amplitude, a.wavelength):.2f} mm")
    print(f"Nozzle cone of {a.cone:g} degrees: " + ("follows the curve" if gap > -0.02 else
                                                  f"COLLIDES by {-gap:.2f} mm"))
    print(f"The flat nozzle tip digs in {tip:.2f} mm on the slope; keep that below the layer height")
    a.output.write_text(drawing(a.amplitude, a.wavelength), encoding="utf-8")
    print("Wrote", a.output)
