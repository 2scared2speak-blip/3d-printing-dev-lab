"""Experiment 5 - Computer vision: compare a photo of a print with a reference photo.

    python experiments/print_inspector.py good.jpg now.jpg --heatmap difference.png

Use a fixed camera and fixed light. The score says where to look, a person decides what to do.
It never stops, pauses or changes a print.
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter

SIZE = (320, 240)


def load(path):
    image = Image.open(path).convert("L").resize(SIZE).filter(ImageFilter.GaussianBlur(2))
    a = np.asarray(image, dtype=float)
    return (a - a.mean()) / (a.std() + 1e-6)           # cancels overall brightness changes


def compare(reference, current, tile=20, threshold=0.9):
    """Return (difference per tile, share of tiles that changed clearly)."""
    d = np.abs(reference - current)
    h, w = d.shape[0] // tile, d.shape[1] // tile
    tiles = d[:h * tile, :w * tile].reshape(h, tile, w, tile).mean(axis=(1, 3))
    return tiles, float((tiles > threshold).mean())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reference")
    ap.add_argument("current")
    ap.add_argument("--heatmap")
    a = ap.parse_args()
    tiles, share = compare(load(a.reference), load(a.current))
    row, col = np.unravel_index(tiles.argmax(), tiles.shape)
    print(f"{share:.0%} of the picture changed clearly")
    print(f"Largest change: row {row + 1} of {tiles.shape[0]}, column {col + 1} of {tiles.shape[1]}")
    print("Take a look at the printer" if share > 0.08 else "Looks similar to the reference")
    if a.heatmap:
        heat = np.clip(tiles / 2 * 255, 0, 255).astype(np.uint8)
        Image.fromarray(heat).resize(SIZE, Image.NEAREST).save(a.heatmap)
