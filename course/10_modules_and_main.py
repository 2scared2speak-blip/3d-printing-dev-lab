"""Lesson 10 - Modules and arguments. The pattern every script in this lab uses.

Try: python 10_modules_and_main.py --length 80 --holes 3
"""
import argparse


def hole_positions(length, holes, margin=8):
    """Spread holes evenly along a bar, keeping a margin at both ends."""
    if holes == 1:
        return [length / 2]
    step = (length - 2 * margin) / (holes - 1)
    return [round(margin + i * step, 2) for i in range(holes)]


if __name__ == "__main__":                  # skipped when another file imports this one
    parser = argparse.ArgumentParser(description="Plan holes in a bar")
    parser.add_argument("--length", type=float, default=100)
    parser.add_argument("--holes", type=int, default=4)
    args = parser.parse_args()
    print("Drill at (mm):", hole_positions(args.length, args.holes))
