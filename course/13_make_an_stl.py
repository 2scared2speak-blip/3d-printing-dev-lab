"""Lesson 13 - An STL by hand. A solid is a list of points and the triangles joining them."""
import tempfile
from pathlib import Path

import numpy as np
import trimesh

corners = np.array([[0, 0, 0], [20, 0, 0], [20, 20, 0], [0, 20, 0], [10, 10, 15]], float)
# Each triangle lists its corners counter-clockwise when seen from outside the solid.
triangles = [[0, 2, 1], [0, 3, 2], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
pyramid = trimesh.Trimesh(corners, triangles)

print("Closed surface:", pyramid.is_watertight, "| volume:", round(pyramid.volume), "mm3")
file = Path(tempfile.mkdtemp()) / "pyramid.stl"
pyramid.export(file)
print(file.name, file.stat().st_size, "bytes =", "84 header + 50 per triangle")
