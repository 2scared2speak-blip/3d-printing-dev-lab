"""Experiment 4 - Topology optimisation: let physics decide where the material goes.

    python experiments/topology.py --nx 48 --ny 24 --share 0.45

A plate is fixed on the left and pulled down at the right edge. Material moves step by step to
where it carries load (the SIMP method, after Sigmund's well-known 99-line program, 2001).
The result is a shape study, NOT a certified structural part.
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab3d import extrude, save_stl  # noqa: E402


def element_stiffness(nu=0.3):
    """Stiffness of one square plane-stress element."""
    k = np.array([1 / 2 - nu / 6, 1 / 8 + nu / 8, -1 / 4 - nu / 12, -1 / 8 + 3 * nu / 8,
                  -1 / 4 + nu / 12, -1 / 8 - nu / 8, nu / 6, 1 / 8 - 3 * nu / 8])
    order = [[0, 1, 2, 3, 4, 5, 6, 7], [1, 0, 7, 6, 5, 4, 3, 2], [2, 7, 0, 5, 6, 3, 4, 1],
             [3, 6, 5, 0, 7, 2, 1, 4], [4, 5, 6, 7, 0, 1, 2, 3], [5, 4, 3, 2, 1, 0, 7, 6],
             [6, 3, 4, 1, 2, 7, 0, 5], [7, 2, 1, 4, 3, 6, 5, 0]]
    return k[np.array(order)] / (1 - nu ** 2)


def optimise(nx=48, ny=24, share=0.45, power=3, radius=1.6, steps=30):
    """Return (density map, list of compliance values). Lower compliance means stiffer."""
    ke = element_stiffness()
    ex, ey = np.meshgrid(np.arange(nx), np.arange(ny), indexing="ij")
    n1 = (ny + 1) * ex + ey
    n2 = n1 + ny + 1
    dof = np.stack([2 * n1 + 2, 2 * n1 + 3, 2 * n2 + 2, 2 * n2 + 3, 2 * n2, 2 * n2 + 1,
                    2 * n1, 2 * n1 + 1], -1)
    size = 2 * (nx + 1) * (ny + 1)
    load = np.zeros(size)
    load[2 * ((ny + 1) * nx + ny // 2) + 1] = -1
    free = np.arange(2 * (ny + 1), size)                  # the left edge is held
    r = int(np.ceil(radius)) - 1
    shifts = [(i, j, radius - np.hypot(i, j)) for i in range(-r - 1, r + 2)
              for j in range(-r - 1, r + 2) if radius > np.hypot(i, j)]

    def smooth(a):                                        # avoids checkerboard patterns
        total, weight = np.zeros_like(a), np.zeros_like(a)
        for i, j, w in shifts:
            to = (slice(max(0, i), nx + min(0, i)), slice(max(0, j), ny + min(0, j)))
            of = (slice(max(0, -i), nx + min(0, -i)), slice(max(0, -j), ny + min(0, -j)))
            total[to] += w * a[of]
            weight[to] += w
        return total / weight
    x, history = np.full((nx, ny), share), []
    rows = np.repeat(dof, 8, axis=-1).reshape(nx, ny, 8, 8)
    cols = np.tile(dof[..., None, :], (1, 1, 8, 1))
    for _ in range(steps):
        stiffness = np.zeros((size, size))
        np.add.at(stiffness, (rows, cols), x[..., None, None] ** power * ke)
        u = np.zeros(size)
        u[free] = np.linalg.solve(stiffness[np.ix_(free, free)], load[free])
        energy = np.einsum("...i,ij,...j->...", u[dof], ke, u[dof])
        history.append(float((x ** power * energy).sum()))
        gain = smooth(x * power * x ** (power - 1) * energy) / x
        low, high = 0.0, 1e9
        while (high - low) / (high + low + 1e-12) > 1e-4:
            mid = (low + high) / 2
            new = np.clip(x * np.sqrt(gain / mid), np.maximum(0.001, x - 0.2), np.minimum(1, x + 0.2))
            low, high = (mid, high) if new.mean() > share else (low, mid)
        x = new
    return x, history


def picture(x):
    return "\n".join("".join(" .:oO@"[min(5, int(v * 6))] for v in x[:, j]) for j in range(0, x.shape[1], 2))


def to_solid(x, cell=2.0, thickness=5.0):
    """Join dark cells into strips and extrude them. Slight overlaps make one clean solid."""
    strips = []
    for j in range(x.shape[1]):
        edges = np.flatnonzero(np.diff(np.r_[0, x[:, j] > 0.5, 0]))
        for a, b in zip(edges[::2], edges[1::2]):
            y, e = -j * cell, 0.05
            strips.append([(a * cell - e, y - cell - e), (b * cell + e, y - cell - e),
                           (b * cell + e, y + e), (a * cell - e, y + e)])
    return extrude(strips, thickness)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nx", type=int, default=48)
    ap.add_argument("--ny", type=int, default=24)
    ap.add_argument("--share", type=float, default=0.45, help="material kept, 0.2 to 0.8")
    a = ap.parse_args()
    if a.nx * a.ny > 2500:
        raise SystemExit("Keep nx times ny under 2500, or this simple solver runs out of memory.")
    x, history = optimise(a.nx, a.ny, a.share)
    print(picture(x))
    print(f"Flexibility went from {history[0]:.0f} to {history[-1]:.0f} "
          f"({history[0] / history[-1]:.1f} times stiffer) with the same {a.share:.0%} of material")
    save_stl(to_solid(x), "x04_topology")
