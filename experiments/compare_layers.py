"""Experiment 1 - Compare slicing strategies on the same model, without printing.

    python experiments/compare_layers.py models/p22_twisted_sculpture.stl

Time is a rough model (path length / speed + a fixed time per layer). It is good for ranking
strategies, not for planning your evening. Use the slicer's estimate for that.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rebuild"))
from mini_slicer import adaptive_heights, infill, length_of, slice_layer  # noqa: E402


def measure(mesh, heights, percent, speed=200, per_layer=2.0, samples=24):
    """Slice a selection of layers and scale up, so that large models stay quick."""
    tops = mesh.bounds[0][2] + np.cumsum(heights)
    chosen = np.unique(np.linspace(0, len(heights) - 1, samples).astype(int))
    paths = []
    for i in chosen:
        loops = slice_layer(mesh, tops[i] - heights[i] / 2)
        lines = infill(loops, 0.42 / (percent / 100), 45 if i % 2 else -45)
        paths.append(length_of(loops, lines))
    meters = np.mean(paths) * len(heights) / 1000
    nz = np.abs(mesh.face_normals[:, 2])
    middle = mesh.triangles_center[:, 2]
    layer = np.clip(np.searchsorted(tops, middle), 0, len(heights) - 1)
    sloped = nz < 0.98
    step = np.asarray(heights)[layer][sloped] * nz[sloped]
    area = mesh.area_faces[sloped]
    return {"layers": len(heights), "path_m": meters,
            "minutes": (meters * 1000 / speed + per_layer * len(heights)) / 60,
            "step_mm": float(np.average(step, weights=area)) if area.sum() else 0.0}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("model", type=Path)
    a = ap.parse_args()
    mesh = trimesh.load(a.model, force="mesh")
    tall = mesh.extents[2]
    plans = {"0.12 mm, 15 %": ([0.12] * round(tall / 0.12), 15),
             "0.20 mm, 15 %": ([0.20] * round(tall / 0.20), 15),
             "0.28 mm, 15 %": ([0.28] * max(1, round(tall / 0.28)), 15),
             "adaptive, 15 %": (adaptive_heights(mesh), 15),
             "0.20 mm, 40 %": ([0.20] * round(tall / 0.20), 40)}
    print(f"{'strategy':<16}{'layers':>7}{'path':>9}{'rough time':>12}{'mean step':>11}")
    for name, (heights, percent) in plans.items():
        r = measure(mesh, heights, percent)
        print(f"{name:<16}{r['layers']:>7}{r['path_m']:>7.0f} m{r['minutes']:>8.0f} min"
              f"{r['step_mm']:>8.3f} mm")
