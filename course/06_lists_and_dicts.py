"""Lesson 6 - Collections. A list keeps order, a dictionary looks things up by name."""
slots = [
    {"slot": "1A", "material": "PLA", "color": "blue", "grams": 640},
    {"slot": "1B", "material": "PLA", "color": "orange", "grams": 85},
    {"slot": "1C", "material": "PETG", "color": "black", "grams": 410},
]
low = [s for s in slots if s["grams"] < 100]          # a list built by a filter
print("Low spools:", ", ".join(s["slot"] for s in low))

by_material = {}
for s in slots:
    by_material[s["material"]] = by_material.get(s["material"], 0) + s["grams"]
print(by_material)
print("Fullest first:", [s["slot"] for s in sorted(slots, key=lambda s: -s["grams"])])
