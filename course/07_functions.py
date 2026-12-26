"""Lesson 7 - Functions. Name a piece of work once, then use it everywhere."""
import math

DENSITY = {"PLA": 1.24, "PETG": 1.27, "ABS": 1.04}


def filament_grams(meters, material="PLA", diameter=1.75):
    """Weight in grams of a length of filament."""
    area_mm2 = math.pi * (diameter / 2) ** 2
    volume_cm3 = area_mm2 * meters * 1000 / 1000      # mm2 x mm = mm3, then to cm3
    return volume_cm3 * DENSITY[material]


print(f"1 m of PLA:    {filament_grams(1):.2f} g")
print(f"10 m of PETG: {filament_grams(10, 'PETG'):.2f} g")
