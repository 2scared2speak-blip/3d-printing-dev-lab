"""Experiment 2 - Procedural geometry: a printable gyroid cube from one equation.

    python experiments/gyroid.py --size 30 --cell 15 --wall 1.4

sin x cos y + sin y cos z + sin z cos x = 0 describes an endless surface without self-crossings.
Everything within half a wall of it becomes solid. The mesh is built with marching
tetrahedra: each grid cube is split into six tetrahedra and cut where the value crosses zero.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab3d import on_bed, save_stl  # noqa: E402

CORNERS = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],
                    [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]])
TETRAHEDRA = [(0, 5, 1, 6), (0, 1, 2, 6), (0, 2, 3, 6), (0, 3, 7, 6), (0, 7, 4, 6), (0, 4, 5, 6)]


def gyroid_field(points, size, cell, wall):
    """Positive inside the solid, negative outside, about 1 per mm near the surface."""
    k = 2 * np.pi / cell
    x, y, z = (points * k).T
    g = np.sin(x) * np.cos(y) + np.sin(y) * np.cos(z) + np.sin(z) * np.cos(x)
    gradient = k * np.sqrt((np.cos(x) * np.cos(y) - np.sin(z) * np.sin(x)) ** 2
                           + (np.cos(y) * np.cos(z) - np.sin(x) * np.sin(y)) ** 2
                           + (np.cos(z) * np.cos(x) - np.sin(y) * np.sin(z)) ** 2)
    skin = wall / 2 - np.abs(g) / np.maximum(gradient, 0.3 * k)
    cube = (size / 2 - np.abs(points - size / 2)).min(axis=1)       # keep only the cube
    return np.minimum(skin, cube)


def mesh_from(field, low, high, step):
    """Turn a function into triangles. field takes (n, 3) points and returns n numbers."""
    counts = np.ceil((np.asarray(high) - low) / step).astype(int) + 1
    grid = np.stack(np.meshgrid(*[np.arange(n) for n in counts], indexing="ij"), -1)
    values = field(grid.reshape(-1, 3) * step + low).reshape(counts)
    values = np.where(np.abs(values) < 1e-6, -1e-6, values)         # never exactly on a corner
    ids = np.arange(values.size).reshape(counts)
    base = grid[:-1, :-1, :-1].reshape(-1, 3)
    corner_ids = np.stack([ids[tuple((base + c).T)] for c in CORNERS], 1)
    flat, position = values.ravel(), grid.reshape(-1, 3) * step + low
    edges, orient = [], []
    for tet in TETRAHEDRA:
        t = corner_ids[:, tet]
        inside = flat[t] > 0
        count = inside.sum(axis=1)
        for want in (1, 2, 3):
            rows, flag = t[count == want], inside[count == want]
            if not len(rows):
                continue
            order = np.argsort(~flag, axis=1, kind="stable")        # inside corners first
            s = np.take_along_axis(rows, order, 1)
            a, b, c, d = s.T
            faces = {1: [((a, b), (a, c), (a, d))], 3: [((a, d), (b, d), (c, d))],
                     2: [((a, c), (a, d), (b, d)), ((a, c), (b, d), (b, c))]}[want]
            into = position[s[:, :want]].mean(axis=1) - position[s[:, want:]].mean(axis=1)
            for f in faces:
                edges.append(np.stack([np.stack(e, 1) for e in f], 1))
                orient.append(into)
    edges, orient = np.concatenate(edges), np.concatenate(orient)
    pairs = np.sort(edges.reshape(-1, 2), axis=1)
    unique, index = np.unique(pairs, axis=0, return_inverse=True)
    p, q = unique.T
    # Staying 3 % away from grid corners keeps points apart, also after an STL rounds them.
    k = np.clip(flat[p] / (flat[p] - flat[q]), 0.03, 0.97)[:, None]
    vertices = position[p] + k * (position[q] - position[p])
    faces = index.reshape(-1, 3)
    v = vertices[faces]
    normal = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    wrong = np.einsum("ij,ij->i", normal, orient) > 0               # normals must point outward
    faces[wrong] = faces[wrong][:, ::-1]
    return trimesh.Trimesh(vertices, faces, process=False)


def largest_piece(mesh):
    """Drop loose crumbs that the cube faces cut off the surface."""
    parent = np.arange(len(mesh.vertices))
    while True:                                   # spread the smallest label over each piece
        low = parent[mesh.faces].min(axis=1)
        new = parent.copy()
        for k in range(3):
            np.minimum.at(new, mesh.faces[:, k], low)
        new = new[new]
        if (new == parent).all():
            break
        parent = new
    labels = parent[mesh.faces[:, 0]]
    names, counts = np.unique(labels, return_counts=True)
    return trimesh.Trimesh(mesh.vertices, mesh.faces[labels == names[counts.argmax()]])


def build(size=30, cell=15, wall=1.4, step=0.75):
    if wall < 0.8:
        raise ValueError("walls under 0.8 mm (two 0.4 mm lines) will not print well")
    mesh = mesh_from(lambda p: gyroid_field(p, size, cell, wall), np.full(3, -step),
                     np.full(3, size + step), step)
    return on_bed(largest_piece(mesh))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    for name, default in (("size", 30), ("cell", 15), ("wall", 1.4), ("step", 0.75)):
        ap.add_argument("--" + name, type=float, default=default)
    a = ap.parse_args()
    mesh = build(a.size, a.cell, a.wall, a.step)
    save_stl(mesh, "x02_gyroid")
    print(f"Solid share: {mesh.volume / a.size ** 3:.0%} of a full cube")
