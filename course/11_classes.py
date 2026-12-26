"""Lesson 11 - Classes. Bundle data with the functions that belong to it."""
from dataclasses import dataclass


@dataclass
class Spool:
    material: str
    color: str
    grams: float = 1000

    def use(self, amount):
        if amount > self.grams:
            raise ValueError(f"only {self.grams:.0f} g left on {self.color} {self.material}")
        self.grams -= amount


blue = Spool("PLA", "blue")
blue.use(240)
print(blue)
try:
    blue.use(900)
except ValueError as problem:
    print("Refused:", problem)
