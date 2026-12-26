"""Rebuild 1 - A teaching slicer: STL in, layer outlines and infill out, drawn as an SVG.

    python rebuild/mini_slicer.py models/p06_storage_tray.stl --layer 40
    python rebuild/mini_slicer.py models/p01_calibration_cube.stl --adaptive

It writes pictures and statistics, never printer instructions. Use Creality Print for printing.
"""
import argparse
import math
from pathlib import Path

import numpy as np
import trimesh


def slice_layer(mesh, z):
    """Cut the mesh at height z and return closed outlines as (n, 2) arrays."""
    tri = mesh.triangles
    z = z + 1.37e-7                       # step off corners that sit exactly on the plane
    above = tri[:, :, 2] > z
    crossing = tri[(above.any(axis=1)) & (~above.all(axis=1))]
    links = {}
    for t in crossing:
        points = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if (a[2] > z) != (b[2] > z):
                k = (z - a[2]) / (b[2] - a[2])
                p = a[:2] + k * (b[:2] - a[:2])
                points.append(tuple(np.round(p, 4)))
        p, q = points
        if p != q:
            links.setdefault(p, []).append(q)
            links.setdefault(q, []).append(p)
    loops = []
    while links:
        start = next(iter(links))
        loop, here = [start], start
        while links.get(here):
            there = links[here].pop()
            links[there].remove(here)
            for p in (here, there):
                if not links.get(p):
                    links.pop(p, None)
            here = there
            if here == start:
                break
            loop.append(here)
        if len(loop) > 2:
            loops.append(np.array(loop))
    return loops


def infill(loops, spacing, degrees):
    """Parallel lines clipped to the outlines with the even-odd rule, so holes stay empty."""
    if not loops:
        return []
    a = math.radians(degrees)
    turn = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    turned = [loop @ turn for loop in loops]
    low = min(t[:, 1].min() for t in turned)
    high = max(t[:, 1].max() for t in turned)
    lines = []
    for y in np.arange(low + spacing / 2, high, spacing):
        hits = []
        for t in turned:
            p, q = t, np.roll(t, -1, axis=0)
            cross = (p[:, 1] > y) != (q[:, 1] > y)
            p, q = p[cross], q[cross]
            hits += list(p[:, 0] + (y - p[:, 1]) / (q[:, 1] - p[:, 1]) * (q[:, 0] - p[:, 0]))
        hits.sort()
        for x0, x1 in zip(hits[::2], hits[1::2]):
            if x1 - x0 > 0.8:
                lines.append(np.array([[x0 + 0.4, y], [x1 - 0.4, y]]) @ turn.T)
    return lines


def adaptive_heights(mesh, thin=0.08, thick=0.28, quality=0.12):
    """Thin layers on shallow slopes, thick ones on steep walls.

    A layer of height h on a surface whose normal has vertical part nz leaves a step of
    about h * nz. Keeping that step near 'quality' gives h = quality / nz.
    """
    zmin, zmax = mesh.triangles[:, :, 2].min(axis=1), mesh.triangles[:, :, 2].max(axis=1)
    nz = np.abs(mesh.face_normals[:, 2])
    sloped = nz < 0.98                    # flat tops and bottoms do not make steps
    z, end, heights = mesh.bounds[0][2], mesh.bounds[1][2], []
    while z < end - 1e-6:
        near = sloped & (zmax > z) & (zmin < z + thick)
        steepest = nz[near].max() if near.any() else 0
        h = float(np.clip(quality / max(steepest, 1e-6), thin, thick))
        heights.append(min(h, end - z))
        z += heights[-1]
    return heights


def length_of(loops, lines):
    around = sum(np.linalg.norm(p - np.roll(p, -1, axis=0), axis=1).sum() for p in loops)
    return around + sum(np.linalg.norm(b - a) for a, b in lines)


def svg(loops, lines, size=520):
    everything = np.vstack(loops)
    low, span = everything.min(axis=0), np.ptp(everything, axis=0).max()
    k = (size - 40) / span

    def place(p):
        q = (p - low) * k + 20
        return " ".join(f"{x:.1f},{size - y:.1f}" for x, y in q)
    body = "".join(f'<polyline points="{place(s)}" stroke="#f59e0b" stroke-width="2"/>' for s in lines)
    body += "".join(f'<polygon points="{place(p)}" stroke="#1e3a5f" stroke-width="3"/>' for p in loops)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" fill="none" '
            f'stroke-linejoin="round">{body}</svg>')


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model", type=Path)
    ap.add_argument("--height", type=float, default=0.2)
    ap.add_argument("--layer", type=int, help="layer to draw (default: middle)")
    ap.add_argument("--infill", type=float, default=15, help="percent")
    ap.add_argument("--adaptive", action="store_true")
    ap.add_argument("-o", "--output", type=Path, default=Path("layer.svg"))
    a = ap.parse_args()
    mesh = trimesh.load(a.model, force="mesh")
    if not mesh.is_watertight:
        raise SystemExit("This model has holes. Repair it first.")
    total = mesh.bounds[1][2] - mesh.bounds[0][2]
    heights = adaptive_heights(mesh) if a.adaptive else [a.height] * max(1, round(total / a.height))
    tops = mesh.bounds[0][2] + np.cumsum(heights)
    layer = min(a.layer if a.layer is not None else len(heights) // 2, len(heights) - 1)
    z = tops[layer] - heights[layer] / 2
    loops = slice_layer(mesh, z)
    lines = infill(loops, 0.42 / (a.infill / 100), 45 if layer % 2 else -45) if a.infill else []
    a.output.write_text(svg(loops, lines), encoding="utf-8")
    print(f"{len(heights)} layers, {min(heights):.2f} to {max(heights):.2f} mm")
    print(f"Layer {layer} at z = {z:.2f} mm: {len(loops)} outlines, {len(lines)} infill lines, "
          f"{length_of(loops, lines) / 1000:.2f} m of path")
    print("Wrote", a.output)


if __name__ == "__main__":
    main()
