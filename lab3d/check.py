"""Mesh checks: is this model safe to hand to a slicer?"""
import numpy as np

K2_BUILD = (260, 260, 260)      # standard Creality K2, millimetres


def shells(mesh):
    """Count separate closed pieces by grouping faces that share vertices."""
    parent = np.arange(len(mesh.vertices))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, b, c in mesh.faces:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = parent[rc] = ra
    return len({find(i) for i in np.unique(mesh.faces)})


def check(mesh, build=K2_BUILD):
    """Return a dictionary of facts plus a list of problems (empty = good)."""
    size = mesh.extents
    problems = []
    if not mesh.is_watertight:
        problems.append("not watertight: the surface has holes or stray edges")
    if not mesh.is_winding_consistent:
        problems.append("inconsistent normals: some triangles face the wrong way")
    if mesh.is_watertight and mesh.volume <= 0:
        problems.append("volume is zero or negative: the model is inside out")
    if any(s > b for s, b in zip(size, build)):
        problems.append(f"too big for the build volume {build} mm")
    if abs(mesh.bounds[0][2]) > 0.01:
        problems.append(f"bottom is at z={mesh.bounds[0][2]:.2f}, not on the bed")
    return {"size_mm": [round(float(s), 2) for s in size], "triangles": len(mesh.faces),
            "volume_cm3": round(float(mesh.volume) / 1000, 2), "shells": shells(mesh),
            "watertight": bool(mesh.is_watertight), "problems": problems}


def require_ok(mesh, name="model"):
    """Print a one-line report and stop the program if the mesh is not printable."""
    r = check(mesh)
    x, y, z = r["size_mm"]
    print(f"{name}: {x} x {y} x {z} mm, {r['volume_cm3']} cm3, {r['triangles']} triangles, "
          f"{r['shells']} piece(s), {'OK' if not r['problems'] else 'PROBLEM'}")
    if r["problems"]:
        raise SystemExit("  - " + "\n  - ".join(r["problems"]))
    return r
