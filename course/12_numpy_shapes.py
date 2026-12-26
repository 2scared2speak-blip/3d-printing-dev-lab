"""Lesson 12 - NumPy. Calculate with thousands of points at once."""
import numpy as np

angle = np.linspace(0, 2 * np.pi, 6, endpoint=False)
hexagon = np.column_stack([np.cos(angle), np.sin(angle)]) * 10       # 6 rows, 2 columns
print(hexagon.round(2))

x, y = hexagon.T
area = 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))   # shoelace formula
print(f"Area {area:.2f} mm2, width across corners {np.ptp(x):.1f} mm")
