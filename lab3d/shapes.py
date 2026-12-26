"""Shapes, text and threads built from simple maths."""
import math

import numpy as np
import trimesh

from .csg import extrude


# ---------------------------------------------------------------- 2D outlines
def circle(d, center=(0, 0), sections=64):
    """Circle outline of diameter d."""
    a = np.linspace(0, 2 * math.pi, sections, endpoint=False)
    return np.c_[np.cos(a), np.sin(a)] * d / 2 + center


def polygon_ngon(d, sides, center=(0, 0), angle=0):
    """Regular polygon that fits inside a circle of diameter d."""
    a = np.linspace(0, 2 * math.pi, sides, endpoint=False) + math.radians(angle)
    return np.c_[np.cos(a), np.sin(a)] * d / 2 + center


def rect(l, w, center=(0, 0)):
    return np.array([(-l/2, -w/2), (l/2, -w/2), (l/2, w/2), (-l/2, w/2)]) + center


def rounded_rect(l, w, r, center=(0, 0), steps=10):
    """Rectangle outline with corner radius r."""
    r = min(r, l / 2 - 0.01, w / 2 - 0.01)
    if r <= 0:
        return rect(l, w, center)
    pts = []
    for cx, cy, start in ((l/2-r, w/2-r, 0), (-l/2+r, w/2-r, 90),
                          (-l/2+r, -w/2+r, 180), (l/2-r, -w/2+r, 270)):
        for a in np.linspace(start, start + 90, steps):
            pts.append((cx + r*math.cos(math.radians(a)), cy + r*math.sin(math.radians(a))))
    return np.array(pts) + center


def slot(p1, p2, width, steps=8):
    """Outline of a line from p1 to p2 with round ends (a 'stadium')."""
    p1, p2 = np.asarray(p1, float), np.asarray(p2, float)
    ang = math.atan2(*(p2 - p1)[::-1]) if not np.allclose(p1, p2) else 0.0
    r, pts = width / 2, []
    for c, base in ((p2, ang - math.pi/2), (p1, ang + math.pi/2)):
        for a in np.linspace(base, base + math.pi, steps):
            pts.append(c + (r*math.cos(a), r*math.sin(a)))
    return np.array(pts)


# ----------------------------------------------------------------- 3D solids
def box(l, w, h, center=(0, 0), z=0):
    """Box centred on X/Y whose bottom sits at height z."""
    m = trimesh.creation.box((l, w, h))
    m.apply_translation((center[0], center[1], z + h / 2))
    return m


def cylinder(d, h, center=(0, 0), z=0, sections=64):
    m = trimesh.creation.cylinder(radius=d / 2, height=h, sections=sections)
    m.apply_translation((center[0], center[1], z + h / 2))
    return m


def rounded_box(l, w, h, r, center=(0, 0), z=0):
    """Box with rounded vertical edges."""
    return move(extrude(rounded_rect(l, w, r), h), (center[0], center[1], z))


# ---------------------------------------------------------------- transforms
def move(mesh, offset):
    m = mesh.copy()
    m.apply_translation(offset)
    return m


def rotate(mesh, degrees, axis="z", point=(0, 0, 0)):
    vec = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    m = mesh.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(degrees), vec, point))
    return m


def upright(mesh):
    """Stand an extruded side profile up: outline x->Y, outline y->Z, height->X."""
    m = mesh.copy()
    m.apply_transform([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    return m


def loft(outlines, heights):
    """Skin a solid through several outlines that all have the same number of points."""
    n = len(outlines[0])
    verts = [np.c_[np.asarray(o, float), np.full(n, h)] for o, h in zip(outlines, heights)]
    faces = []
    for i in range(len(outlines) - 1):
        for j in range(n):
            k = (j + 1) % n
            p, q, s, t = i*n+j, i*n+k, (i+1)*n+j, (i+1)*n+k
            faces += [(p, q, t), (p, t, s)]
    c = len(outlines) * n
    verts += [np.r_[np.mean(outlines[0], axis=0), heights[0]][None],
              np.r_[np.mean(outlines[-1], axis=0), heights[-1]][None]]
    last = (len(outlines) - 1) * n
    for j in range(n):
        k = (j + 1) % n
        faces += [(c, k, j), (c + 1, last + j, last + k)]
    return trimesh.Trimesh(np.vstack(verts), faces, process=True)


def on_bed(mesh, center=True):
    """Drop the model so its lowest point is z=0; optionally centre it on X/Y."""
    lo, hi = mesh.bounds
    c = (lo + hi) / 2 if center else np.zeros(3)
    return move(mesh, (-c[0], -c[1], -lo[2]))


# ---------------------------------------------------------------------- text
# A single-stroke font on a 4 x 6 grid. Every stroke is drawn as a rounded line, so
# letters always have a printable width and no font file is needed.
_G = {
 "A": "0 0,0 4,2 6,4 4,4 0|0 2.5,4 2.5", "B": "0 0,0 6,3 6,4 5,4 4,3 3,0 3|3 3,4 2,4 1,3 0,0 0",
 "C": "4 1,3 0,1 0,0 1,0 5,1 6,3 6,4 5", "D": "0 0,0 6,2.5 6,4 4.5,4 1.5,2.5 0,0 0",
 "E": "4 0,0 0,0 6,4 6|0 3,3 3", "F": "0 0,0 6,4 6|0 3,3 3",
 "G": "4 5,3 6,1 6,0 5,0 1,1 0,3 0,4 1,4 3,2.5 3", "H": "0 0,0 6|4 0,4 6|0 3,4 3",
 "I": "1 0,3 0|2 0,2 6|1 6,3 6", "J": "0 1,1 0,2 0,3 1,3 6", "K": "0 0,0 6|4 6,0 2.5|1.4 3.7,4 0",
 "L": "0 6,0 0,4 0", "M": "0 0,0 6,2 3,4 6,4 0", "N": "0 0,0 6,4 0,4 6",
 "O": "1 0,0 1,0 5,1 6,3 6,4 5,4 1,3 0,1 0", "P": "0 0,0 6,3 6,4 5,4 4,3 3,0 3",
 "Q": "1 0,0 1,0 5,1 6,3 6,4 5,4 1,3 0,1 0|2.6 1.6,4 0", "R": "0 0,0 6,3 6,4 5,4 4,3 3,0 3|2 3,4 0",
 "S": "4 5,3 6,1 6,0 5,0 4,1 3,3 3,4 2,4 1,3 0,1 0,0 1", "T": "2 0,2 6|0 6,4 6",
 "U": "0 6,0 1,1 0,3 0,4 1,4 6", "V": "0 6,2 0,4 6", "W": "0 6,1 0,2 3.5,3 0,4 6",
 "X": "0 0,4 6|0 6,4 0", "Y": "0 6,2 3,4 6|2 3,2 0", "Z": "0 6,4 6,0 0,4 0",
 "0": "1 0,0 1,0 5,1 6,3 6,4 5,4 1,3 0,1 0|1.4 2,2.6 4", "1": "1 5,2 6,2 0|1 0,3 0",
 "2": "0 5,1 6,3 6,4 5,4 4,0 0,4 0", "3": "0 5,1 6,3 6,4 5,4 4,3 3,4 2,4 1,3 0,1 0,0 1|1.6 3,3 3",
 "4": "3 0,3 6,0 2,4 2", "5": "4 6,0 6,0 3.5,3 3.5,4 2.5,4 1,3 0,1 0,0 1",
 "6": "3.5 6,1.5 6,0 4,0 1,1 0,3 0,4 1,4 2.5,3 3.5,0.3 3.5", "7": "0 6,4 6,1.5 0",
 "8": "1 3,0 4,0 5,1 6,3 6,4 5,4 4,3 3,1 3,0 2,0 1,1 0,3 0,4 1,4 2,3 3",
 "9": "0.5 0,2.5 0,4 2,4 5,3 6,1 6,0 5,0 3.5,1 2.5,3.7 2.5", "-": "0.8 3,3.2 3", ".": "2 0,2 0.1",
 "+": "2 1.3,2 4.7|0.3 3,3.7 3", "!": "2 2,2 6|2 0,2 0.1", "?": "0 5,1 6,3 6,4 5,4 4,2 2.7,2 2|2 0,2 0.1",
 "/": "0 0,4 6", ":": "2 1.2,2 1.3|2 4.4,2 4.5", "#": "1 0.8,1.4 5.2|2.6 0.8,3 5.2|0 2,4 2|0 4,4 4",
 "&": "4 0,0.8 4.2,0.8 5.2,1.6 6,2.4 6,3 5.2,3 4.4,0 1.8,0 1,1 0,2.2 0,4 2.2", "_": "0 0,4 0",
}
_ADVANCE = 5.8


def text_width(text, size, stroke=1.2):
    """Total width of a line of text with capital height `size`."""
    return ((len(text) - 1) * _ADVANCE + 4) * (size - stroke) / 6 + stroke if text else 0


def text_polys(text, size=10, stroke=1.2, center=(0, 0)):
    """Outlines for a centred line of capitals, ready for extrude()."""
    scale = (size - stroke) / 6
    x0 = center[0] - (text_width(text, size, stroke) - stroke) / 2
    y0 = center[1] - (size - stroke) / 2
    polys = []
    for i, ch in enumerate(text.upper()):
        if ch == " ":
            continue
        if ch not in _G:
            raise ValueError(f"character {ch!r} is not in the built-in font")
        for path in _G[ch].split("|"):
            pts = [tuple(map(float, p.split())) for p in path.split(",")]
            pts = [(x0 + (x + i * _ADVANCE) * scale, y0 + y * scale) for x, y in pts]
            polys += [slot(a, b, stroke) for a, b in zip(pts, pts[1:])]
    return polys


# ------------------------------------------------------------------- threads
def thread(d, length, pitch=3.0, depth=1.5, sections=72, per_pitch=12):
    """A solid screw of outer diameter d, standing on z=0.

    The radius at each point depends on its angle and height; that one formula
    draws the spiral. Use it as a bolt, or subtract it (slightly larger) as a nut.
    The profile is a flattened triangle with 45 degree flanks, printable without support.
    """
    rows = int(round(length / pitch * per_pitch)) + 1
    z = np.linspace(0, length, rows)
    a = np.linspace(0, 2 * math.pi, sections, endpoint=False)
    zz, aa = np.meshgrid(z, a, indexing="ij")
    phase = (zz / pitch - aa / (2 * math.pi)) % 1.0
    ridge = np.clip((0.5 - np.abs(phase - 0.5)) * pitch - 0.15 * pitch, 0, depth) / depth
    fade = np.clip(np.minimum(zz, length - zz) / (pitch / 2), 0, 1)   # taper both ends
    r = d / 2 - depth + depth * ridge * fade
    verts = np.c_[(r * np.cos(aa)).ravel(), (r * np.sin(aa)).ravel(), zz.ravel()]
    faces = []
    for i in range(rows - 1):
        for j in range(sections):
            k = (j + 1) % sections
            p, q, s, t = i*sections+j, i*sections+k, (i+1)*sections+j, (i+1)*sections+k
            faces += [(p, q, t), (p, t, s)]
    bottom, top = len(verts), len(verts) + 1
    verts = np.vstack([verts, (0, 0, 0), (0, 0, length)])
    last = (rows - 1) * sections
    for j in range(sections):
        k = (j + 1) % sections
        faces += [(bottom, k, j), (top, last + j, last + k)]
    return trimesh.Trimesh(verts, faces, process=True)
