"""Lesson 3 - Math and input. Run with numbers: python 03_numbers_and_input.py 40 30 12"""
import sys

values = sys.argv[1:] or ["40", "30", "12"]      # command-line values always arrive as text
length, width, height = [float(v) for v in values]
volume_cm3 = length * width * height / 1000       # 1 cm3 is 1000 mm3
grams = volume_cm3 * 1.24                          # typical PLA density in g/cm3
print(f"Solid block: {volume_cm3:.2f} cm3, about {grams:.1f} g of PLA")
