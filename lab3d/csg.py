"""Boolean operations with two interchangeable engines.

* manifold3d - fast, installs with pip on Windows, macOS and Linux.
* OpenSCAD   - used when manifold3d is missing, which is the case in Termux
               (pkg install openscad). Slower, same result.

Set LAB3D_BACKEND=openscad to force the second engine on any machine.
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import trimesh

try:
    import manifold3d as _m3
except ImportError:
    _m3 = None


def _find_openscad():
    return os.environ.get("OPENSCAD") or shutil.which("openscad")


def backend_name():
    """Return the engine that will be used: 'manifold' or 'openscad'."""
    forced = os.environ.get("LAB3D_BACKEND")
    if forced in ("manifold", "openscad"):
        return forced
    if _m3 is not None:
        return "manifold"
    if _find_openscad():
        return "openscad"
    raise RuntimeError(
        "No boolean engine found.\n"
        "  Windows/Linux: pip install manifold3d\n"
        "  Termux:        pkg install openscad")


# ---------------------------------------------------------------- manifold3d
def _to_manifold(mesh):
    m = _m3.Manifold(_m3.Mesh(vert_properties=np.asarray(mesh.vertices, dtype=np.float32),
                              tri_verts=np.asarray(mesh.faces, dtype=np.uint32)))
    if m.is_empty():
        raise ValueError(f"mesh is not a valid solid: {m.status()}")
    return m


def _from_manifold(m):
    out = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(out.vert_properties)[:, :3],
                           faces=np.asarray(out.tri_verts), process=True)


# ------------------------------------------------------------------ OpenSCAD
def _run_openscad(source, workdir):
    scad, out = Path(workdir) / "job.scad", Path(workdir) / "job.off"
    scad.write_text(source, encoding="utf-8")
    result = subprocess.run([_find_openscad() or "openscad", "-o", str(out), str(scad)],
                            capture_output=True, text=True)
    if "top level object is empty" in result.stderr and "rror" not in result.stderr:
        return trimesh.Trimesh()                    # nothing left, e.g. parts that do not touch
    if result.returncode or not out.exists():
        raise RuntimeError("OpenSCAD failed:\n" + result.stderr[-800:])
    mesh = trimesh.load(out, force="mesh")
    # The file keeps about six digits, so very short edges can collapse to a point.
    # Merge those points and drop the triangles that lost a corner.
    mesh.merge_vertices()
    f = mesh.faces
    mesh.update_faces((f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0]))
    mesh.remove_unreferenced_vertices()
    return mesh


def _scad_boolean(op, meshes):
    with tempfile.TemporaryDirectory() as tmp:
        lines = []
        for i, mesh in enumerate(meshes):
            mesh.export(Path(tmp) / f"p{i}.off")
            lines.append(f'import("p{i}.off");')
        return _run_openscad(f"{op}() {{ {' '.join(lines)} }}", tmp)


# ---------------------------------------------------------------- public API
def _boolean(op, meshes):
    meshes = [m for m in meshes if m is not None]
    if len(meshes) == 1:
        return meshes[0].copy()
    if backend_name() == "openscad":
        return _scad_boolean(op, meshes)
    solids = [_to_manifold(m) for m in meshes]
    kind = {"union": _m3.OpType.Add, "difference": _m3.OpType.Subtract,
            "intersection": _m3.OpType.Intersect}[op]
    return _from_manifold(_m3.Manifold.batch_boolean(solids, kind))


def union(*meshes):
    """Join solids into one."""
    return _boolean("union", meshes)


def difference(base, *cutters):
    """Cut every cutter out of base."""
    return _boolean("difference", (base, *cutters))


def intersection(*meshes):
    """Keep only the volume shared by all solids."""
    return _boolean("intersection", meshes)


def extrude(polygons, height, holes=()):
    """Extrude 2D outlines upward from z=0.

    polygons: one outline [(x, y), ...] or a list of outlines (merged together).
    holes:    outlines to subtract before extruding.
    """
    def as_list(p):
        p = list(p)
        return [p] if p and np.isscalar(p[0][0]) else p

    def ccw(poly):
        a = np.asarray(poly, dtype=float)
        x, y = a[:, 0], a[:, 1]
        area = np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y)
        return a if area > 0 else a[::-1]

    solid = [ccw(p) for p in as_list(polygons)]
    cut = [ccw(p) for p in as_list(holes)]
    if backend_name() == "openscad":
        def scad(polys):
            return "".join(f"polygon({np.round(p, 6).tolist()});" for p in polys)
        body = f"union(){{{scad(solid)}}}"
        if cut:
            body = f"difference(){{{body}{scad(cut)}}}"
        with tempfile.TemporaryDirectory() as tmp:
            return _run_openscad(f"linear_extrude({height}) {body}", tmp)

    def section(polys):
        return _m3.CrossSection.batch_boolean([_m3.CrossSection([p]) for p in polys],
                                              _m3.OpType.Add)
    area = section(solid)
    if cut:
        area = area - section(cut)
    return _from_manifold(area.extrude(height))
